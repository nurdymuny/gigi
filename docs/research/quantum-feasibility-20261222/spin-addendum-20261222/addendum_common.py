"""Shared exact helpers for the spin-resolved exploratory addendum.

Everything here reads the archived study only. It reuses the registered certificate in ../screens.py unchanged.
"""
import hashlib
import itertools
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
RESULTS = STUDY / "results.json"
TROTTER = STUDY / "statevectors-trotter.npz"
sys.path.insert(0, str(STUDY))
import screens as SC  # noqa: E402  (the registered power-sum and full atom-removal tests, unchanged)

LADDER = SC.LADDER
ORDER = 12


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def inputs():
    return {p.name: sha(p) for p in (RESULTS, TROTTER, STUDY / "screens.py")}


def rows():
    return json.loads(RESULTS.read_text(encoding="utf-8"))["rows"]


def save(name, value):
    """Write a receipt; an existing receipt must be reproduced byte for byte, never replaced."""
    raw = (json.dumps(value, indent=1, allow_nan=False) + "\n").encode("utf-8")
    path = HERE / name
    if path.exists():
        assert path.read_bytes() == raw, f"{name} differs from the committed receipt"
        return "reproduced"
    path.write_bytes(raw)
    return "written"


def popc(b):
    return bin(b).count("1")


def states(n, weight):
    return [b for b in range(1 << n) if popc(b) == weight]


def ham(n, edges, st):
    """Integer H = sum J (XX + YY + ZZ) on the given computational states (bit p of b is site p)."""
    idx = {b: i for i, b in enumerate(st)}
    h = [[0] * len(st) for _ in st]
    for i, b in enumerate(st):
        for p, q, J in edges:
            diff = ((b >> p) ^ (b >> q)) & 1
            h[i][i] += J * (1 - 2 * diff)
            if diff:
                h[idx[b ^ (1 << p) ^ (1 << q)]][i] += 2 * J
    return h


def shifted(h, M):
    """A = M I - H as an exact object array."""
    d = len(h)
    return np.array([[M * (i == j) - h[i][j] for j in range(d)] for i in range(d)], dtype=object)


def moments(A, order=ORDER):
    return SC.direct_moments(A, order)


def pd(M):
    """Exact LDL^T without pivoting: positive definite iff every pivot is positive."""
    A = [[F(x) for x in r] for r in M]
    d = len(A)
    for k in range(d):
        if A[k][k] <= 0:
            return False
        for i in range(k + 1, d):
            if A[i][k]:
                f = A[i][k] / A[k][k]
                for j in range(k, d):
                    A[i][j] -= f * A[k][j]
    return True


def nullspace(M, ncols):
    """Exact rational nullspace basis, as a list of vectors."""
    A = [[F(x) for x in r] for r in M]
    piv, r = [], 0
    for c in range(ncols):
        p = next((i for i in range(r, len(A)) if A[i][c] != 0), None)
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        inv = 1 / A[r][c]
        A[r] = [x * inv for x in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        piv.append(c)
        r += 1
    basis = []
    for f in [c for c in range(ncols) if c not in piv]:
        v = [F(0)] * ncols
        v[f] = F(1)
        for i, c in enumerate(piv):
            v[c] = -A[i][f]
        basis.append(v)
    return basis


def highest_weight_basis(n, S):
    """Exact basis of spin-S highest-weight vectors: ker(S^+) inside the S^z = S sector (popcount n/2 + S)."""
    k = n // 2
    st, up = states(n, k + S), states(n, k + S + 1)
    if not up:
        return st, [[F(int(i == j)) for i in range(len(st))] for j in range(len(st))]
    iu = {b: i for i, b in enumerate(up)}
    Sp = [[0] * len(st) for _ in up]
    for j, b in enumerate(st):
        for i in range(n):
            if not (b >> i) & 1:
                Sp[iu[b | (1 << i)]][j] += 1
    return st, nullspace(Sp, len(st))


def spin_dims(n):
    k = n // 2
    return {S: math.comb(n, k - S) - (math.comb(n, k - S - 1) if k - S - 1 >= 0 else 0) for S in range(k + 1)}


def certify(m, T):
    """First ladder order at which the registered power-sum or full atom-removal test excludes; None if none."""
    for k in LADDER:
        if SC.power(m, k, T):
            return dict(order=k, method="power")
        if SC.christoffel(m, k, T)["excluded"]:
            return dict(order=k, method="atom_removal")
    return None


def hafnian(vs, w):
    if not vs:
        return 1
    i, *rest = vs
    return sum(w.get((min(i, j), max(i, j)), 0) * hafnian([x for x in rest if x != j], w) for j in rest)


def matchings(vs, w):
    if not vs:
        return [[]]
    i, *rest = vs
    out = []
    for j in rest:
        e = (min(i, j), max(i, j))
        if e in w:
            for m in matchings([x for x in rest if x != j], w):
                out.append([e] + m)
    return out


def next_order_terms(n, edges, M):
    """The three contributions to m+_{k+1} - m-_{k+1} (see ADDENDUM.md, section 2.3)."""
    w = {(min(p, q), max(p, q)): J for p, q, J in edges}
    V = list(range(n))
    haf = hafnian(V, w)
    doubled = sum(sum(w[e] for e in D) * math.prod(w[e] for e in D) for D in matchings(V, w))
    claw = 0
    for v in V:
        nb = [u for u in V if (min(u, v), max(u, v)) in w]
        for a, b, c in itertools.combinations(nb, 3):
            rest = [x for x in V if x not in (v, a, b, c)]
            claw += w[(min(v, a), max(v, a))] * w[(min(v, b), max(v, b))] * w[(min(v, c), max(v, c))] * hafnian(rest, w)
    k = n // 2
    predicted = 4 ** k * math.factorial(k + 1) * (-1) ** k * (M * haf + doubled - claw)
    return dict(hafnian=haf, doubled_edge_sum=doubled, claw_sum=claw, predicted=predicted)
