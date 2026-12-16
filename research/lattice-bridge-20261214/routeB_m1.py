"""Route B, milestone M1 (registration: docs/research/lattice-routeB-registration-2026-12-15.md): the flat check at s = 0.
The trivial connection splits su(2) into three identical copies, so the scalar (abelian) Maxwell eigenproblem suffices:
  Whitney:  D1^T M2 D1 x = lambda M1 x   (consistent Whitney 1- and 2-form mass matrices, flat tetrahedra in R^4)
  DEC:      D1^T diag(*2) D1 x = lambda diag(*1) x   (the weighted Wilson scheme's diagonal stars)
on level 0, level 1 and V2w; the smooth coexact 1-form spectrum of the unit S^3 starts at 4 (multiplicity 6), then 9.
Validation: D1 D0 = 0; per tetrahedron, D1^T M2 D1 equals the directly integrated curl.curl of the Whitney 1-forms.
usage: python3.11 routeB_m1.py OUT.json
"""
import itertools
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import eigsh
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageB_measure as SB                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402

PAIRS = list(itertools.combinations(range(4), 2))       # local edges (i<j)
TRIPLES = list(itertools.combinations(range(4), 3))     # local faces (i<j<k)


def mesh(name):
    if name == "0":
        C = SB.Complex(0)
    elif name == "1":
        C = SB.Complex(1)
    else:
        C = L2.ComplexV2(L2.ALPHA_V2W)
    if not hasattr(C, "tets") or C.tets is None:
        C.tets = np.unique(np.sort(ConvexHull(C.P).simplices, axis=1), axis=0)
    return C


def local_frame(X):
    """Orthonormal coordinates (4 x 3) of the 4 points X (4 x 4, in R^4) within their affine hull."""
    A = X[1:] - X[0]
    Qm, _ = np.linalg.qr(A.T)                            # 4 x 3 orthonormal basis of the span of the edge vectors
    return (X - X[0]) @ Qm


def tet_whitney(X):
    """Whitney 1- and 2-form mass matrices (6x6, 4x4) and the direct curl.curl (6x6) on one flat tetrahedron."""
    Y = local_frame(X)
    Mx = np.hstack([Y, np.ones((4, 1))])                 # lambda_i(y) = a_i . y + b_i  <=>  Mx @ [a;b] = I
    coef = np.linalg.inv(Mx)                             # column i: (a_i, b_i)
    g = coef[:3].T                                       # gradients (4 x 3)
    vol = abs(np.linalg.det(Y[1:] - Y[0])) / 6
    L = vol * (np.ones((4, 4)) + np.eye(4)) / 20         # int lambda_a lambda_b
    G = g @ g.T                                          # grad lambda_a . grad lambda_b
    M1 = np.zeros((6, 6))
    for p, (i, j) in enumerate(PAIRS):
        for q, (k, l) in enumerate(PAIRS):
            M1[p, q] = L[i, k] * G[j, l] - L[i, l] * G[j, k] - L[j, k] * G[i, l] + L[j, l] * G[i, k]
    # Whitney 2-forms: W_ijk = 2 (l_i gj x gk + l_j gk x gi + l_k gi x gj)
    def terms(i, j, k):
        return [(i, np.cross(g[j], g[k])), (j, np.cross(g[k], g[i])), (k, np.cross(g[i], g[j]))]
    M2 = np.zeros((4, 4))
    for p, f in enumerate(TRIPLES):
        for q, h in enumerate(TRIPLES):
            M2[p, q] = 4 * sum(L[a, b] * float(u @ v) for a, u in terms(*f) for b, v in terms(*h))
    curl = np.array([2 * np.cross(g[i], g[j]) for i, j in PAIRS])     # curl W_ij (constant)
    K = vol * curl @ curl.T
    return M1, M2, K


