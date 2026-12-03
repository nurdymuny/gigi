"""Square 3: the gauge observer on the lattice.
Registration: docs/research/the-gauge-observer-on-the-lattice-prereg-2026-12-02.md (committed before this script).
600-cell (vertices = binary icosahedral group 2I in SU(2)), Wilson action on triangles, background U_{g->gh} = h^s.
Writes lattice.json beside this script. numpy + scipy only."""
import itertools
import json
import math
from pathlib import Path

import numpy as np
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
PHI = (1 + 5 ** 0.5) / 2
SIG = [np.array([[0, 1], [1, 0]], complex), np.array([[0, -1j], [1j, 0]]), np.array([[1, 0], [0, -1]], complex)]
TAU = [-0.5j * s for s in SIG]                                      # [tau1, tau2] = tau3
I2 = np.eye(2, dtype=complex)
SS = [0.2, 0.35, 0.65, 0.8]
ALPHAS = [0.25, 1, 4, 16, 64, 128]


def q2m(q):
    a, b, c, d = q
    return np.array([[a + 1j * b, c + 1j * d], [-c + 1j * d, a - 1j * b]])


def vertices():
    vs = set()
    for i in range(4):
        for sg in (1, -1):
            v = [0.0] * 4; v[i] = sg; vs.add(tuple(v))
    for sgs in itertools.product((0.5, -0.5), repeat=4):
        vs.add(sgs)
    base = (PHI / 2, 0.5, 1 / (2 * PHI), 0.0)
    even = [p for p in itertools.permutations(range(4))
            if sum(1 for i in range(4) for j in range(i + 1, 4) if p[i] > p[j]) % 2 == 0]
    for p in even:
        for sgs in itertools.product((1, -1), repeat=3):
            v = [0.0] * 4
            vals = [base[0] * sgs[0], base[1] * sgs[1], base[2] * sgs[2], 0.0]
            for k in range(4):
                v[p[k]] = vals[k]
            vs.add(tuple(round(x, 12) + 0.0 for x in v))
    vs = sorted(vs)
    assert len(vs) == 120, len(vs)
    return [q2m(v) for v in vs]


def key(M):
    return (round(M[0, 0].real, 8) + 0.0, round(M[0, 0].imag, 8) + 0.0, round(M[0, 1].real, 8) + 0.0, round(M[0, 1].imag, 8) + 0.0)


def ad(U):
    return np.array([[(-2 * np.trace(TAU[i] @ U @ TAU[j] @ U.conj().T)).real for j in range(3)] for i in range(3)])


def coords(X):
    return np.array([(-2 * np.trace(TAU[i] @ X)).real for i in range(3)])


def expx(a):
    n = np.linalg.norm(a)
    if n < 1e-300:
        return I2.copy()
    return math.cos(n / 2) * I2 - 1j * math.sin(n / 2) * sum(a[i] / n * SIG[i] for i in range(3))


class Lattice:
    def __init__(self):
        V = vertices()
        self.V = V
        self.idx = {key(M): i for i, M in enumerate(V)}
        assert len(self.idx) == 120
        self.mul = np.array([[self.idx[key(V[i] @ V[j])] for j in range(120)] for i in range(120)])
        self.inv = np.array([self.idx[key(V[i].conj().T)] for i in range(120)])
        self.re = np.array([M[0, 0].real for M in V])
        self.N = [i for i in range(120) if abs(self.re[i] - PHI / 2) < 1e-9]
        assert len(self.N) == 12
        Nset = set(self.N)
        self.edges, self.eid = [], {}
        for x in range(120):
            for h in self.N:
                y = self.mul[x, h]
                if x < y:
                    self.eid[(x, y)] = len(self.edges); self.edges.append((x, y))
        assert len(self.edges) == 720
        adj = {x: set(self.mul[x, h] for h in self.N) for x in range(120)}
        tris = set()
        for (x, y) in self.edges:
            for z in adj[x] & adj[y]:
                tris.add(tuple(sorted((x, y, z))))
        self.tris = sorted(tris)
        assert len(self.tris) == 1200, len(self.tris)
        self.nE, self.nV = 720, 120
        # conjugacy classes of 2I by real part
        cls = {}
        for i in range(120):
            cls.setdefault(round(self.re[i], 8), []).append(i)
        self.classes = list(cls.values())
        assert len(self.classes) == 9

    def h_of(self, x, y):
        return self.mul[self.inv[x], y]

    def background(self, s):
        th = math.pi / 5
        U = {}
        for (x, y) in self.edges:
            h = self.V[self.h_of(x, y)]
            U[(x, y)] = math.cos(s * th) * I2 + math.sin(s * th) / math.sin(th) * (h - math.cos(th) * I2)
            U[(y, x)] = U[(x, y)].conj().T
        return U


