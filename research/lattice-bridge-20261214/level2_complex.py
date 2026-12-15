"""Level 2 of the ladder (proposed): the midpoint refinement of level 1. Geometry only; no spectrum is computed.

Level 1 (stage B) is the convex hull of 2I, its 720 edge midpoints and its 600 cell centres. Applying that rule again is
degenerate: the level-2 hull has 3,600 quadrilaterals with four cocircular corners, so it is not simplicial, and no
symmetric split gives usable circumcentric duals (level2_mesh_options.py). The proposed level 2 is the convex hull of
level 1's 1,440 points and the normalised midpoints of its 12,240 links. This script builds it and reports: counts; the
closed-manifold and Euler checks; Gamma-invariance of the tetrahedra; the circumcentric stars (positivity, range, the
condition number of M1); link lengths against level 1; Gamma-orbits; and the content of the 3x3 and 1x1 blocks, for
links and for gauge (site) fields, by orbit and stabilizer. The stars are computed vectorised and checked against stage
B's construction on level 1, and the contents are checked against stage B's level-1 table.
usage: python research/lattice-bridge-20261214/level2_complex.py OUT.json
"""
import itertools
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageB_measure as SB                 # noqa: E402
import lattice as SQ3                       # noqa: E402

I2 = np.eye(2, dtype=complex)


def refine(P):
    hull = ConvexHull(P)
    tets = np.unique(np.sort(hull.simplices, axis=1), axis=0)
    edges = np.unique(np.concatenate([tets[:, [i, j]] for i, j in itertools.combinations(range(4), 2)]), axis=0)
    mids = P[edges[:, 0]] + P[edges[:, 1]]
    cens = P[tets].sum(1)
    mids /= np.linalg.norm(mids, axis=1)[:, None]; cens /= np.linalg.norm(cens, axis=1)[:, None]
    return np.vstack([P, mids, cens])


def midpoint_refine(P, edges):
    mids = P[edges[:, 0]] + P[edges[:, 1]]
    return np.vstack([P, mids / np.linalg.norm(mids, axis=1)[:, None]])


