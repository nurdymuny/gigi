"""Rebuild the published 2I deck group over Z[phi], without a mesh."""

from collections import Counter
from itertools import permutations, product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ZERO, ONE, TWO, PHI = (0, 0), (1, 0), (2, 0), (0, 1)
SOURCES = {
    "quaternion_coordinates_table_1": "https://arxiv.org/pdf/quant-ph/0608117#page=35",
    "independent_group_construction": "https://doi.org/10.3390/sym10080326",
    "metric_and_transverse_spectrum_appendix_D": "https://doi.org/10.1112/jlms.70431",
    "optional_topology_only_triangulation":
        "https://regina-normal.github.io/7.0/engine-docs/classregina_1_1Example_3_013_01_4.html",
}


def mul(p, q):
    a, b = p
    c, d = q
    return a*c + b*d, a*d + b*c + b*d


def neg(p):
    return -p[0], -p[1]


def deck_group():
    """Each coordinate (a,b) means (a+b*phi)/2 in (1,i,j,k) order."""
    axes = {tuple(s if i == k else ZERO for i in range(4))
            for k in range(4) for s in (TWO, neg(TWO))}
    half = set(product((ONE, neg(ONE)), repeat=4))
    even = [p for p in permutations(range(4))
            if sum(p[i] > p[j] for i in range(4) for j in range(i+1, 4)) % 2 == 0]
    golden = set()
    for a, b, c in product((1, -1), repeat=3):
        coord = (ZERO, (a, 0), (-b, b), (0, c))
        golden.update(tuple(coord[i] for i in p) for p in even)
    if (len(axes), len(half), len(golden)) != (8, 16, 96):
        raise ArithmeticError("unexpected quaternion family sizes")
    return sorted(axes | half | golden)


def multiply_deck(q, r):
    ixs = ((1, 1, 1, 1), (1, 1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1))
    rhs = ((0, 1, 2, 3), (1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0))
    out = []
    for i in range(4):
        signs = (1, -1, -1, -1) if i == 0 else ixs[i]
        terms = [mul(q[j], r[rhs[i][j]]) for j in range(4)]
        a, b = (sum(s*v[k] for s, v in zip(signs, terms)) for k in (0, 1))
        if a % 2 or b % 2:
            raise ArithmeticError("product left the doubled coordinate ring")
        out.append((a//2, b//2))
    return tuple(out)


def model_data():
    group = deck_group()
    as_set = set(group)
    identity = (TWO, ZERO, ZERO, ZERO)
    if len(as_set) != 120:
        raise ArithmeticError("expected 120 group elements")
    for q in group:
        inv = q[:1] + tuple(map(neg, q[1:]))
        if multiply_deck(q, inv) != identity:
            raise ArithmeticError("nonunit quaternion")
        if any(multiply_deck(q, r) not in as_set for r in group):
            raise ArithmeticError("deck group failed closure")
    classes = Counter(q[0] for q in group)
    expected = {
        (2, 0): 1, (-2, 0): 1, (0, 0): 30, (1, 0): 20, (-1, 0): 20,
        (0, 1): 12, (1, -1): 12, (-1, 1): 12, (0, -1): 12,
    }
    if classes != expected:
        raise ArithmeticError("the published coordinates and trace multiplicities differ")
    return {
        "model": "2I\\SU(2), the Poincare homology sphere",
        "cover": "unit quaternions q with |q|=1",
        "metric": "R^2 diag(t,1,1) in the left-invariant i,j,k frame, [i,j]=2k",
        "deck_action": "q -> gamma*q (left quaternion multiplication)",
        "coordinate_order": ["1", "i", "j", "k"],
        "encoding": "(a,b) -> (a+b*phi)/2, phi=(1+sqrt(5))/2",
        "quaternions": group,
        "round_min_deck_distance_at_R1": "pi/5",
        "verified": {"unit_quaternions": len(group), "closed_products": len(group)**2},
        "public_sources": SOURCES,
    }


if __name__ == "__main__":
    (HERE / "model-2i.json").write_text(
        json.dumps(model_data(), indent=1) + "\n", encoding="ascii",
    )
