"""V2w as an exact seed: the geometry certificate registered at 69f099e5
(docs/research/lattice-routeB-V2w-seed-certificate-registration-2026-12-17.md). Geometry only: no spectrum.

K0  gate: the exact recipes reproduce the construction's binary64 points within 1e-12.
K1  SHA-256 of the canonical tetrahedron list and of the vertex recipes; counts V, E, F, T and chi.
K2  (a) every triangle in exactly two tetrahedra; (b) a coherent orientation, propagated with no conflict, reaching
    every tetrahedron; (c) every oriented cone determinant certified nonzero, all of one sign (Arb balls).
K3  Arb-certified  S = sum_K (det Gamma_K)^2 / (6 |det X_K|^3)  <  4 pi^2   (Proposition 7.2 (iii)).

Arithmetic: python-flint Arb balls at 128 bits; every ball contains the exact value (sqrt 5, the normalisations, the
rational alpha and pi included). The hash identifies the list certified here, not any earlier unrecorded list.
Run: python research/lattice-bridge-20261214/v2w_seed_certificate.py
     -> v2w_seed_certificate.json, v2w_seed_tets.txt, v2w_seed_vertices.txt (and stdout for the .log)"""
import hashlib
import json
import math
import platform
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np
import scipy
from scipy.spatial import cKDTree
import flint
from flint import arb, arb_mat, ctx

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageD_level2 as L2          # noqa: E402  (the construction, exactly as the earlier runs)
import routeB_m2 as M2              # noqa: E402

ctx.prec = 128
TOL = 1e-12
T0 = time.time()


def log(s):
    print(f"[{time.time() - T0:7.1f}s] {s}", flush=True)


def fdown(x):
    return math.nextafter(float(x), -math.inf)


def fup(x):
    return math.nextafter(float(x), math.inf)


# ------------------------------------------------------------------ the construction
log("building V2w with stageD_level2.ComplexV2(ALPHA_V2W) and routeB_m2.tets_of, as routeB_R1.make_mesh('2w')")
C = L2.ComplexV2(L2.ALPHA_V2W)
T = M2.tets_of(C)
C1 = C.C1
P, P1 = np.asarray(C.P, float), np.asarray(C1.P, float)
n1, n = len(P1), len(P)
log(f"level 1: {n1} points; V2w: {n} points, {len(T)} tetrahedra")

# ------------------------------------------------------------------ exact recipes (Arb balls)
s5 = arb(5).sqrt()
EXACT = [(0.0, arb(0), "0"), ((math.sqrt(5) - 1) / 4, (s5 - 1) / 4, "(r5-1)/4"), (0.5, arb(1) / 2, "1/2"),
         ((math.sqrt(5) + 1) / 4, (s5 + 1) / 4, "(r5+1)/4"), (1.0, arb(1), "1")]
EF = np.array([e[0] for e in EXACT])


def nrm(v):
    r = sum((x * x for x in v), arb(0)).sqrt()
    return [x / r for x in v]


X = [None] * n          # exact vertex balls (4 arb each)
recipe = [None] * n     # canonical recipe text per vertex
for i in range(120):    # the 600-cell: coordinates in {0, +-(r5-1)/4, +-1/2, +-(r5+1)/4, +-1}
    row, tok = [], []
    for k in range(4):
        x = P1[i, k]
        j = int(np.argmin(np.abs(abs(x) - EF)))
        assert abs(abs(x) - EF[j]) < TOL, (i, k, x)
        sgn = -1 if (x < 0 and j > 0) else 1
        row.append(EXACT[j][1] * sgn)
        tok.append(("-" if sgn < 0 else "+") + EXACT[j][2] if j > 0 else "0")
    X[i] = row
    recipe[i] = f"{i} V " + " ".join(tok)
# 600-cell edges and cells from the exact Gram (dot = (1 + r5)/4 for edges), matched to level 1's points
V0f = P1[:120]
G = V0f @ V0f.T
E0 = [(a, b) for a in range(120) for b in range(a + 1, 120) if abs(G[a, b] - (1 + math.sqrt(5)) / 4) < 1e-9]
adj = {a: set() for a in range(120)}
for a, b in E0:
    adj[a].add(b); adj[b].add(a)
cells = sorted({tuple(sorted((a, b, c, d))) for a, b in E0 for c in adj[a] & adj[b] for d in adj[a] & adj[b]
                if c < d and d in adj[c]})
log(f"600-cell: {len(E0)} edges, {len(cells)} cells")
assert len(E0) == 720 and len(cells) == 600
tree1 = cKDTree(P1)


