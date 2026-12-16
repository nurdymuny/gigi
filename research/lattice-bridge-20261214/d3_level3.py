"""D3 at level 3 (geometry only): does refining V2w keep the mesh well-centred? First the plain midpoint refinement of
V2w's links; the bad tetrahedra are then classified by the V2w link orbits of their split points.
Note: docs/research/lattice-D3-wellcentred-search-2026-12-15.md (the level-3 question it leaves open)."""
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
C1 = SB.Complex(1)
P2 = L2.split_points(C1.P, np.array(C1.edges), L2.ALPHA_V2W)
T2 = np.unique(np.sort(ConvexHull(P2).simplices, axis=1), axis=0)
E2 = np.unique(np.concatenate([T2[:, [i, j]] for i, j in itertools.combinations(range(4), 2)]), axis=0)
log(f"V2w: {len(P2)} points, {len(E2)} links, {len(T2)} tets")
mids = P2[E2[:, 0]] + P2[E2[:, 1]]
P3 = np.vstack([P2, mids / np.linalg.norm(mids, axis=1)[:, None]])
hull = ConvexHull(P3)
T3 = np.unique(np.sort(hull.simplices, axis=1), axis=0)
log(f"level 3 (midpoints of V2w): {len(P3)} points, {len(T3)} tets; every point a vertex: {len(np.unique(T3)) == len(P3)}")
Fm = np.concatenate([T3[:, list(c)] for c in itertools.combinations(range(4), 3)])
_, fc = np.unique(Fm, axis=0, return_counts=True)
E3 = np.unique(np.concatenate([T3[:, [i, j]] for i, j in itertools.combinations(range(4), 2)]), axis=0)
euler = len(P3) - len(E3) + len(fc) - len(T3)
p = P3[T3]; A = p[:, 1:] - p[:, :1]
G = np.einsum("tia,tja->tij", A, A)
vol = np.sqrt(np.clip(np.linalg.det(G), 0, None)) / 6
flat = vol < 1e-10
log(f"flat tetrahedra (cospherical point sets, volume < 1e-10): {int(flat.sum())} of {len(T3)}")
mn = np.full(len(T3), -np.inf)
lam = np.linalg.solve(G[~flat], 0.5 * np.einsum("tia,tia->ti", A[~flat], A[~flat])[..., None])[..., 0]
mn[~flat] = np.concatenate([1 - lam.sum(1, keepdims=True), lam], axis=1).min(1)
ch = np.linalg.norm(P3[E3[:, 1]] - P3[E3[:, 0]], axis=1)
log(f"level 3: manifold (every triangle in two tets) {bool(np.all(fc == 2))}, Euler {euler}, smallest tet volume {vol.min():.2e}; "
    f"smallest barycentric {mn.min():.4f}; outside {int((mn < 0).sum())}, below 1e-3 {int((mn < 1e-3).sum())} of {len(T3)}; "
    f"link ratio {ch.max() / ch.min():.3f}")
# which kinds of points the bad tets use: level-1 points (V/E/C), V2w split points (by endpoint types), level-3 split points
def kind(v):
    if v < 1440:
        return L2.ptype(v)
    if v < len(P2):
        i, j = C1.edges[v - 1440]
        return "s2:" + "".join(sorted(L2.ptype(i) + L2.ptype(j)))
    return "s3"
bad = T3[mn < 0]
kinds = {}
for t in bad[:200000]:
    k = tuple(sorted(kind(v) for v in t))
    kinds[k] = kinds.get(k, 0) + 1
log(f"bad tets by vertex kinds (first 12): {sorted(kinds.items(), key=lambda x: -x[1])[:12]}")
