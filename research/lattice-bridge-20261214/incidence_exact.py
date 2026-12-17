"""The exact group action on the mesh incidence.
Registration: docs/research/lattice-incidence-exact-registration-2026-12-17.md (f1465adb).

Every vertex gets an exact recipe from the pinned construction:
- V: an element of 2I, in Q(sqrt5);
- E: a 600-cell edge;
- C: a 600-cell cell;
- V2w: a level-1 link with its endpoint types.

For each of the 120 elements, on each side (x -> g x, x -> x conj(g)), the image of every recipe is computed exactly:
- for V, by quaternion multiplication in Q(sqrt5) and an exact table lookup;
- for E, C and V2w, by mapping the constituents and looking the result up in the construction's own tables.

The resulting permutation is compared entry by entry with the vmap/emap/esgn that the count receipts used (meshes from
stageD_level2.build, tetrahedra from routeB_m2.tets_of). Then come the signed maps on edges, faces and tetrahedra
against the boundary maps, and the group laws. No tolerance enters any check, except the labelled float sanity checks.
usage: python3.11 incidence_exact.py OUT.json
"""
import itertools
import json
import math
import sys
import time
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_m2 as M2                      # noqa: E402
import smooth_round as SR                   # noqa: E402
import stageB_measure as SB                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402


class Q5:
    """a + b sqrt(5) with rational a, b."""
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = Fr(a), Fr(b)

    def __add__(s, o): return Q5(s.a + o.a, s.b + o.b)
    def __sub__(s, o): return Q5(s.a - o.a, s.b - o.b)
    def __neg__(s): return Q5(-s.a, -s.b)
    def __mul__(s, o): return Q5(s.a * o.a + 5 * s.b * o.b, s.a * o.b + s.b * o.a)
    def __eq__(s, o): return s.a == o.a and s.b == o.b
    def __hash__(s): return hash((s.a, s.b))
    def key(s): return (s.a, s.b)
    def __float__(s): return float(s.a) + float(s.b) * math.sqrt(5)


ZERO, HALF, ONE = Q5(0), Q5(Fr(1, 2)), Q5(1)
EXACT = [ZERO, HALF, ONE, Q5(Fr(1, 4), Fr(1, 4)), Q5(Fr(-1, 4), Fr(1, 4))]     # 0, 1/2, 1, phi/2, 1/(2 phi)
PHI_HALF = EXACT[3]


def qmul(p, q):
    a0, a1, a2, a3 = p; b0, b1, b2, b3 = q
    return (a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3, a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
            a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1, a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0)


def qconj(p):
    return (p[0], -p[1], -p[2], -p[3])


def qkey(p):
    return tuple(c.key() for c in p)


def exact_elements():
    """The 120 elements of 2I exactly, by the same snapping SB.Complex applies, plus the code's snapped floats."""
    raw = np.array(SR.binary_icosahedral(), float)
    exf = np.array([0.0, 0.5, 1.0, SR.PHI / 2, 1 / (2 * SR.PHI)])
    idx = np.argmin(np.abs(np.abs(raw)[..., None] - exf), axis=-1)
    V0f = np.sign(raw) * exf[idx]
    ex = []
    for i in range(120):
        q = []
        for k in range(4):
            v = EXACT[idx[i, k]]
            q.append(v if raw[i, k] > 0 else (-v if raw[i, k] < 0 else ZERO))
        ex.append(tuple(q))
    return ex, V0f


def construction(ex):
    """Exact 600-cell edges (inner product exactly phi/2, in the code's loop order) and cells (sorted 4-cliques)."""
    def dot(p, q): return p[0] * q[0] + p[1] * q[1] + p[2] * q[2] + p[3] * q[3]
    E0 = [(i, j) for i in range(120) for j in range(i + 1, 120) if dot(ex[i], ex[j]) == PHI_HALF]
    adj = {i: set() for i in range(120)}
    for i, j in E0:
        adj[i].add(j); adj[j].add(i)
    T0 = set()
    for i, j in E0:
        for k in adj[i] & adj[j]:
            for l in adj[i] & adj[j]:
                if k < l and l in adj[k]:
                    T0.add(tuple(sorted((i, j, k, l))))
    return E0, sorted(T0)