class Mesh:
    def __init__(self, P, els, tets=None):
        self.P, self.n = P, len(P)
        if tets is None:
            hull = ConvexHull(P)
            tets = np.sort(hull.simplices, axis=1)
        self.tets = np.unique(np.sort(tets, axis=1), axis=0)
        assert len(np.unique(self.tets.ravel())) == self.n               # every point is a vertex of the hull
        self.edges = np.unique(np.concatenate([self.tets[:, [i, j]] for i, j in itertools.combinations(range(4), 2)]), axis=0)
        self.tris = np.unique(np.concatenate([self.tets[:, list(c)] for c in itertools.combinations(range(4), 3)]), axis=0)
        self.nE, self.nT = len(self.edges), len(self.tris)
        n = np.int64(self.n)
        self.ecode = self.edges[:, 0].astype(np.int64) * n + self.edges[:, 1]
        self.fcode = (self.tris[:, 0].astype(np.int64) * n + self.tris[:, 1]) * n + self.tris[:, 2]
        self.Vm = np.array([SQ3.q2m(p) for p in P])
        self.els = els
        self.A = np.array([SQ3.q2m(q) for q in els])

    def eidx(self, a, b):
        lo, hi = np.minimum(a, b).astype(np.int64), np.maximum(a, b).astype(np.int64)
        c = lo * self.n + hi
        i = np.searchsorted(self.ecode, c)
        assert np.all(self.ecode[np.minimum(i, self.nE - 1)] == c)
        return i

    def fidx(self, a, b, c):
        s = np.sort(np.stack([a, b, c], 1), axis=1).astype(np.int64)
        code = (s[:, 0] * self.n + s[:, 1]) * self.n + s[:, 2]
        i = np.searchsorted(self.fcode, code)
        assert np.all(self.fcode[np.minimum(i, self.nT - 1)] == code)
        return i

    def stars(self):
        """Circumcentric stars, vectorised; the same construction as stageB_measure.Complex."""
        P, T = self.P, self.tets

        def cc(pts):                                                    # circumcentres within affine hulls
            p0 = pts[:, 0]; A = pts[:, 1:] - p0[:, None]
            M = np.einsum("tia,tja->tij", A, A)
            lam = np.linalg.solve(M, 0.5 * np.einsum("tii->ti", M)[..., None])[..., 0]
            return p0 + np.einsum("ti,tia->ta", lam, A)
        ct = cc(P[T])
        cf_all = cc(P[self.tris])
        s2 = np.zeros(self.nT); s1 = np.zeros(self.nE)
        for opp in range(4):
            fv = [i for i in range(4) if i != opp]
            f = T[:, fv]; o = T[:, opp]
            fi = self.fidx(f[:, 0], f[:, 1], f[:, 2])
            cf = cf_all[fi]
            a = P[f[:, 1]] - P[f[:, 0]]; b = P[f[:, 2]] - P[f[:, 0]]
            q1 = a / np.linalg.norm(a, axis=1)[:, None]
            b2 = b - np.einsum("ta,ta->t", b, q1)[:, None] * q1
            q2 = b2 / np.linalg.norm(b2, axis=1)[:, None]
            v = P[o] - cf
            v = v - np.einsum("ta,ta->t", v, q1)[:, None] * q1 - np.einsum("ta,ta->t", v, q2)[:, None] * q2
            nrm = v / np.linalg.norm(v, axis=1)[:, None]
            h = np.einsum("ta,ta->t", ct - cf, nrm)
            np.add.at(s2, fi, h)
            for (i, j) in itertools.combinations(range(3), 2):
                k = 3 - i - j
                e0, e1, third = f[:, i], f[:, j], f[:, k]
                me = 0.5 * (P[e0] + P[e1])
                uu = P[e1] - P[e0]; uu /= np.linalg.norm(uu, axis=1)[:, None]
                avec = cf - me
                inf_ = P[third] - me; inf_ = inf_ - np.einsum("ta,ta->t", inf_, uu)[:, None] * uu
                sgn = np.where(np.einsum("ta,ta->t", avec, inf_) >= 0, 1.0, -1.0)
                ei = self.eidx(e0, e1)
                np.add.at(s1, ei, sgn * 0.5 * np.linalg.norm(avec, axis=1) * h)
        a = P[self.tris[:, 1]] - P[self.tris[:, 0]]; b = P[self.tris[:, 2]] - P[self.tris[:, 0]]
        area = 0.5 * np.sqrt(np.einsum("ta,ta->t", a, a) * np.einsum("ta,ta->t", b, b) - np.einsum("ta,ta->t", a, b) ** 2)
        self.star2 = s2 / area
        self.star1 = s1 / np.linalg.norm(P[self.edges[:, 1]] - P[self.edges[:, 0]], axis=1)

    def group_maps(self):
        idx = {SB.key(M): i for i, M in enumerate(self.Vm)}
        assert len(idx) == self.n
        vm = {}
        for side in ("L", "R"):
            out = np.empty((120, self.n), int)
            for k, A in enumerate(self.A):
                X = np.einsum("ab,ibc->iac", A, self.Vm) if side == "L" else np.einsum("iab,cb->iac", self.Vm, A.conj())
                r = np.round(np.stack([X[:, 0, 0].real, X[:, 0, 0].imag, X[:, 0, 1].real, X[:, 0, 1].imag], 1), 8) + 0.0
                out[k] = [idx[tuple(row)] for row in r]
            vm[side] = out
        self.vmap = vm
        self.emap, self.esgn = {}, {}
        for side in ("L", "R"):
            f = np.empty((120, self.nE), int); sg = np.empty((120, self.nE), int)
            for k in range(120):
                x, y = vm[side][k][self.edges[:, 0]], vm[side][k][self.edges[:, 1]]
                f[k] = self.eidx(x, y); sg[k] = np.where(x < y, 1, -1)
            self.emap[side], self.esgn[side] = f, sg

    def background_adU(self, s=0.5):
        x = self.Vm[self.edges[:, 0]]; y = self.Vm[self.edges[:, 1]]
        h = np.einsum("eba,ebc->eac", x.conj(), y)
        c = np.clip(np.einsum("eaa->e", h).real / 2, -1.0, 1.0)
        th = np.arccos(c)
        u = (h - c[:, None, None] * I2) / np.sin(th)[:, None, None]
        U = np.cos(s * th)[:, None, None] * I2 + np.sin(s * th)[:, None, None] * u
        return SB.ad_batch(U)


def orbits(maps_list, N):
    rows = np.concatenate([np.arange(N)] * len(maps_list)); cols = np.concatenate(maps_list)
    g = coo_matrix((np.ones(rows.size), (rows, cols)), shape=(N, N))
    return connected_components(g, directed=False)[1]


def content(M, adU, adA, chiL, chiR, cls):
    """Multiplicities of chiL x chiR in link fields and in site fields, by orbit and stabilizer."""
    I3 = np.eye(3)
    lab = orbits([M.emap["L"][k] for k in range(120)] + [M.emap["R"][k] for k in range(120)], M.nE)
    eL, sL, eR, sR = M.emap["L"], M.esgn["L"], M.emap["R"], M.esgn["R"]
    m_link, rows = 0.0, []
    for o in np.unique(lab):
        e = int(np.where(lab == o)[0][0])
        tot, ns = 0.0, 0
        e1 = eR[:, e]
        for b in range(120):
            BR = ((-adU[e1[b]]) if sR[b, e] < 0 else I3) @ adA[b]
            for a in np.where(eL[:, e1[b]] == e)[0]:
                BL = (-adU[e]) if sL[a, e1[b]] < 0 else I3
                tot += chiL[cls[a]] * chiR[cls[b]] * float(np.trace(BL @ BR)); ns += 1
        rows.append(dict(size=int((lab == o).sum()), stabilizer=ns, mult=tot / ns))
        m_link += tot / ns
    slab = orbits([M.vmap["L"][k] for k in range(120)] + [M.vmap["R"][k] for k in range(120)], M.n)
    m_site = 0.0
    for o in np.unique(slab):
        x = int(np.where(slab == o)[0][0])
        tot, ns = 0.0, 0
        x1 = M.vmap["R"][:, x]
        for b in range(120):
            for a in np.where(M.vmap["L"][:, x1[b]] == x)[0]:
                tot += chiL[cls[a]] * chiR[cls[b]] * float(np.trace(adA[b])); ns += 1
        m_site += tot / ns
    return m_link, m_site, rows, int(len(np.unique(lab))), int(len(np.unique(slab)))