def place(vf):
    d, k = tree1.query(vf / np.linalg.norm(vf))
    assert d < TOL, d
    return int(k)


for a, b in E0:
    k = place(V0f[a] + V0f[b]); assert 120 <= k < 840 and X[k] is None
    X[k] = nrm([X[a][q] + X[b][q] for q in range(4)]); recipe[k] = f"{k} E mid {a} {b}"
for cl in cells:
    k = place(V0f[list(cl)].sum(0)); assert 840 <= k < 1440 and X[k] is None
    X[k] = nrm([sum((X[c][q] for c in cl), arb(0)) for q in range(4)]); recipe[k] = f"{k} C cen " + " ".join(map(str, cl))
assert all(x is not None for x in X[:n1])
# split points: 1440 + e for level-1 link e, from the lower type (V < E < C); 1/2 for same-type links
for e, (i, j) in enumerate(C1.edges):
    ti, tj = L2.ptype(i), L2.ptype(j)
    if ti == tj:
        a_, b_, al = i, j, Fraction(1, 2)
    else:
        (a_, ta), (b_, tb) = sorted(((i, ti), (j, tj)), key=lambda z: "VEC".index(z[1]))
        al = Fraction(L2.ALPHA_V2W[(ta, tb)])
    A = arb(al.numerator) / al.denominator
    k = n1 + e
    X[k] = nrm([(1 - A) * X[a_][q] + A * X[b_][q] for q in range(4)])
    recipe[k] = f"{k} S link {a_} {b_} alpha {al.numerator}/{al.denominator}"
assert all(x is not None for x in X)

# ------------------------------------------------------------------ K0: the recipe is the construction
dev = max(abs(float(X[i][q].mid()) - P[i, q]) + float(X[i][q].rad()) for i in range(n) for q in range(4))
dev = float(dev)
K0 = bool(dev <= TOL)
log(f"K0 recipe = construction: max |ball - binary64| = {dev:.3e} (gate 1e-12): {K0}")
if not K0:
    raise SystemExit("K0 failed: nothing else is run")

# ------------------------------------------------------------------ K1: hashes and counts
Ts = T[np.lexsort(T.T[::-1])]
tets_txt = "".join(f"{a} {b} {c} {d}\n" for a, b, c, d in Ts.tolist())
vert_txt = "".join(r + "\n" for r in recipe)
(HERE / "v2w_seed_tets.txt").write_text(tets_txt)
(HERE / "v2w_seed_vertices.txt").write_text(vert_txt)
h_tets = hashlib.sha256(tets_txt.encode()).hexdigest()
h_vert = hashlib.sha256(vert_txt.encode()).hexdigest()
assert np.all(np.diff(Ts, axis=1) > 0)
edges = np.unique(np.concatenate([Ts[:, [p, q]] for p in range(4) for q in range(p + 1, 4)]), axis=0)
faces_all = np.concatenate([np.delete(Ts, o, axis=1) for o in range(4)])
faces, fcount = np.unique(faces_all, axis=0, return_counts=True)
used = np.unique(Ts)
counts = dict(V=int(n), V_used=int(len(used)), E=int(len(edges)), F=int(len(faces)), T=int(len(Ts)))
counts["chi"] = counts["V"] - counts["E"] + counts["F"] - counts["T"]
expected = dict(V=13680, E=97680, F=168000, T=84000, chi=0)
counts_match = all(counts[k] == v for k, v in expected.items()) and counts["V_used"] == counts["V"]
log(f"K1 sha256(tets) {h_tets}; sha256(vertices) {h_vert}")
log(f"K1 counts {counts}; equal to the incidence registration's {expected}: {counts_match}")

# ------------------------------------------------------------------ K2: incidence and orientation
K2a = bool(np.all(fcount == 2))
log(f"K2a every triangle in exactly two tetrahedra: {K2a} (counts seen: {sorted(set(fcount.tolist()))})")
# coherent orientation: sigma_t (-1)^o opposite on the two sides of every face (o = local index of the omitted vertex)
nT = len(Ts)
if not K2a:
    raise SystemExit("K2a failed: the pairing of faces in K2b needs every triangle in exactly two tetrahedra")
