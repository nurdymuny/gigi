"""The observer without symmetry: mode by mode on the engine's lattices.
Registration: docs/research/the-observer-without-symmetry-prereg-2026-12-02.md (f31b935; correction b9b555b), committed first.
Graphs as the engine's constructors: cubic D=4 L=4 periodic (src/lattice/topology/cubic.rs layout) and the truncated
icosahedron (60/90/32). Wilson action beta * sum_f (1 - Re tr U_f / 2), SU(2). Writes modewise.json. numpy + scipy only.
Unregistered choice, stated in the results: the flow is capped at 200,000 Euler steps."""
import itertools
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
SIG = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]], complex)
TAU = -0.5j * SIG
I2 = np.eye(2, dtype=complex)
PHI = (1 + 5 ** 0.5) / 2
FLOW_CAP = 200_000


def dag(M):
    return np.conj(np.swapaxes(M, -1, -2))


def expx(a):
    n = np.linalg.norm(a, axis=-1)[..., None, None]
    nn = np.where(n == 0, 1.0, n)
    X = np.einsum("...i,ijk->...jk", a, SIG) / nn
    return np.cos(n / 2) * I2 - 1j * np.sin(n / 2) * np.where(n == 0, 0, 1) * X


def ad(U):
    return np.real(-2 * np.einsum("iab,...bc,jcd,...da->...ij", TAU, U, TAU, dag(U)))


# ------------------------------------------------------------------ lattices
class Graph:
    def __init__(self, nV, edges, faces):
        self.nV, self.edges = nV, edges
        self.eid = {e: i for i, e in enumerate(edges)}
        self.nE = len(edges)
        groups = {}
        for f in faces:
            es, os = [], []
            for k in range(len(f)):
                a, b = f[k], f[(k + 1) % len(f)]
                if (a, b) in self.eid:
                    es.append(self.eid[(a, b)]); os.append(1)
                else:
                    es.append(self.eid[(b, a)]); os.append(-1)
            assert len(set(es)) == len(es)
            groups.setdefault(len(f), ([], []))
            groups[len(f)][0].append(es); groups[len(f)][1].append(os)
        self.groups = {n: (np.array(a), np.array(b)) for n, (a, b) in groups.items()}
        self.nF = len(faces)
        self.incid = [[] for _ in range(self.nE)]          # (group n, face row, position)
        for n, (fe, fo) in self.groups.items():
            for r in range(fe.shape[0]):
                for k in range(n):
                    self.incid[fe[r, k]].append((n, r, k))


def cubic(D=4, L=4):
    V = L ** D
    def site(c):
        return sum((c[k] % L) * L ** k for k in range(D))
    coords = list(itertools.product(range(L), repeat=D))
    coords = sorted(coords, key=site)
    edges = []
    for a in range(D):
        for c in coords:
            d = list(c); d[a] += 1
            edges.append((site(c), site(d)))
    faces = []
    for c in coords:
        for a in range(D):
            for b in range(a + 1, D):
                ca = list(c); ca[a] += 1
                cab = list(ca); cab[b] += 1
                cb = list(c); cb[b] += 1
                faces.append([site(c), site(ca), site(cab), site(cb)])
    return Graph(V, edges, faces)


def buckyball():
    pts = set()
    base = [(0, 1, 3 * PHI), (1, 2 + PHI, 2 * PHI), (PHI, 2, PHI ** 3)]
    cyc = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
    for b in base:
        for p in cyc:
            for sg in itertools.product((1, -1), repeat=3):
                v = [0.0] * 3
                for k in range(3):
                    v[k] = sg[k] * b[p[k]]
                pts.add(tuple(round(x, 9) + 0.0 for x in v))
    P = np.array(sorted(pts)); assert len(P) == 60, len(P)
    Dm = np.linalg.norm(P[:, None] - P[None], axis=-1)
    dmin = Dm[Dm > 1e-9].min()
    edges = [(i, j) for i in range(60) for j in range(i + 1, 60) if abs(Dm[i, j] - dmin) < 1e-6]
    assert len(edges) == 90
    hull = ConvexHull(P)
    planes = {}
    for simp, eq in zip(hull.simplices, hull.equations):
        key = tuple(np.round(eq, 6))
        planes.setdefault(key, set()).update(simp.tolist())
    faces = []
    for key, vs in planes.items():
        vs = list(vs); n = np.array(key[:3]); c = P[vs].mean(0)
        e1 = P[vs[0]] - c; e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
        ang = [math.atan2((P[v] - c) @ e2, (P[v] - c) @ e1) for v in vs]
        faces.append([vs[i] for i in np.argsort(ang)])
    assert len(faces) == 32 and sorted(len(f) for f in faces) == [5] * 12 + [6] * 20
    return Graph(60, edges, faces)