def assemble(C):
    E = [tuple(e) for e in np.array(C.edges)]
    F = [tuple(f) for f in np.array(C.tris)]
    eid = {e: k for k, e in enumerate(E)}; fid = {f: k for k, f in enumerate(F)}
    nV, nE, nF = len(C.P), len(E), len(F)
    D0 = sp.coo_matrix((np.r_[-np.ones(nE), np.ones(nE)], (np.r_[np.arange(nE), np.arange(nE)],
                        np.r_[[e[0] for e in E], [e[1] for e in E]])), shape=(nE, nV)).tocsr()
    r, c, v = [], [], []
    for k, (i, j, l) in enumerate(F):                    # boundary of (i,j,l) = (j,l) - (i,l) + (i,j)
        for e, s in (((j, l), 1), ((i, l), -1), ((i, j), 1)):
            r.append(k); c.append(eid[e]); v.append(s)
    D1 = sp.coo_matrix((v, (r, c)), shape=(nF, nE)).tocsr()
    rows1, cols1, vals1, rows2, cols2, vals2 = [], [], [], [], [], []
    worst = 0.0
    for T in np.array(C.tets):
        T = np.sort(T)
        M1t, M2t, Kt = tet_whitney(C.P[T])
        ge = [eid[(T[i], T[j])] for i, j in PAIRS]
        gf = [fid[(T[i], T[j], T[k])] for i, j, k in TRIPLES]
        # local incidence (faces x edges) and the per-tetrahedron identity D1^T M2 D1 = K
        Dl = np.zeros((4, 6))
        for p, (i, j, k) in enumerate(TRIPLES):
            for e, s in (((j, k), 1), ((i, k), -1), ((i, j), 1)):
                Dl[p, PAIRS.index(e)] = s
        worst = max(worst, float(np.abs(Dl.T @ M2t @ Dl - Kt).max() / max(np.abs(Kt).max(), 1e-300)))
        rows1 += [a for a in ge for _ in ge]; cols1 += ge * 6; vals1 += list(M1t.ravel())
        rows2 += [a for a in gf for _ in gf]; cols2 += gf * 4; vals2 += list(M2t.ravel())
    M1 = sp.coo_matrix((vals1, (rows1, cols1)), shape=(nE, nE)).tocsr()
    M2 = sp.coo_matrix((vals2, (rows2, cols2)), shape=(nF, nF)).tocsr()
    return D0, D1, M1, M2, worst


def lowest(K, M, sigma=6.0, k=24, below=8.0):
    vals = eigsh(K, k=k, M=M, sigma=sigma, which="LM", return_eigenvectors=False)
    vals = np.sort(vals)
    return [float(x) for x in vals if 1e-6 < x < below], [float(x) for x in vals]


if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    out = {}
    for name in ("0", "1", "2w"):
        C = mesh(name)
        D0, D1, M1, M2, worst = assemble(C)
        dd = float(abs(D1 @ D0).max())
        sym = max(float(abs(M1 - M1.T).max()), float(abs(M2 - M2.T).max()))
        mineig1 = float(eigsh(M1, k=1, which="SA", return_eigenvectors=False)[0]) if M1.shape[0] < 4000 else float("nan")
        Kw = (D1.T @ M2 @ D1).tocsr()
        w_low, w_all = lowest(Kw, M1)
        Kd = (D1.T @ sp.diags(C.star2) @ D1).tocsr()
        d_low, _ = lowest(Kd, sp.diags(C.star1).tocsr())
        E = np.array(C.edges)
        h = float(np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E[:, 0]], C.P[E[:, 1]]), -1, 1)).max())
        out[name] = dict(h=h, whitney_below8=w_low, dec_below8=d_low, D1D0=dd, symmetry=sym, curlcurl_identity=worst,
                         M1_min_eig_sample=mineig1)
        log(f"mesh {name}: {len(C.P)} points, {len(E)} links, h {h:.5f}; D1 D0 {dd:.0e}, symmetry {sym:.1e}, "
            f"D1^T M2 D1 = curl.curl per tet to {worst:.1e}")
        log(f"  Whitney lines below 8: {len(w_low)}: {[round(x, 6) for x in w_low]}")
        log(f"  DEC     lines below 8: {len(d_low)}: {[round(x, 6) for x in d_low]}")
        json.dump(out, open(sys.argv[1], "w"), indent=1)
    for a, b in (("0", "1"), ("1", "2w")):
        for kind in ("whitney", "dec"):
            ea = abs(out[a][f"{kind}_below8"][0] - 4); eb = abs(out[b][f"{kind}_below8"][0] - 4)
            log(f"order {a} -> {b}, {kind}: lowest-line error {ea:.5f} -> {eb:.5f}, p = {math.log(ea / eb) / math.log(out[a]['h'] / out[b]['h']):.2f}")
