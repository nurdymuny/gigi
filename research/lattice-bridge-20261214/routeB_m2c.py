"""Route B, variant (c) (registration amendment 2): the Whitney-Wilson scheme with the sphere's metric pulled back to
each flat tetrahedron by the radial projection x -> x/|x|. Same twist, coboundary and face curvatures as variant (b)
(routeB_m2); the per-tetrahedron scalar masses and curvature integrals use the metric, in coordinates y with
x = x0 + E y:
    G = (E^T E - c c^T) / |x|^2,  c = E^T x / |x|
    1-forms  int c_p^T G^-1 c_q sqrt(det G) dy;   2-forms  int w_f^T G w_h / sqrt(det G) dy;
    curvature  int w_f^T G (c_p x c_q) / sqrt(det G) dy
(c, w the y-components of the Whitney forms), with the rule that is part of the scheme: Stroud's conical product rule,
4 Gauss-Jacobi points per direction, averaged over the 24 vertex orderings (1536 points).
usage: python3.11 routeB_m2c.py LEVEL     (the checks: Euclidean reproduction, volume, s = 0, equivariance, gauge
                                           covariance, positivity)
"""
import itertools
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import eigsh
from scipy.special import roots_jacobi, roots_legendre

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_m2 as M2                      # noqa: E402
import stageB_measure as SB                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402

PAIRS, TRIPLES = M2.PAIRS, M2.TRIPLES
DL = np.array([[-1.0, -1.0, -1.0], [1.0, 0, 0], [0, 1.0, 0], [0, 0, 1.0]])     # d lambda_v in y-coordinates


def symmetric_rule(n=4):
    x1, w1 = roots_jacobi(n, 2, 0); x2, w2 = roots_jacobi(n, 1, 0); x3, w3 = roots_legendre(n)
    t1, t2, t3 = (1 + x1) / 2, (1 + x2) / 2, (1 + x3) / 2
    w1, w2, w3 = w1 / 8, w2 / 4, w3 / 2
    L, W = [], []
    for a in range(n):
        for b in range(n):
            for c in range(n):
                l1 = t1[a]; l2 = t2[b] * (1 - t1[a]); l3 = t3[c] * (1 - t1[a]) * (1 - t2[b])
                L.append([1 - l1 - l2 - l3, l1, l2, l3]); W.append(6 * w1[a] * w2[b] * w3[c])
    L, W = np.array(L), np.array(W)
    Ls = np.concatenate([L[:, list(p)] for p in itertools.permutations(range(4))])
    Ws = np.concatenate([W / 24 for _ in range(24)])
    return Ls, Ws                                             # barycentric points, weights summing to 1


RULE = symmetric_rule()


def forms_at(lam):
    """y-components of the Whitney 1-forms (6, 3) and 2-form proxies (4, 3) at barycentric point lam."""
    Wp = np.array([lam[i] * DL[j] - lam[j] * DL[i] for i, j in PAIRS])
    Wf = np.array([2 * (lam[i] * np.cross(DL[j], DL[k]) + lam[j] * np.cross(DL[k], DL[i]) + lam[k] * np.cross(DL[i], DL[j]))
                   for i, j, k in TRIPLES])
    return Wp, Wf


FORMS = [forms_at(l) for l in RULE[0]]
CROSS = [np.array([[np.cross(Wp[p], Wp[q]) for q in range(6)] for p in range(6)]) for Wp, _ in FORMS]      # (6, 6, 3)