# ------------------------------------------------------------------ action, gradient, Hessian
def face_V(g, U, n):
    fe, fo = g.groups[n]
    V = U[fe]
    V = np.where((fo == 1)[..., None, None], V, dag(V))
    return V, fe, fo


def prefix_suffix(V):
    F, n = V.shape[:2]
    P = np.empty_like(V); Q = np.empty_like(V)
    P[:, 0] = I2
    for k in range(1, n):
        P[:, k] = P[:, k - 1] @ V[:, k - 1]
    Q[:, n - 1] = I2
    for k in range(n - 2, -1, -1):
        Q[:, k] = V[:, k + 1] @ Q[:, k + 1]
    return P, Q


def action(g, U, beta):
    tot = 0.0
    for n in g.groups:
        V, _, _ = face_V(g, U, n)
        P, _ = prefix_suffix(V)
        W = P[:, -1] @ V[:, -1]
        tot += np.sum(1 - 0.5 * np.trace(W, axis1=-2, axis2=-1).real)
    return beta * tot


def gradient(g, U, beta):
    gr = np.zeros((g.nE, 3))
    for n in g.groups:
        V, fe, fo = face_V(g, U, n)
        P, Q = prefix_suffix(V)
        for k in range(n):
            fwd = fo[:, k] == 1
            M = np.where(fwd[:, None, None], V[:, k] @ Q[:, k] @ P[:, k], Q[:, k] @ P[:, k] @ V[:, k])
            val = np.einsum("iab,fba->fi", TAU, M).real * np.where(fwd, 1.0, -1.0)[:, None]
            np.add.at(gr, fe[:, k], -0.5 * beta * val)
    return gr.reshape(-1)


def hessian(g, U, beta):
    N = 3 * g.nE
    H = np.zeros((N, N))
    for n in g.groups:
        V, fe, fo = face_V(g, U, n)
        P, Q = prefix_suffix(V)
        W = P[:, -1] @ V[:, -1]
        rt = np.trace(W, axis1=-2, axis2=-1).real
        for k in range(n):
            for i in range(3):
                idx = 3 * fe[:, k] + i
                np.add.at(H, (idx, idx), beta / 8 * rt)
        T = []
        for k in range(n):
            fwd = (fo[:, k] == 1)[:, None, None, None]
            T.append(np.where(fwd, np.einsum("iab,fbc->fiac", TAU, V[:, k]),
                              -np.einsum("fab,ibc->fiac", V[:, k], TAU)))
        for k in range(n):
            for l in range(k + 1, n):
                Mid = dag(P[:, k + 1]) @ P[:, l]
                L_ = np.einsum("fab,fibc->fiac", P[:, k], T[k])
                R_ = np.einsum("fjab,fbc->fjac", T[l], Q[:, l])
                val = -0.5 * beta * np.einsum("fiab,fbc,fjcd->fijad", L_, Mid, R_).trace(axis1=-2, axis2=-1).real
                for i in range(3):
                    for j in range(3):
                        r = 3 * fe[:, k] + i; c = 3 * fe[:, l] + j
                        np.add.at(H, (r, c), val[:, i, j]); np.add.at(H, (c, r), val[:, i, j])
    return H


def gauge_map(g, U):
    G = np.zeros((3 * g.nE, 3 * g.nV))
    A = ad(U)
    for e, (x, y) in enumerate(g.edges):
        G[3 * e:3 * e + 3, 3 * x:3 * x + 3] += np.eye(3)
        G[3 * e:3 * e + 3, 3 * y:3 * y + 3] -= A[e]
    return G


# ------------------------------------------------------------------ heatbath (Kennedy-Pendleton) and flow
def staple(g, U, e):
    S = np.zeros((2, 2), complex)
    for (n, r, k) in g.incid[e]:
        fe, fo = g.groups[n]
        Vs = [U[fe[r, m]] if fo[r, m] == 1 else dag(U[fe[r, m]]) for m in range(n)]
        QP = I2
        for m in list(range(k + 1, n)) + list(range(0, k)):
            QP = QP @ Vs[m]
        S += QP if fo[r, k] == 1 else dag(QP)
    return S


def heatbath(g, beta, sweeps, rng):
    U = np.broadcast_to(I2, (g.nE, 2, 2)).copy()
    for _ in range(sweeps):
        for e in range(g.nE):
            Sg = staple(g, U, e)
            k = math.sqrt(max(np.linalg.det(Sg).real, 0.0))
            if k < 1e-12:
                continue
            Vm = Sg / k
            while True:
                r1, r2, r3, r4 = 1 - rng.random(4)
                lam2 = -(math.log(r1) + math.cos(2 * math.pi * r2) ** 2 * math.log(r3)) / (2 * k * beta)
                if r4 * r4 <= 1 - lam2:
                    break
            x0 = 1 - 2 * lam2
            d = rng.normal(size=3); d *= math.sqrt(max(1 - x0 * x0, 0)) / np.linalg.norm(d)
            Wm = np.array([[x0 + 1j * d[2], d[1] + 1j * d[0]], [-d[1] + 1j * d[0], x0 - 1j * d[2]]])
            U[e] = Wm @ dag(Vm)
    return U