inv = np.unique(faces_all, axis=0, return_inverse=True)[1].ravel()          # face id per (o, t) block
tet_of = np.tile(np.arange(nT), 4); loc_of = np.repeat(np.arange(4), nT)
order = np.argsort(inv, kind="stable")
pairs = order.reshape(-1, 2)                                               # each face appears exactly twice (K2a)
ta, oa, tb, ob = tet_of[pairs[:, 0]], loc_of[pairs[:, 0]], tet_of[pairs[:, 1]], loc_of[pairs[:, 1]]
nbr = [[] for _ in range(nT)]
for t1, o1, t2, o2 in zip(ta.tolist(), oa.tolist(), tb.tolist(), ob.tolist()):
    nbr[t1].append((t2, o1, o2)); nbr[t2].append((t1, o2, o1))
sig = np.zeros(nT, int); sig[0] = 1; stack = [0]; conflicts = 0
while stack:
    t = stack.pop()
    for u, o1, o2 in nbr[t]:
        want = -sig[t] * (-1) ** (o1 + o2)
        if sig[u] == 0:
            sig[u] = want; stack.append(u)
        elif sig[u] != want:
            conflicts += 1
reached = int(np.count_nonzero(sig))
K2b = conflicts == 0 and reached == nT
log(f"K2b coherent orientation: conflicts {conflicts}, reached {reached} of {nT}: {K2b}")

pos = neg = und = 0
min_pos = min_neg = None
S = arb(0)
for t in range(nT):
    a, b, c, d = Ts[t].tolist()
    M = arb_mat([X[a], X[b], X[c], X[d]])
    D = M.det() * int(sig[t])
    if D > 0:
        pos += 1; lo = D.lower(); min_pos = lo if min_pos is None or lo < min_pos else min_pos
    elif D < 0:
        neg += 1; lo = (-D).lower(); min_neg = lo if min_neg is None or lo < min_neg else min_neg
    else:
        und += 1
        continue
    Ecols = [[X[v][q] - X[a][q] for v in (b, c, d)] for q in range(4)]      # 4 x 3, columns = edge vectors
    Em = arb_mat(Ecols)
    g = (Em.transpose() * Em).det()
    absD = D if D > 0 else -D
    S += g * g / (6 * absD ** 3)
    if (t + 1) % 21000 == 0:
        log(f"  {t + 1} of {nT} tetrahedra")
K2c = und == 0 and (pos == 0 or neg == 0)
sign = "+" if neg == 0 else "-"
min_abs = min_pos if neg == 0 else min_neg
log(f"K2c oriented cone determinants: {pos} positive, {neg} negative, {und} undetermined; one sign: {K2c} "
    f"(sign {sign}; smallest certified |det| >= {fdown(min_abs) if min_abs is not None else None:.6e})")

# ------------------------------------------------------------------ K3: the volume bound
four_pi2 = 4 * arb.pi() ** 2
K3 = bool(K2c and S < four_pi2)
log(f"K3 S = {S.str(12)}; certified S <= {fup(S.upper()):.10f}; 4 pi^2 >= {fdown(four_pi2.lower()):.10f}: {K3}")

passed = bool(K0 and K2a and K2b and K2c and K3)
log(f"VERDICT: {'PASS' if passed else 'FAIL'}  (Proposition 7.2 (i)-(iii) for the hashed list)")
out = dict(registration="69f099e5", object="stageD_level2.ComplexV2(ALPHA_V2W) with routeB_m2.tets_of (as routeB_R1.make_mesh('2w'))",
           arithmetic=dict(library=f"python-flint {flint.__version__} (Arb balls)", prec_bits=ctx.prec),
           environment=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__),
           K0=dict(max_dev=dev, gate=TOL, passed=K0),
           K1=dict(sha256_tets=h_tets, sha256_vertices=h_vert, tets_file="v2w_seed_tets.txt",
                   vertices_file="v2w_seed_vertices.txt", counts=counts, expected=expected, counts_match=counts_match),
           K2=dict(K2a_every_triangle_in_two=K2a, triangle_counts_seen=sorted(set(fcount.tolist())),
                   K2b_conflicts=conflicts, K2b_reached=reached, K2b_passed=K2b,
                   K2c_positive=pos, K2c_negative=neg, K2c_undetermined=und, K2c_sign=sign,
                   K2c_min_abs_det_lower=fdown(min_abs) if min_abs is not None else None, K2c_passed=K2c),
           K3=dict(S=S.str(15), S_upper=fup(S.upper()), four_pi2_lower=fdown(four_pi2.lower()), passed=K3),
           verdict="PASS" if passed else "FAIL",
           note="The hashes identify the list certified here; they do not identify the earlier, unrecorded list used by W0a.")
(HERE / "v2w_seed_certificate.json").write_text(json.dumps(out, indent=1) + "\n")
log("wrote v2w_seed_certificate.json, v2w_seed_tets.txt, v2w_seed_vertices.txt")
