"""D3 at level 3 with added points (geometry only): Gamma-invariant constructions on V2w that add points at V2w's link
midpoints, face centres and/or tetrahedron centres (spherical circumcentres or normalised centroids). Every construction
is canonical, hence Gamma-invariant. Reported per construction: manifold, flat tetrahedra, smallest barycentric
coordinate, the count of tetrahedra with the circumcentre outside, the link ratio.
Note: docs/research/lattice-D3-wellcentred-search-2026-12-15.md.
"""
import itertools
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageB_measure as SB                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402

t0 = time.time()
log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)     # noqa: E731


def nrm(X):
    return X / np.linalg.norm(X, axis=1)[:, None]


def sph_circumcentre(P, S):
    """For simplices S (k points each on the unit 3-sphere), the spherical circumcentre: the point of S^3 equidistant from
    all k points within their span, i.e. the normalised circumcentre of the points in their affine hull."""
    p = P[S]; A = p[:, 1:] - p[:, :1]
    G = np.einsum("tia,tja->tij", A, A)
    lam = np.linalg.solve(G, 0.5 * np.einsum("tia,tia->ti", A, A)[..., None])[..., 0]
    c = p[:, 0] + np.einsum("ti,tia->ta", lam, A)
    return nrm(c)


def quality(P):
    T = np.unique(np.sort(ConvexHull(P).simplices, axis=1), axis=0)
    allv = len(np.unique(T)) == len(P)
    Fm = np.concatenate([T[:, list(c)] for c in itertools.combinations(range(4), 3)])
    _, fc = np.unique(Fm, axis=0, return_counts=True)
    E = np.unique(np.concatenate([T[:, [i, j]] for i, j in itertools.combinations(range(4), 2)]), axis=0)
    euler = len(P) - len(E) + len(fc) - len(T)
    p = P[T]; A = p[:, 1:] - p[:, :1]
    G = np.einsum("tia,tja->tij", A, A)
    vol = np.sqrt(np.clip(np.linalg.det(G), 0, None)) / 6
    flat = vol < 1e-10
    mn = np.full(len(T), -np.inf)
    lam = np.linalg.solve(G[~flat], 0.5 * np.einsum("tia,tia->ti", A[~flat], A[~flat])[..., None])[..., 0]
    mn[~flat] = np.concatenate([1 - lam.sum(1, keepdims=True), lam], axis=1).min(1)
    ch = np.linalg.norm(P[E[:, 1]] - P[E[:, 0]], axis=1)
    return dict(points=len(P), tets=len(T), every_point_a_vertex=allv, manifold=bool(np.all(fc == 2)), euler=int(euler),
                flat=int(flat.sum()), min_bary=float(mn[~flat].min()) if (~flat).any() else float("nan"),
                outside=int((mn[~flat] < 0).sum()), below=int((mn < 1e-3).sum()), link_ratio=float(ch.max() / ch.min()))


if __name__ == "__main__":
    C1 = SB.Complex(1)
    P2 = L2.split_points(C1.P, np.array(C1.edges), L2.ALPHA_V2W)
    T2 = np.unique(np.sort(ConvexHull(P2).simplices, axis=1), axis=0)
    E2 = np.unique(np.concatenate([T2[:, [i, j]] for i, j in itertools.combinations(range(4), 2)]), axis=0)
    F2 = np.unique(np.concatenate([T2[:, list(c)] for c in itertools.combinations(range(4), 3)]), axis=0)
    log(f"V2w: {len(P2)} points, {len(E2)} links, {len(F2)} triangles, {len(T2)} tets")
    mids = nrm(P2[E2[:, 0]] + P2[E2[:, 1]])
    fcc = sph_circumcentre(P2, F2)
    tcc = sph_circumcentre(P2, T2)
    tcen = nrm(P2[T2].sum(1))
    variants = {
        "A: midpoints + tet circumcentres": np.vstack([P2, mids, tcc]),
        "B: midpoints + tet centroids": np.vstack([P2, mids, tcen]),
        "C: midpoints + face circumcentres": np.vstack([P2, mids, fcc]),
        "D: tet circumcentres only": np.vstack([P2, tcc]),
        "E: tet centroids only": np.vstack([P2, tcen]),
        "F: midpoints + face and tet circumcentres": np.vstack([P2, mids, fcc, tcc]),
    }
    for name, P in variants.items():
        # coincident points (a face circumcentre can coincide with a midpoint) would break the hull: report and skip
        Pu, inv = np.unique(np.round(P, 12), axis=0, return_inverse=True)
        if len(Pu) < len(P):
            log(f"{name}: {len(P) - len(Pu)} coincident points removed")
            P = nrm(Pu)
        try:
            Q = quality(P)
        except Exception as e:
            log(f"{name}: failed: {type(e).__name__}: {e}")
            continue
        log(f"{name}: {Q['points']} points, {Q['tets']} tets; every point a vertex {Q['every_point_a_vertex']}; manifold "
            f"{Q['manifold']}, Euler {Q['euler']}; flat {Q['flat']}; smallest barycentric {Q['min_bary']:.4f}; outside "
            f"{Q['outside']}, below 1e-3 {Q['below']}; link ratio {Q['link_ratio']:.3f}")