def exact_perm(g_idx, side, ex, table, E0i, T0i, E0, T0, C1edges, C1i, n):
    g = ex[g_idx]
    pi = np.full(n, -1, int)
    for i in range(120):
        img = qmul(g, ex[i]) if side == "L" else qmul(ex[i], qconj(g))
        pi[i] = table[qkey(img)]
    if n > 120:
        for k, (i, j) in enumerate(E0):
            pi[120 + k] = 120 + E0i[tuple(sorted((pi[i], pi[j])))]
        for k, t in enumerate(T0):
            pi[840 + k] = 840 + T0i[tuple(sorted(pi[list(t)]))]
    if n > 1440:
        for k, (a, b) in enumerate(C1edges):
            pa, pb = pi[a], pi[b]
            assert sorted((L2.ptype(a), L2.ptype(b))) == sorted((L2.ptype(pa), L2.ptype(pb)))
            pi[1440 + k] = 1440 + C1i[tuple(sorted((pa, pb)))]
    assert (pi >= 0).all()
    return pi


def simplex_keys(S, n):
    S = np.sort(np.asarray(S, np.int64), axis=1)
    key = np.zeros(len(S), np.int64)
    for c in range(S.shape[1]):
        key = key * n + S[:, c]
    return key


def signed_perm(S, pi, n):
    """Signed permutation of the sorted-tuple simplices S under the vertex map pi: (target index, sign) per simplex."""
    img = pi[np.asarray(S)]
    order = np.argsort(img, axis=1)
    srt = np.take_along_axis(img, order, axis=1)
    # parity of the sorting permutation
    k = img.shape[1]
    inv = np.zeros(len(img), int)
    for a in range(k):
        for b in range(a + 1, k):
            inv += (img[:, a] > img[:, b])
    sign = np.where(inv % 2 == 0, 1, -1)
    keys = simplex_keys(srt, n)
    base = simplex_keys(S, n)
    pos = {int(kk): i for i, kk in enumerate(base)}
    tgt = np.array([pos.get(int(kk), -1) for kk in keys])
    return tgt, sign


def boundary(Sk, Skm1, n):
    """d_k from sorted k-simplices to sorted (k-1)-simplices, as an integer sparse matrix."""
    pos = {int(kk): i for i, kk in enumerate(simplex_keys(Skm1, n))}
    rows, cols, vals = [], [], []
    Sk = np.asarray(Sk)
    for drop in range(Sk.shape[1]):
        face = np.delete(Sk, drop, axis=1)
        idx = [pos[int(kk)] for kk in simplex_keys(face, n)]
        rows.extend(idx); cols.extend(range(len(Sk))); vals.extend([(-1) ** drop] * len(Sk))
    return sp.csr_matrix((vals, (rows, cols)), shape=(len(Skm1), len(Sk)), dtype=np.int64)


def perm_matrix(tgt, sign, m):
    return sp.csr_matrix((sign, (tgt, np.arange(m))), shape=(m, m), dtype=np.int64)


