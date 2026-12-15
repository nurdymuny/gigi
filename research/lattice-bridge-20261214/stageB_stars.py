"""Stage B, infrastructure only (no spectra): the DEC Hodge stars of the polyhedral spheres.

For the convex hull in R^4 of a point set on S^3 (level 0: the 600-cell; level 1: stageB_complex.py's 1,440 points):
  *2 on triangles: |dual edge| / |triangle|, the dual edge running between the circumcentres of the two adjacent tetrahedra;
  *1 on links:     |dual face| / |link|, the dual face built, tetrahedron by tetrahedron, from the kites
                   (edge midpoint, face circumcentre, tet circumcentre, face circumcentre), with signs.
Prints their ranges and signs, and at level 0 the ratio 4 *2 / *1. That ratio is the absolute scale the geometric scheme
predicts for the uniform 600-cell action, to set beside gauntlet A's measured scale c = 30.31.
usage: python research/lattice-bridge-20261214/stageB_stars.py
"""
import itertools
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smooth_round as SR   # noqa: E402

PHI = SR.PHI


def circumcentre(pts):
    A = pts[1:] - pts[0]
    lam = np.linalg.solve(A @ A.T, 0.5 * np.sum(A * A, axis=1))
    return pts[0] + lam @ A


def tri_area(pts):
    A = pts[1:] - pts[0]
    return 0.5 * math.sqrt(max(0.0, np.linalg.det(A @ A.T)))


def stars(P):
    hull = ConvexHull(P)
    tets = [tuple(sorted(s)) for s in hull.simplices]
    edges = sorted({tuple(sorted(p)) for t in tets for p in itertools.combinations(t, 2)})
    tris = sorted({tuple(sorted(p)) for t in tets for p in itertools.combinations(t, 3)})
    cc_t = {t: circumcentre(P[list(t)]) for t in tets}
    cc_f = {f: circumcentre(P[list(f)]) for f in tris}
    s2 = {f: 0.0 for f in tris}
    s1 = {e: 0.0 for e in edges}
    for t in tets:
        ct = cc_t[t]
        for f in itertools.combinations(t, 3):
            other = [v for v in t if v not in f][0]
            cf = cc_f[f]
            nrm = P[other] - cf
            Q = np.linalg.qr((P[list(f)][1:] - P[list(f)][0]).T)[0]
            nrm = nrm - Q @ (Q.T @ nrm); nrm /= np.linalg.norm(nrm)
            s2[f] += float((ct - cf) @ nrm)
        for e in itertools.combinations(t, 2):
            me = 0.5 * (P[e[0]] + P[e[1]])
            for f in [f for f in itertools.combinations(t, 3) if e[0] in f and e[1] in f]:
                cf = cc_f[f]
                # signed area of the triangle (me, cf, ct): positive when cf lies towards the face's third vertex from the
                # edge and ct lies towards the tet's fourth vertex from the face (standard circumcentric signs)
                third = [v for v in f if v not in e][0]
                fourth = [v for v in t if v not in f][0]
                u = P[e[1]] - P[e[0]]; u /= np.linalg.norm(u)
                a_vec = cf - me
                in_face = P[third] - me; in_face = in_face - (in_face @ u) * u; in_face /= np.linalg.norm(in_face)
                sgn_a = 1.0 if a_vec @ in_face >= 0 else -1.0
                Q = np.linalg.qr((P[list(f)][1:] - P[list(f)][0]).T)[0]
                nrm = P[fourth] - cf; nrm = nrm - Q @ (Q.T @ nrm); nrm /= np.linalg.norm(nrm)
                h = float((ct - cf) @ nrm)
                s1[e] += sgn_a * 0.5 * np.linalg.norm(a_vec) * h
    star2 = np.array([s2[f] / tri_area(P[list(f)]) for f in tris])
    star1 = np.array([s1[e] / np.linalg.norm(P[e[0]] - P[e[1]]) for e in edges])
    return star1, star2


els = [np.array(q, float) for q in SR.binary_icosahedral()]
V0 = np.array(els)
s1, s2 = stars(V0)
print(f"level 0 (600-cell): *1 in [{s1.min():.6f}, {s1.max():.6f}], *2 in [{s2.min():.6f}, {s2.max():.6f}]; "
      f"4 *2 / *1 = {4 * s2.mean() / s1.mean():.4f} (gauntlet A's measured scale c = 30.3108)")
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
mids = [(V0[i] + V0[j]) / np.linalg.norm(V0[i] + V0[j]) for i, j in E0]
cens = [V0[list(t)].sum(0) / np.linalg.norm(V0[list(t)].sum(0)) for t in sorted(T0)]
P1 = np.vstack([V0, np.array(mids), np.array(cens)])
s1, s2 = stars(P1)
print(f"level 1 (1,440 points): *1 in [{s1.min():.6f}, {s1.max():.6f}], {int((s1 <= 0).sum())} non-positive of {len(s1)}; "
      f"*2 in [{s2.min():.6f}, {s2.max():.6f}], {int((s2 <= 0).sum())} non-positive of {len(s2)}")
print("level 1 distinct *1:", sorted({round(float(x), 6) for x in s1}))
