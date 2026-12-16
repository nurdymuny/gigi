"""Route B, R1 (registration amendment 3): the rate without symmetry. Variant (c) on level 1 and V2w with every vertex
moved by a random tangent displacement (epsilon = 0.2 of its shortest link, seed 2026), same connectivity, the
prescribed restricted midpoint computed from the moved vertices. No symmetry blocks: the full slice problem
HWc x = lambda M1W x, G^T M1W x = 0, by shift-invert Lanczos at sigma = -3 with a bordered sparse factorisation; the
lowest 135 eigenvalues grouped by the smooth multiplicities below 19.5. Flat control (s = 0): the scalar Whitney
problem with the sphere's metric, clusters 4 and 9.
usage: python3.11 routeB_R1.py OUT.json MESH [moved|unmoved] [lu|lobpcg|lobpcg-exact]     (MESH 1 or 2w)
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import LinearOperator, eigsh, splu

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_flat_high as FH               # noqa: E402
import routeB_m2c as MC                     # noqa: E402
import stageB_measure as SB                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402

M2 = MC.M2
EPS, SEED, SIGMA = 0.2, 2026, -3.0
GROUPS = [(-2.0, 1), (1.0, 4), (6.0, 18), (7.0, 16), (10.0, 10), (13.0, 32), (14.0, 30), (17.0, 24)]


def signed_volumes(P, T):
    X = P[T]
    return np.linalg.det(np.concatenate([X[:, 1:] - X[:, :1], X[:, :1]], axis=1))    # 4x4: three edges and the base point


def make_mesh(name, moved):
    C = SB.Complex(1) if name == "1" else L2.ComplexV2(L2.ALPHA_V2W)
    T = M2.tets_of(C)                                    # connectivity fixed before any move
    info = dict(moved=bool(moved))
    if moved:
        rng = np.random.default_rng(SEED)
        E = np.array(C.edges)
        L = np.linalg.norm(C.P[E[:, 0]] - C.P[E[:, 1]], axis=1)
        short = np.full(C.n, np.inf)
        np.minimum.at(short, E[:, 0], L); np.minimum.at(short, E[:, 1], L)
        g = rng.standard_normal((C.n, 4))
        g -= np.einsum("va,va->v", g, C.P)[:, None] * C.P
        g /= np.linalg.norm(g, axis=1)[:, None]
        rad = EPS * short * rng.uniform(0, 1, C.n) ** (1 / 3)
        v0 = signed_volumes(C.P, T)
        P = C.P + rad[:, None] * g
        P /= np.linalg.norm(P, axis=1)[:, None]
        v1 = signed_volumes(P, T)
        info.update(orientation_kept=bool(np.all(np.sign(v0) == np.sign(v1))), min_volume_ratio=float((v1 / v0).min()),
                    max_volume_ratio=float((v1 / v0).max()), largest_move=float(np.linalg.norm(P - C.P, axis=1).max()))
        C.P = P
        C.Vm = np.array([SB.SQ3.q2m(p) for p in P])
    C.tets = T
    return C, T, info


def slice_eigs(H, M, G, k, sigma=SIGMA):
    n, g = H.shape[0], G.shape[1]
    MG = (M @ G).tocsr()
    K = sp.bmat([[H - sigma * M, MG], [MG.T, None]], format="csc")
    t0 = time.time()
    lu = splu(K, permc_spec="MMD_AT_PLUS_A", options=dict(SymmetricMode=True))
    tf = time.time() - t0

    def op(y):                                           # ARPACK's mode 3 hands over M x already: return (H - sigma M)^-1 y
        rhs = np.concatenate([y, np.zeros(g)])           # on the slice
        return lu.solve(rhs)[:n]
    OP = LinearOperator((n, n), matvec=op, dtype=float)
    vals = eigsh(H, k=k, M=M, sigma=sigma, OPinv=OP, which="LM", return_eigenvectors=False, tol=1e-12)
    return np.sort(vals), dict(factor_seconds=tf, lu_nnz=int(lu.L.nnz + lu.U.nnz))


def slice_eigs_lobpcg(H, M, G, k, rho=1e4, tol=1e-9, maxiter=500, exact_prec=False, seed=SEED, log=print):
    """The same slice eigenvalues without factorising H: LOBPCG on the pencil (P^T H P + rho (I-P)^T M (I-P), M), which
    has exactly the slice eigenvalues plus rho on the gauge directions; P = I - G (G^T M G)^-1 G^T M is the M-orthogonal
    projector onto the slice (one sparse factorisation of G^T M G). Preconditioner: incomplete LU of H + 3M (exact LU
    when exact_prec, for the level-1 validation)."""
    from scipy.sparse.linalg import lobpcg, spilu
    n = H.shape[0]
    GtM = (G.T @ M).tocsr()
    S = (GtM @ G).tocsc()
    luS = splu(S, permc_spec="MMD_AT_PLUS_A", options=dict(SymmetricMode=True))
    Gc = G.tocsr()

    def proj(X):
        return X - Gc @ luS.solve(np.asarray(GtM @ X))

    def projT(X):
        return X - M @ (Gc @ luS.solve(np.asarray(Gc.T @ X)))

    def amat(X):
        X = X.reshape(n, -1)
        PX = proj(X); Q = X - PX
        MQ = M @ Q
        return projT(H @ PX) + rho * (MQ - projT(MQ))
    A = LinearOperator((n, n), matvec=lambda x: amat(x).ravel(), matmat=amat, dtype=float)
    t0 = time.time()
    K = (H + 3.0 * M).tocsc()
    if exact_prec:
        pre = splu(K, permc_spec="MMD_AT_PLUS_A", options=dict(SymmetricMode=True))
    else:
        pre = spilu(K, drop_tol=1e-4, fill_factor=4, permc_spec="MMD_AT_PLUS_A")
    tf = time.time() - t0

    def tmat(R):
        R = R.reshape(n, -1)
        return proj(pre.solve(np.asarray(R)))
    T = LinearOperator((n, n), matvec=lambda x: tmat(x).ravel(), matmat=tmat, dtype=float)
    rng = np.random.default_rng(seed)
    X0 = proj(rng.standard_normal((n, k)))
    t1 = time.time()
    vals, vecs, hist = lobpcg(A, X0, B=M, M=T, largest=False, tol=tol, maxiter=maxiter, retResidualNormsHistory=True)
    res = hist[-1] if len(hist) else None
    return np.sort(vals), dict(prec_seconds=tf, lobpcg_seconds=time.time() - t1, iterations=len(hist),
                               max_residual=float(np.max(res)) if res is not None else None,
                               prec_nnz=int(pre.L.nnz + pre.U.nnz))


def group(vals):
    vals = np.sort(vals)
    out, i = [], 0
    for s, m in GROUPS:
        grp = vals[i:i + m]
        out.append(dict(smooth=s, mult=m, mean=float(grp.mean()), lo=float(grp[0]), hi=float(grp[-1]),
                        mean_error=float(grp.mean() - s), spread=float(grp[-1] - grp[0])))
        i += m
    gaps = [out[j + 1]["lo"] - out[j]["hi"] for j in range(len(out) - 1)]
    return out, gaps, float(vals[i]) if i < len(vals) else None


def flat(C, T):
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
    K = (D1.T @ asm(s2, fids, len(C.tris)) @ D1).tocsr()
    vals = eigsh(K, k=60, M=asm(s1, eidx, C.nE).tocsr(), sigma=7.0, which="LM", return_eigenvectors=False)
    return FH.clusters(np.array(vals))[:2]


if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    out_path, name, mode = sys.argv[1], sys.argv[2], sys.argv[3]
    C, T, info = make_mesh(name, mode == "moved")
    log(f"mesh {name} ({mode}): {C.n} points, {C.nE} links, {len(T)} tetrahedra; {info}")
    fl = flat(C, T)
    log("flat (s = 0): " + ", ".join(f"{c['smooth']} -> {c['mean']:.6f} ({c['mean_error']:+.6f}, spread {c['hi'] - c['lo']:.2e})" for c in fl))
    bg = C.background(0.5)
    O = MC.build_c(C, bg)
    G = C.gauge_map(bg)
    log(f"operators built; pulled-back volume {O['volume']:.10f}")
    solver = sys.argv[4] if len(sys.argv) > 4 else "lu"
    if solver == "lu":
        vals, sinfo = slice_eigs(O["HWc"], O["M1W"], G, k=145)
    else:
        vals, sinfo = slice_eigs_lobpcg(O["HWc"], O["M1W"], G, k=150, exact_prec=(solver == "lobpcg-exact"), log=log)
        sinfo.update(factor_seconds=sinfo["prec_seconds"], lu_nnz=sinfo["prec_nnz"])
        log(f"lobpcg: {sinfo['iterations']} iterations, largest final residual {sinfo['max_residual']:.1e}, "
            f"{sinfo['lobpcg_seconds']:.0f}s")
    grp, gaps, nxt = group(vals)
    log(f"slice solve: factorisation {sinfo['factor_seconds']:.0f}s, LU nnz {sinfo['lu_nnz']}; smallest gap between groups "
        f"{min(gaps):.4f}; first eigenvalue after the 135: {nxt}")
    for c in grp:
        log(f"  {c['smooth']:5.1f} (x{c['mult']:2d}): mean {c['mean']:.6f} ({c['mean_error']:+.6f}), spread {c['spread']:.2e}")
    json.dump(dict(mesh=name, mode=mode, solver=solver, info=info, flat=fl, groups=grp, gaps=gaps, next_after=nxt, eigenvalues=[float(x) for x in vals],
                   solve=sinfo, volume=O["volume"], seconds=time.time() - t0), open(out_path, "w"), indent=1)