def metric_masses(P, T, euclid=False):
    """Scalar masses (nT,6,6), (nT,4,4), curvature integrals (nT,4,6,6) and volumes with the pulled-back metric
    (euclid=True: the Euclidean metric of the flat tetrahedron, G = E^T E, a control)."""
    X = P[T]
    E = np.transpose(X[:, 1:] - X[:, :1], (0, 2, 1))           # (nT, 4, 3)
    Gam = np.einsum("tak,tal->tkl", E, E)
    nT = len(T)
    M1 = np.zeros((nT, 6, 6)); M2_ = np.zeros((nT, 4, 4)); I = np.zeros((nT, 4, 6, 6)); vol = np.zeros(nT)
    for (lam, wq), (Wp, Wf), Cx in zip(zip(*RULE), FORMS, CROSS):
        if euclid:
            G = Gam
        else:
            x = np.einsum("v,tva->ta", lam, X)
            r = np.linalg.norm(x, axis=1)
            c = np.einsum("tak,ta->tk", E, x / r[:, None])
            G = (Gam - np.einsum("tk,tl->tkl", c, c)) / (r ** 2)[:, None, None]
        Gi = np.linalg.inv(G)
        sd = np.sqrt(np.linalg.det(G))
        w = wq / 6.0
        M1 += np.einsum("pa,tab,qb->tpq", Wp, Gi, Wp) * (w * sd)[:, None, None]
        GW = np.einsum("tab,fb->tfa", G, Wf)                    # (nT, 4, 3)
        M2_ += np.einsum("tfa,ha->tfh", GW, Wf) * (w / sd)[:, None, None]
        I += np.einsum("tfa,pqa->tfpq", GW, Cx) * (w / sd)[:, None, None, None]
        vol += w * sd
    return M1, M2_, I, vol


def build_c(C, bg, chunk=6000):
    T = M2.tets_of(C)
    n3 = 3 * C.nE
    M1W = sp.csr_matrix((n3, n3)); KW = sp.csr_matrix((n3, n3)); CW = sp.csr_matrix((n3, n3))
    volume = 0.0
    for c0 in range(0, len(T), chunk):
        Tc = T[c0:c0 + chunk]
        M1t, M2t, It, vol = metric_masses(C.P, Tc)
        volume += float(vol.sum())
        eidx, A = M2.local_frames(C, bg["adU"], Tc)
        M1W = M1W + M2.assemble(M2.m1_average(M1t, A), eidx, C.nE)
        KW = KW + M2.assemble(M2.k_average(M2t, A), eidx, C.nE)
        CW = CW + M2.assemble(M2.cw_average(It, A, M2.local_U(bg["U"], eidx)), eidx, C.nE)
    return dict(M1W=M1W.tocsr(), KW=KW.tocsr(), CW=CW.tocsr(), HWc=(KW + CW).tocsr(), T=T, volume=volume)