def slot(L, U, a, b):
    """directed link a->b: (edge index, kind, stored U)"""
    if (a, b) in L.eid:
        return L.eid[(a, b)], +1, U[(a, b)]
    return L.eid[(b, a)], -1, U[(b, a)]


def action(L, U, A=None):
    tot = 0.0
    for (x, y, z) in L.tris:
        W = I2
        for (a, b) in ((x, y), (y, z), (z, x)):
            e, kd, Us = slot(L, U, a, b)
            X = expx(A[3 * e:3 * e + 3]) if A is not None else I2
            W = W @ (X @ Us if kd > 0 else Us.conj().T @ X.conj().T)
        tot += 1 - 0.5 * np.trace(W).real
    return tot


def grad_hess(L, U, want_h=True):
    n = 3 * L.nE
    g = np.zeros(n); H = np.zeros((n, n)) if want_h else None
    for (x, y, z) in L.tris:
        sl = [slot(L, U, a, b) for (a, b) in ((x, y), (y, z), (z, x))]
        V0 = [Us if kd > 0 else Us.conj().T for (_, kd, Us) in sl]
        D1 = [[(TAU[i] @ Us) if kd > 0 else (-Us.conj().T @ TAU[i]) for i in range(3)] for (_, kd, Us) in sl]
        D2 = [-0.25 * V0[k] for k in range(3)]                          # d2/da_i da_j = -1/4 delta_ij V0
        for k in range(3):
            e = sl[k][0]
            for i in range(3):
                M = [V0[0], V0[1], V0[2]]; M[k] = D1[k][i]
                g[3 * e + i] += -0.5 * np.trace(M[0] @ M[1] @ M[2]).real
            if want_h:
                M = [V0[0], V0[1], V0[2]]; M[k] = D2[k]
                val = -0.5 * np.trace(M[0] @ M[1] @ M[2]).real
                for i in range(3):
                    H[3 * e + i, 3 * e + i] += val
                for l in range(3):
                    if l == k:
                        continue
                    f = sl[l][0]
                    for i in range(3):
                        for j in range(3):
                            M = [V0[0], V0[1], V0[2]]; M[k] = D1[k][i]; M[l] = D1[l][j]
                            H[3 * e + i, 3 * f + j] += -0.5 * np.trace(M[0] @ M[1] @ M[2]).real
    if want_h:
        H = 0.5 * (H + H.T)
    return g, H


def gauge_map(L, U):
    G = np.zeros((3 * L.nE, 3 * L.nV))
    for e, (x, y) in enumerate(L.edges):
        G[3 * e:3 * e + 3, 3 * x:3 * x + 3] += np.eye(3)
        G[3 * e:3 * e + 3, 3 * y:3 * y + 3] -= ad(U[(x, y)])
    return G


