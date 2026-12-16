"""D3 (geometry only): a Gamma-invariant level-2 refinement of level 1 that stays well-centred?
Note: docs/research/lattice-D3-wellcentred-search-2026-12-15.md (written before the search).
The family: each level-1 link (p, q) gets the point normalize((1 - a) p + a q), with a = a_o constant on its link orbit;
a_o = 1/2 is forced on orbits containing a reversed link. V2 is a_o = 1/2 for every orbit.
usage: python3.11 research/lattice-bridge-20261214/d3_wellcentred.py {diagnose|scan|opt}
"""
import itertools
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import level2_complex as LC                 # noqa: E402
import stageB_measure as SB                 # noqa: E402

log = lambda s: print(s, flush=True)        # noqa: E731


class UF:
    def __init__(self, n):
        self.p = np.arange(n)

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)


def level1():
    C1 = SB.Complex(1)
    els = [tuple(q) for q in C1.P[:120]]
    M1 = LC.Mesh(C1.P, els)
    M1.group_maps()
    return C1, M1, els


def oriented_link_orbits(M):
    """Union-find over oriented links (e, +-1) under the left and right generators. Returns, per link, its orbit label,
    whether the orbit contains a reversal, and the link's orientation relative to the orbit representative (+1/-1)."""
    nE = M.nE
    uf = UF(2 * nE)
    for side in ("L", "R"):
        for k in range(120):
            em, es = M.emap[side][k], M.esgn[side][k]
            for e in range(nE):
                t = em[e]
                if es[e] > 0:
                    uf.union(2 * e, 2 * t); uf.union(2 * e + 1, 2 * t + 1)
                else:
                    uf.union(2 * e, 2 * t + 1); uf.union(2 * e + 1, 2 * t)
    root = np.array([uf.find(x) for x in range(2 * nE)])
    plus, minus = root[0::2], root[1::2]
    # unoriented orbit label: the smaller of the two roots
    lab = np.minimum(plus, minus)
    reversible = {int(o): bool(np.any((plus == minus) & (lab == o))) for o in np.unique(lab)}
    orient = np.where(plus == lab, 1, -1)                       # +1: the stored orientation is the orbit's canonical one
    return lab, reversible, orient


def refine(M1, lab, orient, alpha):
    E = M1.edges
    a = np.array([alpha.get(int(o), 0.5) for o in lab])
    p, q = M1.P[E[:, 0]], M1.P[E[:, 1]]
    # canonical direction: from p to q if orient = +1, else from q to p
    w = np.where(orient[:, None] > 0, (1 - a)[:, None] * p + a[:, None] * q, a[:, None] * p + (1 - a)[:, None] * q)
    new = w / np.linalg.norm(w, axis=1)[:, None]
    return np.vstack([M1.P, new])