if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:6.1f}s] {s}", flush=True)       # noqa: E731
    level = sys.argv[1] if len(sys.argv) > 1 else "1"
    C = SB.Complex(int(level)) if level in ("0", "1") else L2.ComplexV2(L2.ALPHA_V2W)
    T = M2.tets_of(C)
    Ls, Ws = RULE
    mono = max(abs(float(Ws @ np.prod(Ls ** np.array(al), axis=1)) - math.prod(math.factorial(a) for a in al) * 6 / math.factorial(sum(al) + 3))
               / (math.prod(math.factorial(a) for a in al) * 6 / math.factorial(sum(al) + 3))
               for al in [(3, 0, 0, 0), (1, 1, 1, 0), (2, 2, 1, 1), (4, 0, 2, 1), (0, 3, 3, 1), (7, 0, 0, 0)])
    log(f"level {level}: {len(T)} tetrahedra; symmetric rule: {len(Ws)} points, weights sum {Ws.sum():.15f}, worst relative "
        f"error on monomials up to degree 7: {mono:.1e}")
    # (1) the Euclidean metric reproduces the exact Whitney masses and curvature integrals
    e1, e2, eI, ev = metric_masses(C.P, T[:300], euclid=True)
    w1, w2 = M2.whitney_batch(C.P, T[:300]); g_, v_ = M2.tet_geometry(C.P, T[:300]); wI = M2.curvature_integrals(g_, v_)
    rr = lambda a, b: float(np.abs(a - b).max() / np.abs(b).max())         # noqa: E731
    log(f"Euclidean metric vs exact: M1 {rr(e1, w1):.1e}, M2 {rr(e2, w2):.1e}, curvature integrals {rr(eI, wI):.1e}, "
        f"volumes {rr(ev, v_):.1e}")
    # (2) s = 0 and the volume
    bg0 = C.background(0.0)
    O0 = build_c(C, bg0)
    eidx = np.array([[C.eid[(int(t[i]), int(t[j]))] for i, j in PAIRS] for t in T])
    tri = {tuple(int(v) for v in f): k for k, f in enumerate(C.tris)}
    fids = np.array([[tri[(int(t[i]), int(t[j]), int(t[k]))] for i, j, k in TRIPLES] for t in T])
    s1, s2, _, _ = metric_masses(C.P, T)

    def asm(B, idx, n):
        k = idx.shape[1]
        M = sp.csr_matrix((B.ravel(), (np.repeat(idx, k, axis=1).ravel(), np.tile(idx, (1, k)).ravel())), shape=(n, n))
        return 0.5 * (M + M.T)
    r_, c_, v__ = [], [], []
    for k, (i, j, l) in enumerate(C.tris):
        for e, s in (((j, l), 1), ((i, l), -1), ((i, j), 1)):
            r_.append(k); c_.append(C.eid[e]); v__.append(s)
    D1 = sp.csr_matrix((v__, (r_, c_)), shape=(len(C.tris), C.nE))
    S1 = asm(s1, eidx, C.nE); S2 = asm(s2, fids, len(C.tris))
    I3 = sp.eye(3)
    rs = lambda X, Y: abs(X - Y).max() / abs(Y).max()                      # noqa: E731
    log(f"s = 0: |CW| {abs(O0['CW']).max():.1e}; |M1W - M1 (x) I3| {rs(O0['M1W'], sp.kron(S1, I3)):.1e}; |KW - D1^T M2 D1 (x) I3| "
        f"{rs(O0['KW'], sp.kron(D1.T @ S2 @ D1, I3)):.1e}; pulled-back volume {O0['volume']:.10f} (2 pi^2 = {2 * math.pi ** 2:.10f})")
    # (3) s = 1/2: equivariance, gauge covariance, positivity
    bg = C.background(0.5)
    O = build_c(C, bg)
    rng = np.random.default_rng(11)
    X = rng.standard_normal((3 * C.nE, 2))
    eq = {}
    for name in ("M1W", "KW", "CW", "HWc"):
        ref = X.T @ (O[name] @ X); w_ = 0.0
        for side in ("L", "R"):
            for k in (7, 33, 91):
                gX = C.apply_rep(k, side, X.reshape(C.nE, 3, -1), bg["adU"]).reshape(X.shape)
                w_ = max(w_, float(abs(gX.T @ (O[name] @ gX) - ref).max() / abs(ref).max()))
        eq[name] = w_
    log("s = 1/2: equivariance (six group elements) " + ", ".join(f"{k} {v:.1e}" for k, v in eq.items()))
    g = M2.random_su2(rng, C.n)
    Ed = np.array(C.edges)
    Ug = np.einsum("eab,ebc,edc->ead", g[Ed[:, 0]], bg["U"], g[Ed[:, 1]].conj())
    Og = build_c(C, dict(U=Ug, adU=SB.ad_batch(Ug)))
    Xg = np.einsum("eij,ejm->eim", SB.ad_batch(g)[Ed[:, 0]], X.reshape(C.nE, 3, -1)).reshape(X.shape)
    gc = {name: float(abs(Xg.T @ (Og[name] @ Xg) - X.T @ (O[name] @ X)).max() / abs(X.T @ (O[name] @ X)).max())
          for name in ("M1W", "KW", "CW", "HWc")}
    log("s = 1/2: gauge covariance (random g at every vertex) " + ", ".join(f"{k} {v:.1e}" for k, v in gc.items()))
    sym = max(float(abs(O[k] - O[k].T).max()) for k in ("M1W", "HWc"))
    lmin = float(eigsh(O["M1W"], k=1, sigma=0, which="LM", return_eigenvectors=False)[0]) if C.nE < 20000 else float("nan")
    log(f"s = 1/2: symmetry {sym:.1e}; smallest eigenvalue of M1W {lmin:.4e}")