def rep(L, U, k, side):
    """sparse representation matrices (links, sites) of the symmetry k (left: g->kg; right: g->g k^-1, colour Ad(k))"""
    if side == "L":
        vmap = L.mul[k, :]; C = np.eye(3)
    else:
        vmap = L.mul[:, L.inv[k]]; C = ad(L.V[k])
    rows, cols, vals = [], [], []
    for e, (x, y) in enumerate(L.edges):
        xp, yp = vmap[x], vmap[y]
        if (xp, yp) in L.eid:
            f = L.eid[(xp, yp)]; B = C
        else:
            f = L.eid[(yp, xp)]; B = -ad(U[(yp, xp)]) @ C
        for i in range(3):
            for j in range(3):
                if abs(B[i, j]) > 0:
                    rows.append(3 * f + i); cols.append(3 * e + j); vals.append(B[i, j])
    RL = sp.csr_matrix((vals, (rows, cols)), shape=(3 * L.nE, 3 * L.nE))
    rows, cols, vals = [], [], []
    for x in range(L.nV):
        for i in range(3):
            for j in range(3):
                rows.append(3 * vmap[x] + i); cols.append(3 * x + j); vals.append(C[i, j])
    RS = sp.csr_matrix((vals, (rows, cols)), shape=(3 * L.nV, 3 * L.nV))
    return RL, RS


def isotypic(L, U, rng):
    a = rng.normal(size=9); b = rng.normal(size=9)
    ZL = sp.csr_matrix((3 * L.nE, 3 * L.nE)); ZS = sp.csr_matrix((3 * L.nV, 3 * L.nV))
    for c, K in enumerate(L.classes):
        for k in K:
            RL, RS = rep(L, U, k, "L"); ZL = ZL + a[c] * RL; ZS = ZS + a[c] * RS
            RL, RS = rep(L, U, k, "R"); ZL = ZL + b[c] * RL; ZS = ZS + b[c] * RS
    ZL = ZL.toarray(); ZS = ZS.toarray()
    sym = max(np.abs(ZL - ZL.T).max(), np.abs(ZS - ZS.T).max())
    wl, vl = np.linalg.eigh(0.5 * (ZL + ZL.T)); ws = np.linalg.eigvalsh(0.5 * (ZS + ZS.T))
    scale = max(np.abs(wl).max(), 1.0)
    groups = []
    for i in np.argsort(wl):
        if groups and abs(wl[i] - groups[-1][0]) < 1e-7 * scale:
            groups[-1][1].append(i)
        else:
            groups.append([wl[i], [i]])
    comps = []
    for val, ids in groups:
        blind = bool(np.min(np.abs(ws - val)) > 1e-6 * scale)
        comps.append(dict(value=float(val), dim=len(ids), blind=blind, vecs=vl[:, ids]))
    return comps, sym