# ------------------------------------------------------------------ one background
def analyse(g, U, beta, label, nmodes=20):
    t0 = time.time()
    grad = gradient(g, U, beta); H = hessian(g, U, beta); G = gauge_map(g, U)
    Uu, sv, _ = np.linalg.svd(G, full_matrices=True)
    r = int(np.sum(sv > 1e-10 * sv.max()))
    Q, P = Uu[:, :r], Uu[:, r:]
    smin, smax = float(sv[r - 1]), float(sv[0])
    K = Q.T @ G @ G.T @ Q
    ws, vs = np.linalg.eigh(P.T @ H @ P)
    scale = float(np.abs(ws).max())
    lifts = P @ vs
    eig = {}
    for al in (1, 64, 128):
        eig[al] = np.linalg.eigh(H + al * G @ G.T)
    modes = []
    for i in range(min(nmodes, len(ws))):
        gap = min(abs(ws[i] - ws[i - 1]) if i > 0 else np.inf, abs(ws[i + 1] - ws[i]))
        if gap < 1e-6 * max(1.0, abs(ws[i])):
            continue
        v = lifts[:, i]; w = Q.T @ (H @ v)
        c = float(-w @ np.linalg.solve(K, w)); w2 = float(w @ w)
        lam = {}
        for al in (1, 64, 128):
            ev, evec = eig[al]
            j = int(np.argmax(np.abs(evec.T @ v)))
            lam[al] = float(ev[j])
        rich = 2 * 128 * (lam[128] - ws[i]) - 64 * (lam[64] - ws[i])
        modes.append(dict(index=i, lam_S=float(ws[i]), c=c, c_richardson=float(rich), w2=w2,
                          lo=w2 / smax ** 2, hi=w2 / smin ** 2, share_alpha1=float(ws[i] - lam[1]), vec=v))
    out = dict(label=label, beta=beta, grad_norm=float(np.linalg.norm(grad)), rank_G=r, sigma_min=smin, sigma_max=smax,
               kappa=1.0 / smin ** 4, slice_scale=scale, GstarGrad=float(np.linalg.norm(G.T @ grad)),
               n_scored=len(modes), seconds=time.time() - t0)
    return out, modes, (H, G, grad)


def score_modes(modes, scale):
    m1 = [abs(m["c_richardson"] - m["c"]) / abs(m["c"]) for m in modes if abs(m["c"]) > 1e-10]
    m2 = all(m["lo"] * (1 - 1e-9) <= abs(m["c"]) <= m["hi"] * (1 + 1e-9) for m in modes)
    m3 = all(abs(m["c"]) > 1e-8 * scale for m in modes)
    return (max(m1) if m1 else None), m2, m3


def strip(modes):
    return [{k: v for k, v in m.items() if k != "vec"} for m in modes]


