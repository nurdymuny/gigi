"""Stage B, infrastructure only (no spectra): the first symmetric refinement of the 600-cell.

Points: the 120 vertices of the 600-cell (the group 2I), its 720 edge midpoints and its 600 cell centres, all pushed onto
the unit sphere S^3 in R^4. The complex is their convex hull in R^4, which is invariant under Gamma = 2I x 2I acting by
q -> a q b^-1, because left and right multiplication by unit quaternions are rotations of R^4.

Prints and saves: whether the hull's facets are simplices, whether Gamma maps the complex to itself, the counts of
vertices, links, triangles and tetrahedra and their Gamma-orbits, the circumcentric (DEC) weights |*t|/|t| of the
triangles with their range and sign, and the exact Gamma-content of link fields and gauge parameters (characters, as in
lattice_content.py), hence the slice copies of every content for the stage B registration.
usage: python research/lattice-bridge-20261214/stageB_complex.py OUT.json
"""
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smooth_round as SR   # noqa: E402

PHI = SR.PHI


def qmul(a, b):
    return np.array(SR.qmul(tuple(a), tuple(b)))


def qconj(a):
    return np.array([a[0], -a[1], -a[2], -a[3]])


def main(out):
    els = [np.array(q, float) for q in SR.binary_icosahedral()]
    V0 = np.array(els)
    # 600-cell edges: pairs at angle pi/5, i.e. dot product phi/2
    G0 = V0 @ V0.T
    E0 = [(i, j) for i in range(120) for j in range(i + 1, 120) if abs(G0[i, j] - PHI / 2) < 1e-9]
    assert len(E0) == 720
    adj = {i: set() for i in range(120)}
    for i, j in E0:
        adj[i].add(j); adj[j].add(i)
    T0 = set()
    for i, j in E0:
        common = adj[i] & adj[j]
        for k in common:
            for l in common:
                if k < l and l in adj[k]:
                    T0.add(tuple(sorted((i, j, k, l))))
    T0 = sorted(T0)
    assert len(T0) == 600, len(T0)
    mids = np.array([(V0[i] + V0[j]) / np.linalg.norm(V0[i] + V0[j]) for i, j in E0])
    cens = np.array([V0[list(t)].sum(0) / np.linalg.norm(V0[list(t)].sum(0)) for t in T0])
    P = np.vstack([V0, mids, cens])
    kind = np.array([0] * 120 + [1] * 720 + [2] * 600)
    n = len(P)
    hull = ConvexHull(P)
    tets = [tuple(sorted(s)) for s in hull.simplices]
    # simpliciality: each facet hyperplane must contain exactly its own four points
    eq = hull.equations
    on_plane = np.abs(P @ eq[:, :4].T + eq[:, 4]) < 1e-9
    degenerate = int((on_plane.sum(0) > 4).sum())
    tetset = set(tets)
    edges = sorted({tuple(sorted(p)) for t in tets for p in itertools.combinations(t, 2)})
    tris = sorted({tuple(sorted(p)) for t in tets for p in itertools.combinations(t, 3)})
    eid = {e: k for k, e in enumerate(edges)}
    # Gamma action on points, and invariance of the complex under generators
    keyd = {tuple(np.round(p, 9) + 0.0): i for i, p in enumerate(P)}

    def act(a, b):
        imgs = []
        bi = qconj(b)
        for p in P:
            q = qmul(qmul(a, p), bi)
            imgs.append(keyd.get(tuple(np.round(q, 9) + 0.0), -1))
        return np.array(imgs)
    rng = np.random.default_rng(1)
    inv_ok = True
    for _ in range(12):
        a, b = els[rng.integers(120)], els[rng.integers(120)]
        m = act(a, b)
        if (m < 0).any():
            inv_ok = False; break
        if any(tuple(sorted(m[list(t)])) not in tetset for t in tets):
            inv_ok = False; break
    # DEC weights from the flat tetrahedra of the hull: |*t| / |t|
    def circumcentre(pts):
        A = pts[1:] - pts[0]
        M = A @ A.T
        rhs = 0.5 * np.sum(A * A, axis=1)
        lam = np.linalg.solve(M, rhs)
        return pts[0] + lam @ A
    cc_tet = {t: circumcentre(P[list(t)]) for t in tets}
    tri_tets = {t: [] for t in tris}
    for t in tets:
        for f in itertools.combinations(t, 3):
            tri_tets[f].append(t)
    weights = []
    for f in tris:
        pts = P[list(f)]
        area = 0.5 * math.sqrt(max(0.0, np.linalg.det((pts[1:] - pts[0]) @ (pts[1:] - pts[0]).T)))
        cf = circumcentre(pts)
        dual = 0.0
        for t in tri_tets[f]:
            other = [v for v in t if v not in f][0]
            ct = cc_tet[t]
            nrm = P[other] - cf
            nrm -= sum(((nrm @ u) * u) for u in np.linalg.qr((pts[1:] - pts[0]).T)[0].T)   # component normal to the face plane
            nrm /= np.linalg.norm(nrm)
            dual += float((ct - cf) @ nrm)      # signed distance, positive towards the tet's own vertex
        weights.append(dual / area)
    weights = np.array(weights)
    # orbits under Gamma (sample generators suffice for orbit counting via union-find on all group elements)
    def orbits(items, mapper):
        idx = {it: k for k, it in enumerate(items)}
        parent = list(range(len(items)))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        for a in els[:120:7]:
            for b in els[:120:11]:
                m = act(a, b)
                for k, it in enumerate(items):
                    j = idx[tuple(sorted(m[list(it)]))] if len(it) > 1 else int(m[it[0]])
                    ra, rb = find(k), find(j)
                    if ra != rb:
                        parent[ra] = rb
        return len({find(k) for k in range(len(items))})
    n_orb = dict(vertices=orbits([(i,) for i in range(n)], None), links=orbits(edges, None), triangles=orbits(tris, None))
    w_by_orbit_spread = None
    # characters of Gamma on link fields and gauge parameters (s = 0 rule, as lattice_content.py)
    cls = [SR.class_of(tuple(q)) for q in els]
    tables = SR.two_i_tables([tuple(q) for q in els], 12)
    irr = {k: np.array(v) for k, v in tables["irreps"].items()}
    names = list(irr)
    chi3 = irr["3"]
    sizes = np.array(tables["sizes"])
    rep = {c: cls.index(c) for c in range(9)}
    chi_link = np.zeros((9, 9)); chi_gauge = np.zeros((9, 9))
    for ca in range(9):
        for cb in range(9):
            m = act(els[rep[ca]], els[rep[cb]])
            fixed_v = int((m == np.arange(n)).sum())
            tr = 0.0
            for (u, v) in edges:
                if m[u] == u and m[v] == v:
                    tr += chi3[cb]
                elif m[u] == v and m[v] == u:
                    tr -= chi3[cb]
            chi_link[ca, cb] = tr
            chi_gauge[ca, cb] = fixed_v * chi3[cb]
    weight = np.outer(sizes, sizes)
    def mults(chi):
        res = {}
        for p in names:
            for q in names:
                mm = float(np.sum(weight * chi * np.outer(irr[p], irr[q])) / 14400)
                assert abs(mm - round(mm)) < 1e-6, (p, q, mm)
                if round(mm):
                    res[f"{p}x{q}"] = int(round(mm))
        return res
    link, gauge = mults(chi_link), mults(chi_gauge)
    dim = lambda k: int(round(irr[k.split("x")[0]][0] * irr[k.split("x")[1]][0]))   # noqa: E731
    assert sum(m * dim(k) for k, m in link.items()) == 3 * len(edges)
    assert sum(m * dim(k) for k, m in gauge.items()) == 3 * n
    want = ["1x1", "2x2", "3x3", "1x5", "5x1", "2x4s", "4sx2", "4sx4s", "1x3"]
    slice_copies = {k: link.get(k, 0) - gauge.get(k, 0) for k in want}
    res = dict(points=dict(total=n, vertices_2I=120, edge_midpoints=720, cell_centres=600),
               hull=dict(facets=len(tets), degenerate_facets=degenerate, gamma_invariant=inv_ok),
               counts=dict(links=len(edges), triangles=len(tris), tetrahedra=len(tets),
                           hessian_dim=3 * len(edges), gauge_dim=3 * n),
               orbits=n_orb,
               dec_weights=dict(min=float(weights.min()), max=float(weights.max()), n_negative=int((weights <= 0).sum()),
                                distinct=sorted({round(float(w), 6) for w in weights})),
               link_lengths=sorted({round(float(math.acos(max(-1, min(1, P[u] @ P[v])))), 6) for u, v in edges}),
               content=dict(link=link, gauge=gauge, slice_copies_low=slice_copies))
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "content"}, indent=1))
    print("slice copies (link - gauge) of the low contents:", json.dumps(slice_copies))


if __name__ == "__main__":
    main(sys.argv[1])