def run_s(L, s, rng, comps=None):
    U = L.background(s)
    g, H = grad_hess(L, U)
    G = gauge_map(L, U)
    Uu, sv, _ = np.linalg.svd(G, full_matrices=True)
    r = int(np.sum(sv > 1e-10 * sv.max()))
    Q, P = Uu[:, :r], Uu[:, r:]
    K = Q.T @ G @ G.T @ Q
    Sl = P.T @ H @ P
    ws, vs = np.linalg.eigh(Sl)
    if comps is None:
        comps, _ = isotypic(L, U, rng)
    B = np.hstack([c["vecs"] for c in comps if c["blind"]])
    out = dict(s=s, grad_norm=float(np.linalg.norm(g)), rank_G=r,
               n_components=len(comps), n_blind=sum(c["blind"] for c in comps),
               blind_dims=[c["dim"] for c in comps if c["blind"]], blind_total=int(B.shape[1]))
    # L1
    GtB = float(np.abs(G.T @ B).max())
    HB = H @ B; MB = B.T @ HB
    inv_H = float(np.abs(HB - B @ MB).max())
    mu = np.linalg.eigvalsh(0.5 * (MB + MB.T))
    l1 = []
    for al in ALPHAS:
        A = H + al * G @ G.T
        AB = A @ B; MA = B.T @ AB
        inv_A = float(np.abs(AB - B @ MA).max())
        muA = np.linalg.eigvalsh(0.5 * (MA + MA.T))
        lam = np.linalg.eigvalsh(A)
        scale = np.abs(lam).max()
        l1.append(dict(alpha=al, invariance=inv_A / scale, spec_diff=float(np.abs(muA - mu).max() / scale)))
    # blind spectrum is the slice's: B inside ker G*, S-invariant
    PB = P.T @ B
    slice_inv = float(np.abs(Sl @ PB - PB @ (PB.T @ Sl @ PB)).max())
    out["L1"] = dict(GstarB=GtB, H_invariance=inv_H, slice_invariance=slice_inv, per_alpha=l1,
                     pass_=bool(GtB <= 1e-12 and all(d["spec_diff"] <= 1e-11 and d["invariance"] <= 1e-11 for d in l1)
                                and slice_inv <= 1e-10))
    # L2 nesting
    prev = None; nest_ok = True; worst_mono = 0.0; worst_cauchy = 0.0
    m = Sl.shape[0]
    lams = {}
    for al in ALPHAS:
        lam = np.linalg.eigh(H + al * G @ G.T)
        lams[al] = lam
        ev = lam[0]
        worst_cauchy = max(worst_cauchy, float(np.max(ev[:m] - ws)))
        if prev is not None:
            worst_mono = max(worst_mono, float(np.max(prev - ev)))
        prev = ev
    out["L2"] = dict(worst_decrease=worst_mono, worst_above_slice=worst_cauchy,
                     pass_=bool(worst_mono <= 1e-10 and worst_cauchy <= 1e-10))
    # L3 rival: lowest slice eigenvalue outside the blind components
    lift = P @ vs
    ov = np.linalg.norm(B.T @ lift, axis=0)
    nonblind = [i for i in range(m) if ov[i] < 1e-6]
    i0 = nonblind[0]; lamS = ws[i0]
    mult = [i for i in nonblind if abs(ws[i] - lamS) < 1e-8 * max(1, abs(lamS))]
    Vm = vs[:, mult]
    C = P.T @ H @ Q
    Mc = -Vm.T @ C @ np.linalg.solve(K, C.T @ Vm)
    cpred = np.linalg.eigvalsh(0.5 * (Mc + Mc.T))
    Um = P @ Vm

    def branch(al):
        w, v = lams[al]
        ovl = np.linalg.norm(Um.T @ v, axis=0)
        pick = np.argsort(-ovl)[:len(mult)]
        return float(np.min(w[pick]))
    f = {al: al * (branch(al) - lamS) for al in (64, 128)}
    rich = 2 * f[128] - f[64]
    out["L3"] = dict(rival=float(lamS), multiplicity=len(mult), c_pred=float(cpred.min()), c_richardson=float(rich),
                     rel=float(abs(rich - cpred.min()) / max(abs(cpred.min()), 1e-300)),
                     scored=bool(np.linalg.norm(g) > 1e-6),
                     pass_=bool(cpred.min() < 0 and abs(rich - cpred.min()) <= 0.01 * abs(cpred.min())))
    # reported
    blind_low = float(mu.min())
    out["reported"] = dict(slice_floor=float(ws[0]), blind_floor=blind_low, blind_is_floor=bool(blind_low <= ws[0] + 1e-9),
                           A1_floor=float(lams[1][0][0]), observer_share_at_floor=float(ws[0] - lams[1][0][0]))
    return out, comps, (H, G, g)