def facts(M, label, log):
    t0 = time.time()
    M.stars(); log(f"[{label}] stars in {time.time() - t0:.1f}s")
    M.group_maps(); log(f"[{label}] group maps in {time.time() - t0:.1f}s")
    adU = M.background_adU(0.5)
    C1 = SB.Complex(0)                                                  # only for the class table and characters of 2I
    adA = SB.ad_batch(M.A)
    chi3, chi1, cls = C1.irr["3"], C1.irr["1"], C1.cls
    out = dict(points=M.n, links=M.nE, triangles=M.nT, tets=len(M.tets))
    ch = np.linalg.norm(M.P[M.edges[:, 1]] - M.P[M.edges[:, 0]], axis=1)
    out.update(link_chord=dict(min=float(ch.min()), max=float(ch.max()), mean=float(ch.mean())),
               star1=dict(min=float(M.star1.min()), max=float(M.star1.max()), nonpositive=int((M.star1 <= 0).sum())),
               star2=dict(min=float(M.star2.min()), max=float(M.star2.max()), nonpositive=int((M.star2 <= 0).sum())),
               M1_condition=float(M.star1.max() / M.star1.min()))
    for name, (cl, cr) in (("3x3", (chi3, chi3)), ("1x1", (chi1, chi1))):
        ml, ms, rows, nlo, nso = content(M, adU, adA, cl, cr, cls)
        out[f"content_{name}"] = dict(link=ml, gauge=ms, link_orbits=nlo, site_orbits=nso)
        if name == "3x3":
            out["link_orbit_table"] = rows
    log(f"[{label}] {json.dumps({k: v for k, v in out.items() if k != 'link_orbit_table'})}")
    return out


def main(out):
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)   # noqa: E731
    C1 = SB.Complex(1)
    els = [tuple(q) for q in C1.P[:120]]
    assert np.allclose(np.array([SQ3.q2m(q) for q in els]), C1.A)
    # level 1 again, through this code: stars and contents must match stage B
    M1 = Mesh(C1.P, els)
    assert M1.nE == C1.nE and np.array_equal(M1.edges, np.array(C1.edges))
    f1 = facts(M1, "level 1", log)
    d1 = float(np.abs(M1.star1 - C1.star1).max()); d2 = float(np.abs(M1.star2 - C1.star2).max())
    log(f"[level 1] vectorised stars vs stage B: |d star1| {d1:.1e}, |d star2| {d2:.1e}")
    assert d1 < 1e-12 and d2 < 1e-12
    assert round(f1["content_3x3"]["link"]) == 48 and round(f1["content_3x3"]["gauge"]) == 6 and round(f1["content_1x1"]["link"]) == 6
    # level 2: the midpoint refinement of level 1
    P2 = midpoint_refine(C1.P, np.array(C1.edges))
    M2 = Mesh(P2, els)
    p = P2[M2.tets]; A = p[:, 1:] - p[:, :1]
    vol = np.sqrt(np.clip(np.linalg.det(np.einsum("tia,tja->tij", A, A)), 0, None)) / 6
    Fm = np.concatenate([M2.tets[:, list(c)] for c in itertools.combinations(range(4), 3)])
    _, fc = np.unique(Fm, axis=0, return_counts=True)
    euler = M2.n - M2.nE + M2.nT - len(M2.tets)
    log(f"[level 2] {M2.n} points, {M2.nE} links, {M2.nT} triangles, {len(M2.tets)} tets; smallest tet volume {vol.min():.3e}; "
        f"every triangle in two tets: {bool(np.all(fc == 2))}; Euler characteristic {euler}")
    assert np.all(fc == 2) and euler == 0 and vol.min() > 1e-9
    f2 = facts(M2, "level 2", log)
    inv = all(np.array_equal(np.unique(np.sort(M2.vmap[s][k][M2.tets], axis=1), axis=0), M2.tets)
              for s in ("L", "R") for k in range(120))
    log(f"[level 2] Gamma-invariance of the tet set: {inv}")
    assert inv
    f2.update(gamma_invariant=True, min_tet_volume=float(vol.min()), euler=int(euler),
              link_orbit_sizes=sorted(r["size"] for r in f2["link_orbit_table"]))
    r = dict(level1=f1, level2=f2, check_level1=dict(star1=d1, star2=d2),
             chord_ratio=dict(max=f1["link_chord"]["max"] / f2["link_chord"]["max"], mean=f1["link_chord"]["mean"] / f2["link_chord"]["mean"]),
             seconds=time.time() - t0)
    log(f"chord ratios level 1 / level 2: max {r['chord_ratio']['max']:.4f}, mean {r['chord_ratio']['mean']:.4f}")
    json.dump(r, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1])