def main():
    rng = np.random.default_rng(20261202)
    res = dict(registration="docs/research/the-observer-without-symmetry-prereg-2026-12-02.md", flow_cap=FLOW_CAP)
    T4 = cubic(); C60 = buckyball()
    res["graphs"] = dict(T4=[T4.nV, T4.nE, T4.nF], C60=[C60.nV, C60.nE, C60.nF])
    print("graphs", res["graphs"], flush=True)
    # M0
    m0 = {}
    for name, g in (("T4", T4), ("C60", C60)):
        Ut = np.broadcast_to(I2, (g.nE, 2, 2)).copy()
        Ht = hessian(g, Ut, 1.0); Gt = gauge_map(g, Ut)
        Ur = expx(rng.normal(scale=0.7, size=(g.nE, 3))) @ Ut
        gr = gradient(g, Ur, 1.0); Hr = hessian(g, Ur, 1.0); Gr = gauge_map(g, Ur)
        fd = 0.0; hsc = np.abs(Hr).max(); d = 1e-4
        for _ in range(40):
            i, j = rng.integers(0, 3 * g.nE, 2)
            def Sx(di, dj):
                A = np.zeros(3 * g.nE); A[i] += di; A[j] += dj
                return action(g, expx(A.reshape(-1, 3)) @ Ur, 1.0)
            v = (Sx(d, d) - Sx(d, -d) - Sx(-d, d) + Sx(-d, -d)) / (4 * d * d)
            fd = max(fd, abs(v - Hr[i, j]) / hsc)
        # gradient by finite differences too
        gfd = 0.0
        for _ in range(20):
            i = rng.integers(0, 3 * g.nE)
            A = np.zeros(3 * g.nE); A[i] = 1e-6
            v = (action(g, expx(A.reshape(-1, 3)) @ Ur, 1.0) - action(g, expx(-A.reshape(-1, 3)) @ Ur, 1.0)) / 2e-6
            gfd = max(gfd, abs(v - gr[i]) / np.abs(gr).max())
        m0[name] = dict(HG_trivial=float(np.abs(Ht @ Gt).max()), GstarGrad_rel=float(np.linalg.norm(Gr.T @ gr) / np.linalg.norm(gr)),
                        fd_hessian=fd, fd_gradient=gfd)
    res["M0"] = dict(m0, pass_=bool(all(v["HG_trivial"] <= 1e-12 and v["GstarGrad_rel"] <= 1e-12 and v["fd_hessian"] <= 1e-6
                                        for v in m0.values())))
    print("M0", res["M0"], flush=True)
    # thermal backgrounds
    thermal = []; worst1 = 0.0; m2all = True; m3all = True; first = None
    for name, g, betas in (("T4", T4, (2.2, 2.5)), ("C60", C60, (2.0, 4.0))):
        for beta in betas:
            for rep in range(2):
                U = heatbath(g, beta, 200, rng)
                if first is None:
                    first = (g, U.copy(), beta)
                o, modes, _ = analyse(g, U, beta, f"{name} beta={beta} #{rep}")
                w1, m2, m3 = score_modes(modes, o["slice_scale"])
                worst1 = max(worst1, w1 or 0); m2all &= m2; m3all &= m3
                o.update(M1_worst=w1, M2=m2, M3=m3, modes=strip(modes),
                         min_abs_c_rel=float(min(abs(m["c"]) for m in modes) / o["slice_scale"]) if modes else None)
                thermal.append(o)
                print(json.dumps({k: v for k, v in o.items() if k != "modes"}), flush=True)
    res["thermal"] = thermal
    # flow
    g, U, beta = first
    g0 = np.linalg.norm(gradient(g, U, beta)); targets = [10.0 ** (-k) for k in range(5)]
    samples = []; step = 0; ti = 0; prev_vec = None; S0 = action(g, U, beta)
    while ti < len(targets) and step <= FLOW_CAP:
        gr = gradient(g, U, beta); gn = np.linalg.norm(gr)
        if gn <= targets[ti] * g0:
            o, modes, _ = analyse(g, U, beta, f"flow step {step}")
            w1, m2, _ = score_modes(modes, o["slice_scale"])
            worst1 = max(worst1, w1 or 0); m2all &= m2
            fl = modes[0] if modes else None
            ov = float(abs(prev_vec @ fl["vec"])) if (fl is not None and prev_vec is not None) else None
            prev_vec = fl["vec"] if fl else prev_vec
            o.update(step=step, flow_time=0.01 * step, action=float(action(g, U, beta)), target=targets[ti], M1_worst=w1, M2=m2,
                     floor=strip([fl])[0] if fl else None, floor_overlap_prev=ov,
                     bound_ok=bool(fl is not None and abs(fl["c"]) <= o["kappa"] * o["grad_norm"] ** 2 * (1 + 1e-9)))
            samples.append(o)
            print(json.dumps({k: v for k, v in o.items() if k not in ("floor",)}), "floor c", fl["c"] if fl else None, flush=True)
            ti += 1
            continue
        U = expx((-0.01 * gr).reshape(-1, 3)) @ U
        step += 1
    res["flow"] = dict(start_action=float(S0), samples=samples, reached=ti, cap_hit=bool(ti < len(targets)))
    xs = [math.log(s["grad_norm"]) for s in samples if s["floor"]][-4:]
    ys = [math.log(abs(s["floor"]["c"])) for s in samples if s["floor"]][-4:]
    slope = float(np.polyfit(xs, ys, 1)[0]) if len(xs) >= 2 else None
    m4b = all(s["bound_ok"] for s in samples)
    res["M4"] = dict(bound_all=bool(m4b), slope_last4=slope, n_points=len(xs),
                     pass_=bool(m4b and slope is not None and len(xs) == 4 and 1.7 <= slope <= 2.3))
    res["summary"] = dict(M0=res["M0"]["pass_"], M1=bool(worst1 <= 0.01), M1_worst=worst1, M2=bool(m2all), M3=bool(m3all),
                          M4=res["M4"]["pass_"], M4_slope=slope, M4_bound=bool(m4b))
    print("SUMMARY", res["summary"], flush=True)
    (HERE / "modewise.json").write_text(json.dumps(res, indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