def check_mesh(level, ex, table, mult, E0, T0, log):
    C, _, _, _, _ = L2.build(level)
    T = M2.tets_of(C)
    n = C.n
    E = np.array(C.edges); F = np.array(C.tris)
    V0f = None
    out = dict(level=str(level), vertices=int(n), edges=int(len(E)), faces=int(len(F)), tets=int(len(T)))
    # I0 (labelled float sanity checks of the labelling; the exact content is above)
    exf_code = C.P[:120]
    _, V0f = exact_elements()
    out["I0_code_vertices_are_the_snapped_floats"] = bool(np.array_equal(exf_code, V0f))
    out["I0_exact_vs_float_max"] = float(np.abs(np.array([[float(c) for c in q] for q in ex]) - V0f).max())
    if n > 120:
        mids = np.array([(V0f[i] + V0f[j]) / np.linalg.norm(V0f[i] + V0f[j]) for i, j in E0])
        cens = np.array([V0f[list(t)].sum(0) / np.linalg.norm(V0f[list(t)].sum(0)) for t in T0])
        P1 = C.C1.P if hasattr(C, "C1") else C.P
        out["I0_level1_labelling_float_max"] = float(max(np.abs(P1[120:840] - mids).max(), np.abs(P1[840:1440] - cens).max()))
    E0i = {e: k for k, e in enumerate(E0)}
    T0i = {t: k for k, t in enumerate(T0)}
    C1edges = [tuple(e) for e in C.C1.edges] if hasattr(C, "C1") else []
    C1i = {e: k for k, e in enumerate(C1edges)}
    if C1edges:
        P1 = C.C1.P
        sp_f = []
        for (i, j) in C1edges:
            ti, tj = L2.ptype(i), L2.ptype(j)
            if ti == tj:
                a_, b_, al = i, j, 0.5
            else:
                (a_, ta), (b_, tb) = sorted(((i, ti), (j, tj)), key=lambda z: "VEC".index(z[1]))
                al = float(L2.ALPHA_V2W[(ta, tb)])
            v = (1 - al) * P1[a_] + al * P1[b_]
            sp_f.append(v / np.linalg.norm(v))
        out["I0_v2w_labelling_float_max"] = float(np.abs(C.P[1440:] - np.array(sp_f)).max())
    ok = dict(I1=True, I2=True, I3=True)
    pis = {}
    d1, d2, d3 = boundary(E, np.arange(n)[:, None], n), boundary(F, E, n), boundary(T, F, n)
    for side in ("L", "R"):
        pis[side] = np.zeros((120, n), int)
        for k in range(120):
            pi = exact_perm(k, side, ex, table, E0i, T0i, E0, T0, C1edges, C1i, n)
            pis[side][k] = pi
            if not np.array_equal(pi, C.vmap[side][k]):
                ok["I1"] = False
            tE, sE = signed_perm(E, pi, n); tF, sF = signed_perm(F, pi, n); tT, sT = signed_perm(T, pi, n)
            if (tE < 0).any() or (tF < 0).any() or (tT < 0).any():
                ok["I2"] = False
                continue
            if not (np.array_equal(tE, C.emap[side][k]) and np.array_equal(sE, C.esgn[side][k])):
                ok["I3"] = False
            P0 = perm_matrix(pi, np.ones(n, np.int64), n)
            P1m, P2m, P3m = perm_matrix(tE, sE, len(E)), perm_matrix(tF, sF, len(F)), perm_matrix(tT, sT, len(T))
            for A_, B_ in ((P0 @ d1, d1 @ P1m), (P1m @ d2, d2 @ P2m), (P2m @ d3, d3 @ P3m)):
                if (A_ - B_).count_nonzero() != 0:
                    ok["I3"] = False
    # I4: group laws on the exact permutations
    hom = all(np.array_equal(pis[s][mult[a][b]], pis[s][a][pis[s][b]]) for s in ("L", "R") for a in range(120) for b in range(120))
    comm = all(np.array_equal(pis["L"][a][pis["R"][b]], pis["R"][b][pis["L"][a]]) for a in range(120) for b in range(120))
    m1 = table[qkey((-ONE, ZERO, ZERO, ZERO))]
    central = bool(np.array_equal(pis["L"][m1][pis["R"][m1]], np.arange(n)))
    out.update(I1_vmap_equals_exact=ok["I1"], I2_incidence_invariant=ok["I2"], I3_signed_maps_and_chain_maps=ok["I3"],
               I4_homomorphism=bool(hom), I4_sides_commute=bool(comm), I4_central_pair_trivial=central)
    out["pass"] = bool(all(out[k] for k in ("I1_vmap_equals_exact", "I2_incidence_invariant", "I3_signed_maps_and_chain_maps",
                                             "I4_homomorphism", "I4_sides_commute", "I4_central_pair_trivial",
                                             "I0_code_vertices_are_the_snapped_floats")))
    log(f"level {level}: {n} vertices, {len(E)} edges, {len(F)} faces, {len(T)} tets; " +
        ", ".join(f"{k} {v}" for k, v in out.items() if k.startswith("I")) + f"; pass {out['pass']}")
    return out


if __name__ == "__main__":
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)       # noqa: E731
    ex, V0f = exact_elements()
    table = {qkey(q): i for i, q in enumerate(ex)}
    unit = all((q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3]) == ONE for q in ex)
    mult = [[table.get(qkey(qmul(ex[a], ex[b])), -1) for b in range(120)] for a in range(120)]
    closed = all(m >= 0 for row in mult for m in row)
    E0, T0 = construction(ex)
    G0 = V0f @ V0f.T
    E0_float = [(i, j) for i in range(120) for j in range(i + 1, 120) if abs(G0[i, j] - SR.PHI / 2) < 1e-9]
    out = dict(registration="f1465adb", I0_distinct=len(table) == 120, I0_unit=unit, I0_closed=closed,
               I0_edges_exact_equals_code=E0 == E0_float, edges600=len(E0), cells600=len(T0), meshes={})
    log(f"I0: 120 distinct exact elements {out['I0_distinct']}, unit {unit}, closed under products {closed}; 600-cell edges "
        f"{len(E0)} (exact list equals the code's float-tolerance list: {out['I0_edges_exact_equals_code']}), cells {len(T0)}")
    for level in (0, 1, "2w"):
        out["meshes"][str(level)] = check_mesh(level, ex, table, mult, E0, T0, log)
        json.dump(out, open(sys.argv[1], "w"), indent=1)
    allpass = all(out[k] for k in ("I0_distinct", "I0_unit", "I0_closed", "I0_edges_exact_equals_code")) and \
        all(m["pass"] for m in out["meshes"].values())
    out["all_pass"] = bool(allpass)
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    log(f"all checks pass on all three meshes: {allpass}")
