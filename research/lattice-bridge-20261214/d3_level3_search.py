"""D3 at level 3 (geometry only): slide the split points of V2w's non-reversible link orbits to find a well-centred level 3.
The plain midpoint refinement of V2w is degenerate (1,901 flat tetrahedra) and has 102,701 of 681,101 tetrahedra with
the circumcentre outside (d3_level3.log). Same family and objective as d3_wellcentred.py, one level up.
usage: python3.11 d3_level3_search.py MAXFEV
"""
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d3_wellcentred as W                  # noqa: E402
import level2_complex as LC                 # noqa: E402
import stageB_measure as SB                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402

t0 = time.time()
log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)     # noqa: E731


def oriented_orbits_fast(M):
    nE = M.nE
    r, c = [], []
    for side in ("L", "R"):
        for k in range(120):
            em, es = M.emap[side][k], M.esgn[side][k]
            e = np.arange(nE)
            pos = es > 0
            r += [2 * e[pos], 2 * e[pos] + 1, 2 * e[~pos], 2 * e[~pos] + 1]
            c += [2 * em[pos], 2 * em[pos] + 1, 2 * em[~pos] + 1, 2 * em[~pos]]
    r, c = np.concatenate(r), np.concatenate(c)
    g = coo_matrix((np.ones(len(r)), (r, c)), shape=(2 * nE, 2 * nE))
    _, lab2 = connected_components(g, directed=False)
    plus, minus = lab2[0::2], lab2[1::2]
    lab = np.minimum(plus, minus)
    reversible = {int(o): bool(np.any((plus == minus) & (lab == o))) for o in np.unique(lab)}
    orient = np.where(plus == lab, 1, -1)
    return lab, reversible, orient


if __name__ == "__main__":
    maxfev = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    C1 = SB.Complex(1)
    els = [tuple(q) for q in C1.P[:120]]
    P2 = L2.split_points(C1.P, np.array(C1.edges), L2.ALPHA_V2W)
    M2 = LC.Mesh(P2, els); M2.group_maps()
    lab, rev, orient = oriented_orbits_fast(M2)
    free = [o for o in sorted(rev) if not rev[o]]
    log(f"V2w: {M2.nE} links in {len(rev)} orbits; free split parameters: {len(free)} (reversible, fixed at 1/2: {len(rev) - len(free)})")
    best = [None, -np.inf]

    def f(x):
        al = {o: float(np.clip(v, 0.2, 0.8)) for o, v in zip(free, x)}
        Q = W.quality(W.refine(M2, lab, orient, al), els)
        if not Q.get("ok"):
            val = -1.0 if "flat" in Q.get("why", "") else -2.0
            log(f"  {np.round(x, 4).tolist()}: {Q.get('why', 'not a manifold')}")
        else:
            val = Q["min_bary"]
            log(f"  {np.round(x, 4).tolist()}: min barycentric {val:.4f}, outside {Q['outside']}, tets {Q['tets']}, link ratio {Q['link_ratio']:.3f}")
        if val > best[1]:
            best[:] = [list(map(float, x)), val]
        return -val

    x0 = np.full(len(free), 0.5) + 0.01 * np.sin(np.arange(len(free)) + 1.0)      # off the degenerate midpoint
    step = np.eye(len(free)) * 0.05
    minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=maxfev, initial_simplex=np.vstack([x0, x0 + step]),
                                                     xatol=1e-3, fatol=1e-5))
    log(f"best: smallest barycentric {best[1]:.4f} at {np.round(best[0], 4).tolist()} (orbits {free})")
