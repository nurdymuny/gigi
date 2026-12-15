"""Numbers for stage B Amendment 1, from geometry and from level-0 data already published (no level-1 spectrum).

Prints: the mean and maximum link arc length on both levels and their ratios; the full-precision weight ratio 4*2/*1 of
the 600-cell; the 23 B2 comparisons (s = 0.2, 0.35, 0.5; the (2,1) doublet at s = 1/2 as one group) with their level-0
values in the geometric scheme (gauntlet A's raw eigenvalues times the full-precision ratio) and their level-0 errors;
and the level-0 split of the doublet.
usage: python research/lattice-bridge-20261214/stageB_amend_numbers.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
src = open(HERE / "stageB_stars.py").read()
ns = {"__file__": str(HERE / "stageB_stars.py")}
exec(src[:src.index("els = [np.array")], ns)            # circumcentre, tri_area, stars, imports
np_, SR, PHI, stars = ns["np"], ns["SR"], ns["PHI"], ns["stars"]
from scipy.spatial import ConvexHull                      # noqa: E402
import itertools                                          # noqa: E402

els = [np_.array(q, float) for q in SR.binary_icosahedral()]
V0 = np_.array(els)
G0 = V0 @ V0.T
E0 = [(i, j) for i in range(120) for j in range(i + 1, 120) if abs(G0[i, j] - PHI / 2) < 1e-9]
adj = {i: set() for i in range(120)}
for i, j in E0:
    adj[i].add(j); adj[j].add(i)
T0 = set()
for i, j in E0:
    for k in adj[i] & adj[j]:
        for l in adj[i] & adj[j]:
            if k < l and l in adj[k]:
                T0.add(tuple(sorted((i, j, k, l))))
P1 = np_.vstack([V0, np_.array([(V0[i] + V0[j]) / np_.linalg.norm(V0[i] + V0[j]) for i, j in E0]),
                 np_.array([V0[list(t)].sum(0) / np_.linalg.norm(V0[list(t)].sum(0)) for t in sorted(T0)])])


def arcs(P):
    hull = ConvexHull(P)
    edges = sorted({tuple(sorted(p)) for s in hull.simplices for p in itertools.combinations(s, 2)})
    return np_.array([math.acos(max(-1.0, min(1.0, float(P[u] @ P[v])))) for u, v in edges])


a0, a1 = arcs(V0), arcs(P1)
print(f"link arc length: level 0 mean {a0.mean():.6f} max {a0.max():.6f}; level 1 mean {a1.mean():.6f} max {a1.max():.6f}")
print(f"ratios: mean {a0.mean() / a1.mean():.4f}, max {a0.max() / a1.max():.4f}; "
      f"target factor for observed order 1.5 by the max: {(a0.max() / a1.max()) ** 1.5:.4f}")
s1, s2 = stars(V0)
r_full = 4 * float(s2.mean()) / float(s1.mean())
print(f"full-precision 600-cell weight ratio 4*2/*1 = {r_full!r}")
gA = json.load(open(HERE / "lattice_measure.json"))
c = gA["scale_c"]
ident = json.load(open(HERE / "identify.json"))
rows = []
for s in ("0.20", "0.35", "0.50"):
    for r in ident["per_s"][s]:
        if not r["in_eight"]:
            continue
        raw = [v / c for v in r["lattice_scaled"]]
        geo = [x * r_full for x in raw]
        err = max(abs(g - r["smooth"]) for g in geo)
        rows.append((s, r["j"], r["r"], r["m"], r["content"], r["smooth"], geo, err))
print(f"\n{len(rows)} B2 comparisons (level 0, geometric scheme):")
for s, j, rr, m, cont, sm, geo, err in rows:
    print(f"   s={s} ({j},{rr:g}){' x2' if m == 2 else ''} {cont:6s} smooth {sm:9.5f}  level0 {', '.join(f'{g:.5f}' for g in geo):20s} error {err:.5f}")
print(f"smallest level-0 error: {min(r[-1] for r in rows):.5f}")
pair = [r for r in rows if r[0] == "0.50" and r[3] == 2][0]
print(f"level-0 doublet split at s = 1/2 (geometric): {abs(pair[6][1] - pair[6][0]):.6f}")
