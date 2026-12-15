"""Level 2 mesh options: geometry only, no spectrum.

Stage B's rule applied to level 1 (its points, link midpoints and tetrahedron centroids, convex hull) is not simplicial
on level 2. 3,600 quadrilaterals have four cocircular corners, each the base of two square pyramids; qhull resolves
them with arbitrary splits and flat simplices. This script builds that mesh and a few symmetric variants, and reports
for each: whether the hull is simplicial (no two adjacent hull simplices on one hyperplane); counts; whether every
triangle lies in two tetrahedra; circumcentric star ranges; nonpositive stars; the M1 condition number; and link
lengths. Variants:
  V0  stage B's rule (centroids of level-1 tetrahedra)
  V1  centres = normalised circumcentres of level-1 tetrahedra
  V2  midpoints only
  V3  centroids only
  V4  V0 plus the normalised centres of the cocircular quadrilaterals
usage: python research/lattice-bridge-20261214/level2_mesh_options.py OUT.json
"""
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import level2_complex as L      # noqa: E402
import stageB_measure as SB     # noqa: E402


def hull_report(P):
    hull = ConvexHull(P)
    T = np.sort(hull.simplices, axis=1)
    nrm, off = hull.equations[:, :4], hull.equations[:, 4]
    F = np.concatenate([T[:, list(c)] for c in itertools.combinations(range(4), 3)])
    owner = np.tile(np.arange(len(T)), 4)
    order = np.lexsort(F.T[::-1]); Fs = F[order]; Os = owner[order]
    same = np.all(Fs[1:] == Fs[:-1], axis=1)
    a, b = Os[:-1][same], Os[1:][same]
    opp = np.array([list(set(T[j]) - set(T[i]))[0] for i, j in zip(a, b)])
    dist = np.abs(np.einsum("ka,ka->k", nrm[a], P[opp]) + off[a])
    p = P[T]; A = p[:, 1:] - p[:, :1]
    vol = np.sqrt(np.clip(np.linalg.det(np.einsum("tia,tja->tij", A, A)), 0, None)) / 6
    return T, int((dist < 1e-10).sum()), float(dist.min()), int((vol < 1e-12).sum())


def cocircular_quads(P, T):
    """The 4-point cocircular sets among the vertices of flat or cohyperplanar hull simplices."""
    p = P[T]; A = p[:, 1:] - p[:, :1]
    vol = np.sqrt(np.clip(np.linalg.det(np.einsum("tia,tja->tij", A, A)), 0, None)) / 6
    quads = {tuple(t) for t in T[vol < 1e-12]}
    return [list(q) for q in quads]


def v0_structure(P, n1, nm, log):
    """Facets of the hull with more than four vertices (adjacent hull simplices on one hyperplane, grouped), their point
    families, and the 4-point cocircular subsets (rank 2 after centring) among their vertices."""
    hull = ConvexHull(P)
    T = np.sort(hull.simplices, axis=1)
    nrm, off = hull.equations[:, :4], hull.equations[:, 4]
    F = np.concatenate([T[:, list(c)] for c in itertools.combinations(range(4), 3)])
    owner = np.tile(np.arange(len(T)), 4)
    order = np.lexsort(F.T[::-1]); Fs = F[order]; Os = owner[order]
    same = np.all(Fs[1:] == Fs[:-1], axis=1)
    a, b = Os[:-1][same], Os[1:][same]
    opp = np.array([list(set(T[j]) - set(T[i]))[0] for i, j in zip(a, b)])
    co = np.abs(np.einsum("ka,ka->k", nrm[a], P[opp]) + off[a]) < 1e-10
    parent = np.arange(len(T))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for i, j in zip(a[co], b[co]):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj
    groups = {}
    for i in range(len(T)):
        groups.setdefault(find(i), set()).update(T[i].tolist())
    fam = np.array(["L1"] * n1 + ["mid"] * nm + ["cen"] * (len(P) - n1 - nm))
    big = [sorted(g) for g in groups.values() if len(g) > 4]
    sizes = sorted({len(g) for g in big})
    pats = {}
    quads = set()
    for g in big:
        k = "+".join(sorted(fam[g].tolist())); pats[k] = pats.get(k, 0) + 1
        for q in itertools.combinations(g, 4):
            X = P[list(q)]; X = X - X.mean(0)
            if np.linalg.svd(X, compute_uv=False)[2] < 1e-10:
                quads.add(q)
    qpats = {}
    for q in quads:
        k = "+".join(sorted(fam[list(q)].tolist())); qpats[k] = qpats.get(k, 0) + 1
    out = dict(facets_with_more_than_4_vertices=len(big), facet_sizes=sizes, facet_families=pats,
               cocircular_quadrilaterals=len(quads), quadrilateral_families=qpats)
    log(f"V0 structure: {out}")
    return out