def main():
    rng = np.random.default_rng(20261202)
    L = Lattice()
    res = dict(registration="docs/research/the-gauge-observer-on-the-lattice-prereg-2026-12-02.md",
               lattice=dict(vertices=120, links=720, triangles=1200))
    # C0
    U = L.background(0.5)
    g, H = grad_hess(L, U)
    G = gauge_map(L, U)
    comm = 0.0
    for k in rng.choice(120, 6, replace=False):
        for side in ("L", "R"):
            RL, RS = rep(L, U, int(k), side)
            comm = max(comm, float(np.abs(RL @ H - (RL.T @ H.T).T).max()), float(np.abs(RL @ G - (RS.T @ G.T).T).max()))
    # finite-difference second derivative of the action
    fd = 0.0; scale = np.abs(H).max(); d = 1e-4
    for _ in range(60):
        i, j = rng.integers(0, 2160, 2)
        if rng.random() < 0.3:
            j = 3 * (i // 3) + rng.integers(0, 3)
        def Sx(di, dj):
            A = np.zeros(2160); A[i] += di; A[j] += dj
            return action(L, U, A)
        v = (Sx(d, d) - Sx(d, -d) - Sx(-d, d) + Sx(-d, -d)) / (4 * d * d)
        fd = max(fd, abs(v - H[i, j]) / scale)
    flat = {}
    for s in (0.0, 1.0):
        Uf = L.background(s); gf, Hf = grad_hess(L, Uf); Gf = gauge_map(L, Uf)
        flat[str(s)] = dict(HG=float(np.abs(Hf @ Gf).max()), grad=float(np.linalg.norm(gf)), action=float(action(L, Uf)))
    res["C0"] = dict(symmetry_commutator=comm, fd_hessian_rel=fd, flat=flat,
                     pass_=bool(comm <= 1e-11 and fd <= 1e-6 and all(v["HG"] <= 1e-10 for v in flat.values())))
    print("C0", res["C0"], flush=True)
    comps, symZ = isotypic(L, U, rng)
    res["components"] = dict(class_sum_symmetry=symZ, n=len(comps), blind=[c["dim"] for c in comps if c["blind"]],
                             met=[c["dim"] for c in comps if not c["blind"]])
    res["L0"] = bool(any(c["blind"] for c in comps) and any(not c["blind"] for c in comps))
    print("components", {k: v for k, v in res["components"].items()}, "L0", res["L0"], flush=True)
    res["points"] = []
    for s in SS:
        o, _, _ = run_s(L, s, rng, comps=None)
        res["points"].append(o)
        print(json.dumps(o), flush=True)
    # L4: critical point along h^s
    def dS(s):
        Us = L.background(s); gs, _ = grad_hess(L, Us, want_h=False)
        ell = np.zeros(2160)
        th = math.pi / 5
        for e, (x, y) in enumerate(L.edges):
            h = L.V[L.h_of(x, y)]
            n = coords((h - math.cos(th) * I2) / math.sin(th))          # unit axis in tau coords, |n| = 2
            ell[3 * e:3 * e + 3] = th * n                                 # log h = th * (unit imaginary)
        return float(gs @ ell), gs, ell
    lo, hi = 0.2, 0.8
    flo = dS(lo)[0]; fhi = dS(hi)[0]
    assert flo * fhi < 0, (flo, fhi)
    for _ in range(60):
        mid = 0.5 * (lo + hi); fm = dS(mid)[0]
        if fm * flo > 0:
            lo, flo = mid, fm
        else:
            hi = mid
    s_star = 0.5 * (lo + hi)
    _, gs, ell = dS(s_star)
    o, _, (Hs, Gs, gstar) = run_s(L, s_star, rng)
    HG = float(np.abs(Hs @ Gs).max())
    res["L4"] = dict(s_star=s_star, grad_norm=float(np.linalg.norm(gstar)),
                     grad_parallel=float(abs(gs @ ell) / (np.linalg.norm(gs) * np.linalg.norm(ell) + 1e-300)),
                     HG=HG, c_rival=o["L3"]["c_pred"], c_richardson=o["L3"]["c_richardson"], point=o,
                     pass_=bool(HG <= 1e-8 and abs(o["L3"]["c_pred"]) <= 1e-8))
    print("L4", {k: v for k, v in res["L4"].items() if k != "point"}, flush=True)
    res["summary"] = dict(C0=res["C0"]["pass_"], L0=res["L0"],
                          L1=all(p["L1"]["pass_"] for p in res["points"]), L2=all(p["L2"]["pass_"] for p in res["points"]),
                          L3=all(p["L3"]["pass_"] for p in res["points"] if p["L3"]["scored"]), L4=res["L4"]["pass_"])
    print("SUMMARY", res["summary"], flush=True)
    (HERE / "lattice.json").write_text(json.dumps(res, indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