def quality(P, els):
    t0 = time.time()
    try:
        M = LC.Mesh(P, els)
    except AssertionError:
        return dict(ok=False, why="not every point is a hull vertex")
    tets = M.tets
    Fm = np.concatenate([tets[:, list(c)] for c in itertools.combinations(range(4), 3)])
    _, fc = np.unique(Fm, axis=0, return_counts=True)
    euler = M.n - M.nE + M.nT - len(tets)
    p = P[tets]; A = p[:, 1:] - p[:, :1]
    G = np.einsum("tia,tja->tij", A, A)
    vol = np.sqrt(np.clip(np.linalg.det(G), 0, None)) / 6
    if vol.min() < 1e-10:
        return dict(ok=False, why=f"{int((vol < 1e-10).sum())} flat tets (cospherical points)", tets=len(tets))
    lam = np.linalg.solve(G, 0.5 * np.einsum("tia,tia->ti", A, A)[..., None])[..., 0]
    bary = np.concatenate([1 - lam.sum(1, keepdims=True), lam], axis=1)
    mn = bary.min(1)
    ch = np.linalg.norm(P[M.edges[:, 1]] - P[M.edges[:, 0]], axis=1)
    return dict(ok=bool(np.all(fc == 2) and euler == 0), tets=len(tets), links=M.nE, min_bary=float(mn.min()),
                bad=int((mn < 1e-3).sum()), outside=int((mn < 0).sum()), link_ratio=float(ch.max() / ch.min()),
                seconds=time.time() - t0, M=M, mn=mn)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "diagnose"
    C1, M1, els = level1()
    lab1, rev, orient = oriented_link_orbits(M1)
    orbs = sorted(rev)
    # point orbits of level 1, for naming
    plab = LC.orbits([M1.vmap[s][k] for s in ("L", "R") for k in range(120)], M1.n)
    ptype = {int(o): name for o, name in zip(sorted(np.unique(plab), key=lambda o: (plab == o).sum()), ["V", "C", "E"])}
    log(f"level 1: {M1.n} points ({', '.join(f'{ptype[int(o)]}:{int((plab == o).sum())}' for o in np.unique(plab))}), "
        f"{M1.nE} links in {len(orbs)} orbits")
    for o in orbs:
        e = int(np.where(lab1 == o)[0][0]); a, b = M1.edges[e]
        log(f"  link orbit {o}: size {int((lab1 == o).sum())}, endpoints {ptype[int(plab[a])]}-{ptype[int(plab[b])]}, "
            f"reversible: {rev[o]} ({'alpha fixed at 1/2' if rev[o] else 'alpha free'})")
    free = [o for o in orbs if not rev[o]]
    if mode == "diagnose":
        Q = quality(refine(M1, lab1, orient, {}), els)
        log(f"V2 (all alpha = 1/2): {Q['tets']} tets, manifold {Q['ok']}, min barycentric {Q['min_bary']:.4f}, "
            f"outside {Q['outside']}, below 1e-3 {Q['bad']}, link ratio {Q['link_ratio']:.3f}, {Q['seconds']:.0f} s")
        # which new points (by parent link orbit) the bad tets use
        M = Q["M"]; badt = M.tets[Q["mn"] < 0]
        parent = np.full(M.n, -1); parent[M1.n:] = lab1
        kinds = {}
        for t in badt:
            key = tuple(sorted(("new:" + str(parent[v])) if v >= M1.n else ptype[int(plab[v])] for v in t))
            kinds[key] = kinds.get(key, 0) + 1
        log(f"  bad tets by vertex kinds: {kinds}")
    elif mode == "scan":
        for o in free:
            for a in (0.3, 0.35, 0.4, 0.45, 0.55, 0.6, 0.65, 0.7):
                Q = quality(refine(M1, lab1, orient, {o: a}), els)
                log(f"  orbit {o} alpha {a}: manifold {Q.get('ok')}, min barycentric {Q.get('min_bary', float('nan')):.4f}, "
                    f"outside {Q.get('outside')}, tets {Q.get('tets')}, link ratio {Q.get('link_ratio', float('nan')):.3f}"
                    + (f" ({Q['why']})" if 'why' in Q else ""))
    elif mode == "opt":
        from scipy.optimize import minimize
        def f(x):
            al = {o: float(np.clip(v, 0.15, 0.85)) for o, v in zip(free, x)}
            Q = quality(refine(M1, lab1, orient, al), els)
            val = -Q["min_bary"] if Q.get("ok") else 1.0
            log(f"    alpha {[round(v, 4) for v in x]}: manifold {Q.get('ok')}, min barycentric {Q.get('min_bary', float('nan')):.4f}, outside {Q.get('outside')}")
            return val
        x0 = np.full(len(free), 0.5)
        r = minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=120, xatol=1e-3, fatol=1e-5, initial_simplex=None))
        log(f"best: alpha {dict(zip(free, np.round(r.x, 4)))}, min barycentric {-r.fun:.4f}")