def evaluate(name, P, els, log):
    t0 = time.time()
    T, n_coplanar, dmin, n_flat = hull_report(P)
    out = dict(points=len(P), coplanar_adjacent_pairs=n_coplanar, min_off_hyperplane=dmin, flat_simplices=n_flat)
    if n_coplanar == 0 and n_flat == 0:
        M = L.Mesh(P, els, T)
        Fm = np.concatenate([M.tets[:, list(c)] for c in itertools.combinations(range(4), 3)])
        _, fc = np.unique(Fm, axis=0, return_counts=True)
        M.stars()
        ch = np.linalg.norm(P[M.edges[:, 1]] - P[M.edges[:, 0]], axis=1)
        out.update(simplicial=True, links=M.nE, triangles=M.nT, tets=len(M.tets), manifold=bool(np.all(fc == 2)),
                   euler=int(M.n - M.nE + M.nT - len(M.tets)),
                   star1=dict(min=float(M.star1.min()), max=float(M.star1.max()), nonpositive=int((M.star1 <= 0).sum())),
                   star2=dict(min=float(M.star2.min()), max=float(M.star2.max()), nonpositive=int((M.star2 <= 0).sum())),
                   M1_condition=float(M.star1.max() / M.star1.min()) if M.star1.min() > 0 else None,
                   chord=dict(min=float(ch.min()), max=float(ch.max()), mean=float(ch.mean())))
    else:
        out.update(simplicial=False)
    log(f"{name}: {json.dumps(out)} ({time.time() - t0:.0f}s)")
    return out, T


def main(out):
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)   # noqa: E731
    C1 = SB.Complex(1)
    P1 = C1.P
    els = [tuple(q) for q in P1[:120]]
    hull = ConvexHull(P1)
    tets1 = np.unique(np.sort(hull.simplices, axis=1), axis=0)
    edges1 = np.array(C1.edges)
    nrmz = lambda X: X / np.linalg.norm(X, axis=1)[:, None]               # noqa: E731
    mids = nrmz(P1[edges1[:, 0]] + P1[edges1[:, 1]])
    cents = nrmz(P1[tets1].sum(1))
    # circumcentres of level-1 tetrahedra (in their affine hulls), normalised to the sphere
    p0 = P1[tets1][:, 0]; A = P1[tets1][:, 1:] - p0[:, None]
    Mg = np.einsum("tia,tja->tij", A, A)
    lam = np.linalg.solve(Mg, 0.5 * np.einsum("tii->ti", Mg)[..., None])[..., 0]
    circs = nrmz(p0 + np.einsum("ti,tia->ta", lam, A))
    res = {}
    P0 = np.vstack([P1, mids, cents])
    res["V0_stage_B_rule"], T0 = evaluate("V0 stage B's rule", P0, els, log)
    quads = cocircular_quads(P0, T0)
    res["V0_stage_B_rule"]["cocircular_quadrilaterals_from_flat_simplices"] = len(quads)
    res["V0_stage_B_rule"]["structure"] = v0_structure(P0, len(P1), len(mids), log)
    res["V1_circumcentres"], _ = evaluate("V1 circumcentres", np.vstack([P1, mids, circs]), els, log)
    P2 = np.vstack([P1, mids])
    res["V2_midpoints_only"], T2 = evaluate("V2 midpoints only", P2, els, log)
    if res["V2_midpoints_only"].get("simplicial") and res["V2_midpoints_only"]["star1"]["nonpositive"] == 0:
        M2 = L.Mesh(P2, els, T2)
        f2 = L.facts(M2, "V2 midpoints only", log)                    # group maps, orbits, block contents
        ok = all(np.array_equal(np.unique(np.sort(M2.vmap[s][k][M2.tets], axis=1), axis=0), M2.tets)
                 for s in ("L", "R") for k in range(120))                 # each map carries the tet set onto itself
        res["V2_midpoints_only"].update(content_3x3=f2["content_3x3"], content_1x1=f2["content_1x1"],
                                        link_orbit_sizes=sorted(r["size"] for r in f2["link_orbit_table"]),
                                        gamma_invariant=bool(ok))
        log(f"V2: Gamma-invariant tet set {ok}")
    res["V3_centroids_only"], _ = evaluate("V3 centroids only", np.vstack([P1, cents]), els, log)
    if quads:
        qc = nrmz(P0[np.array(quads)].sum(1))
        res["V4_plus_quad_centres"], _ = evaluate(f"V4 V0 plus {len(quads)} quadrilateral centres (from qhull's flat simplices)",
                                                  np.vstack([P0, qc]), els, log)
    json.dump(res, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1])
