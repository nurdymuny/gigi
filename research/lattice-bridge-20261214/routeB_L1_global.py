"""Route B, L1 (registration: lattice-routeB-L1-twisted-consistency-registration-2026-12-16.md): the global checks N2
(the curvature term, registered) and N3, N4 (mass and curl energy, diagnostics), for variant (c) on the interpolant
X = I_h a of three random polynomial fields, against exact continuum integrals over the unit S^3.

Continuum: the 600 tetrahedra of level 0 pulled back to the sphere, a degree-15 collapsed Gauss rule on each, with the
pulled-back volume element (checked: total 2 pi^2). At each point y, the left-invariant orthonormal frame e_k = y i_k;
a(e_k) from the field; F(e_i, e_j) and (d_A a)(e_i, e_j) from tiny-loop holonomies (routeB_L1, Richardson), so that
the conventions are the scheme's own. Densities: |a|^2 = sum_k |a(e_k)|^2; |d_A a|^2 = sum_{i<j} |d_A a(e_i, e_j)|^2;
<F, [a ^ a]> = sum_{i<j} F(e_i, e_j) . 2 a(e_i) x a(e_j).
Discrete: M1W, KW, CW of variant (c) (routeB_m2c.build_c) at the prescribed midpoint; untwisted control: s = 0 (no
background), with the scalar sphere-metric Whitney masses and the plain de Rham map.
usage: python3.11 routeB_L1_global.py OUT.json
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.special import roots_jacobi, roots_legendre

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_L1 as L                       # noqa: E402
import routeB_m2c as MC                     # noqa: E402
import stageB_measure as SB                 # noqa: E402

M2 = MC.M2
UNITS = np.eye(4)[1:]                       # i, j, k as quaternions


def conical(n):
    x1, w1 = roots_jacobi(n, 2, 0); x2, w2 = roots_jacobi(n, 1, 0); x3, w3 = roots_legendre(n)
    t1, t2, t3 = (1 + x1) / 2, (1 + x2) / 2, (1 + x3) / 2
    Lm, W = [], []
    for a in range(n):
        for b in range(n):
            for c in range(n):
                l1 = t1[a]; l2 = t2[b] * (1 - t1[a]); l3 = t3[c] * (1 - t1[a]) * (1 - t2[b])
                Lm.append([1 - l1 - l2 - l3, l1, l2, l3]); W.append(6 * w1[a] / 8 * w2[b] / 4 * w3[c] / 2)
    return np.array(Lm), np.array(W)


def sphere_points(n=8):
    C0 = SB.Complex(0)
    T = M2.tets_of(C0)
    Lm, W = conical(n)
    X = C0.P[T]                                                      # (600, 4, 4)
    E = np.transpose(X[:, 1:] - X[:, :1], (0, 2, 1))
    Gam = np.einsum("tak,tal->tkl", E, E)
    pts, wts = [], []
    for lam, w in zip(Lm, W):
        x = np.einsum("v,tva->ta", lam, X); r = np.linalg.norm(x, axis=1)
        c = np.einsum("tak,ta->tk", E, x / r[:, None])
        G = (Gam - np.einsum("tk,tl->tkl", c, c)) / (r ** 2)[:, None, None]
        pts.append(x / r[:, None]); wts.append(w / 6 * np.sqrt(np.linalg.det(G)))
    return np.concatenate(pts), np.concatenate(wts)


def frame(y):
    Y = L.qm(y)
    return np.stack([L.mq(Y @ L.qm(np.broadcast_to(u, y.shape))) for u in UNITS], -2)        # (..., 3, 4)


def two_form(fn, y, ei, ej):
    """Richardson-extrapolated 2 * (tiny-loop quantity) / delta^2 on the geodesic triangle y, y + d ei, y + d ej."""
    D = []
    for k in range(3):
        d = L.DELTA / 2 ** k
        D.append(2 * fn(y, L.normalize(y + d * ei), L.normalize(y + d * ej)) / d ** 2)
    return (8 * D[2] - 6 * D[1] + D[0]) / 3


def curvature_loop(y, y1, y2):
    W = L.transport(y, y1) @ L.transport(y1, y2) @ L.transport(y2, y)
    P = 0.5 * (W - np.conj(np.swapaxes(W, -1, -2)))
    c = L.coords(P)
    s = 0.5 * np.linalg.norm(c, axis=-1); co = 0.5 * np.einsum("...aa->...", W).real
    phi = np.arctan2(s, co)
    return c * np.where(s > 0, phi / np.where(s > 0, s, 1.0), 1.0)[..., None]


def continuum(fld, y, w, chunk=20000):
    tot = dict(mass=0.0, curl=0.0, curv=0.0)
    for c0 in range(0, len(y), chunk):
        yy, ww = y[c0:c0 + chunk], w[c0:c0 + chunk]
        e = frame(yy)
        a = [fld(yy, e[:, k]) for k in range(3)]
        tot["mass"] += float(ww @ sum((ak ** 2).sum(-1) for ak in a))
        curl = curv = 0.0
        for i, j in ((0, 1), (0, 2), (1, 2)):
            dA = two_form(lambda p, q, r: L.lin_hol(fld, p, q, r), yy, e[:, i], e[:, j])
            curl = curl + (dA ** 2).sum(-1)
            if L.S != 0:
                Fij = two_form(curvature_loop, yy, e[:, i], e[:, j])
                curv = curv + (Fij * 2 * np.cross(a[i], a[j])).sum(-1)
        tot["curl"] += float(ww @ curl)
        if L.S != 0:
            tot["curv"] += float(ww @ curv)
    return tot


def interpolant(C, fld):
    E = np.array(C.edges)
    X = np.zeros((C.nE, 3))
    for c0 in range(0, len(E), 20000):
        sl = slice(c0, c0 + 20000)
        X[sl] = L.duhamel(fld, C.P[E[sl, 0]], C.P[E[sl, 1]])
    return X.ravel()


def scalar_ops(C):
    T = M2.tets_of(C)
    eidx = np.array([[C.eid[(int(t[i]), int(t[j]))] for i, j in M2.PAIRS] for t in T])
    tri = {tuple(int(v) for v in f): k for k, f in enumerate(C.tris)}
    fids = np.array([[tri[(int(t[i]), int(t[j]), int(t[k]))] for i, j, k in M2.TRIPLES] for t in T])
    s1 = np.zeros((len(T), 6, 6)); s2 = np.zeros((len(T), 4, 4))
    for c0 in range(0, len(T), 6000):
        a, b, _, _ = MC.metric_masses(C.P, T[c0:c0 + 6000]); s1[c0:c0 + 6000] = a; s2[c0:c0 + 6000] = b

    def asm(B, idx, n):
        k = idx.shape[1]
        Mx = sp.csr_matrix((B.ravel(), (np.repeat(idx, k, axis=1).ravel(), np.tile(idx, (1, k)).ravel())), shape=(n, n))
        return 0.5 * (Mx + Mx.T)
    r_, c_, v_ = [], [], []
    for k, (i, j, l) in enumerate(C.tris):
        for e, s in (((j, l), 1), ((i, l), -1), ((i, j), 1)):
            r_.append(k); c_.append(C.eid[e]); v_.append(s)
    D1 = sp.csr_matrix((v_, (r_, c_)), shape=(len(C.tris), C.nE))
    I3 = sp.eye(3)
    return sp.kron(asm(s1, eidx, C.nE), I3).tocsr(), sp.kron(D1.T @ asm(s2, fids, len(C.tris)) @ D1, I3).tocsr()


if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    fields = [L.Field(np.random.default_rng(7 + k)) for k in range(3)]
    y, w = sphere_points(8)
    y2, w2 = sphere_points(10)
    log(f"continuum rule: {len(w)} points, volume {w.sum():.12f} (2 pi^2 = {2 * math.pi ** 2:.12f}); check rule {len(w2)} points, "
        f"volume {w2.sum():.12f}")
    cont = {}
    for s_ in (0.5, 0.0):
        L.S = s_
        cont[s_] = [continuum(f, y, w) for f in fields]
        chk = continuum(fields[0], y2, w2)
        log(f"s = {s_}: continuum integrals per field {[{k: round(v, 8) for k, v in c.items()} for c in cont[s_]]}; "
            f"rule check (field 0, finer rule) {{{', '.join(f'{k}: {abs(chk[k] - cont[s_][0][k]) / max(abs(chk[k]), 1e-30):.1e}' for k in chk)}}}")
    out = dict(continuum={str(k): v for k, v in cont.items()}, meshes={})
    for name in ("0", "1", "2w", "1m", "2wm"):
        C, info = L.mesh(name)
        E = np.array(C.edges)
        hmax = float(np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E[:, 0]], C.P[E[:, 1]]), -1, 1)).max())
        row = dict(info=info, h=hmax)
        L.S = 0.5
        O = MC.build_c(C, C.background(0.5))
        tw = []
        for f, c in zip(fields, cont[0.5]):
            X = interpolant(C, f)
            tw.append(dict(mass=float(X @ (O["M1W"] @ X)), curl=float(X @ (O["KW"] @ X)), curv=float(X @ (O["CW"] @ X)),
                           rel_mass=float(X @ (O["M1W"] @ X)) / c["mass"] - 1, rel_curl=float(X @ (O["KW"] @ X)) / c["curl"] - 1,
                           rel_curv=float(X @ (O["CW"] @ X)) / c["curv"] - 1))
        L.S = 0.0
        M0, K0 = scalar_ops(C)
        un = []
        for f, c in zip(fields, cont[0.0]):
            X = interpolant(C, f)
            un.append(dict(rel_mass=float(X @ (M0 @ X)) / c["mass"] - 1, rel_curl=float(X @ (K0 @ X)) / c["curl"] - 1))
        row.update(twisted=tw, untwisted=un)
        out["meshes"][name] = row
        log(f"mesh {name} (h {hmax:.4f}): twisted rel errors mass {[round(r['rel_mass'], 6) for r in tw]}, curl "
            f"{[round(r['rel_curl'], 6) for r in tw]}, curvature {[round(r['rel_curv'], 6) for r in tw]}; untwisted mass "
            f"{[round(r['rel_mass'], 6) for r in un]}, curl {[round(r['rel_curl'], 6) for r in un]}")
        json.dump(out, open(sys.argv[1], "w"), indent=1)
    for a_, b_ in (("1", "2w"), ("1m", "2wm")):
        A_, B_ = out["meshes"][a_], out["meshes"][b_]
        for key in ("rel_mass", "rel_curl", "rel_curv"):
            r = [abs(x[key]) / abs(y_[key]) for x, y_ in zip(A_["twisted"], B_["twisted"])]
            log(f"{a_} -> {b_}: twisted {key} error ratios {[round(v, 2) for v in r]}")
        for key in ("rel_mass", "rel_curl"):
            r = [abs(x[key]) / abs(y_[key]) for x, y_ in zip(A_["untwisted"], B_["untwisted"])]
            log(f"{a_} -> {b_}: untwisted {key} error ratios {[round(v, 2) for v in r]}")
