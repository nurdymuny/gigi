"""Exact charge-zero origin recursion at SU(2), t=3, through order five."""

import json
import sys
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import permutations, product
from pathlib import Path

WEIGHTS = (3, 3, 3, 1, 1, 1, 1, 1, 1)
ZERO = (0,) * 9
DET = [
    (tuple(3 * row + p[row] for row in range(3)),
     (-1) ** sum(p[i] > p[j] for i in range(3) for j in range(i + 1, 3)))
    for p in permutations(range(3))
]


def bump(key, i, n):
    return key[:i] + (key[i] + n,) + key[i + 1:]


def nonzero(terms):
    return {key: coef for key, coef in terms.items() if coef}


def hermite_x(poly, i):
    out = defaultdict(Q)
    for key, coef in poly.items():
        out[bump(key, i, 1)] += coef
        if key[i]:
            out[bump(key, i, -1)] += coef * Q(key[i], 2 * WEIGHTS[i])
    return out


def hermite_l1(poly):
    out = defaultdict(Q)
    for indices, sign in DET:
        for i in indices:
            j, k = [x for x in indices if x != i]
            d = {bump(key, i, -1): coef * key[i] for key, coef in poly.items() if key[i]}
            for key, coef in hermite_x(hermite_x(d, j), k).items():
                out[key] -= sign * coef
    return out


def hermite_recursion():
    r = {bump(ZERO, i, 2): Q(1) for i in range(3, 9)}
    polys, coeff = [r], [Q(2)]
    for n in range(1, 6):
        moved = hermite_l1(polys[-1])
        # The six terms of r are orthogonal with equal Hermite norms.
        coeff.append(sum(moved[key] for key in r) / len(r))
        rhs = defaultdict(Q, {key: -val for key, val in moved.items()})
        for k in range(1, n + 1):
            for key, val in polys[n - k].items():
                rhs[key] += coeff[k] * val
        result = {}
        for key, val in nonzero(rhs).items():
            den = sum(d * w for d, w in zip(key, WEIGHTS)) - 2
            if den == 0:
                raise ValueError(f"nonzero resonant component at order {n}: {key}")
            result[key] = val / den
        polys.append(result)
    return coeff, polys


@cache
def monic_hermite(n, w):
    if n < 2:
        return ((n, Q(1)),)
    out = defaultdict(Q, {degree + 1: c for degree, c in monic_hermite(n - 1, w)})
    for degree, c in monic_hermite(n - 2, w):
        out[degree] -= Q(n - 1, 2 * w) * c
    return tuple(nonzero(out).items())


def to_monomials(poly):
    out = defaultdict(Q)
    for key, coeff in poly.items():
        for terms in product(*(monic_hermite(n, w) for n, w in zip(key, WEIGHTS))):
            powers, values = zip(*terms)
            c = coeff
            for v in values:
                c *= v
            out[powers] += c
    return nonzero(out)


def monomial_residual(coeff, polys, n):
    # Verify the differential operator directly, without a Hermite solve.
    out = defaultdict(Q)
    for key, c in polys[n].items():
        out[key] += c * sum(d * w for d, w in zip(key, WEIGHTS))
        for i, d in enumerate(key):
            if d >= 2:
                out[bump(key, i, -2)] -= c * Q(d * (d - 1), 2)
    if n:
        for key, c in polys[n - 1].items():
            for indices, sign in DET:
                for i in indices:
                    if key[i]:
                        j, k = [a for a in indices if a != i]
                        out[bump(bump(bump(key, i, -1), j, 1), k, 1)] -= c * sign * key[i]
    for k in range(n + 1):
        for key, c in polys[n - k].items():
            out[key] -= coeff[k] * c
    return nonzero(out)


def main(out):
    coeff, polys = hermite_recursion()
    quartic_parts = {
        degree: sum(hermite_l1({k: c for k, c in polys[3].items() if sum(k) == degree})[k]
                    for k in polys[0]) / len(polys[0])
        for degree in sorted({sum(k) for k in polys[3]})
    }
    monomials = list(map(to_monomials, polys))
    wrong_coeff = [*coeff]
    wrong_coeff[4] = -wrong_coeff[4]
    omitted = [*monomials]
    omitted[5] = {}
    residual_sizes = [len(monomial_residual(coeff, monomials, n)) for n in range(6)]
    gates = {
        "second_order_control": coeff[2] * 3 == Q(-16, 3),
        "odd_coefficients_zero": coeff[1] == coeff[3] == coeff[5] == 0,
        "polynomial_parity": all(sum(k) % 2 == n % 2 for n, p in enumerate(polys) for k in p),
        "quartic_coefficient": coeff[4] * 9 == Q(-872, 27),
        "projection_breakdown": sum(quartic_parts.values()) == coeff[4],
        "all_six_monomial_residuals_zero": residual_sizes == [0] * 6,
        "wrong_quartic_sign_rejected": bool(monomial_residual(wrong_coeff, monomials, 4)),
        "omitted_fifth_order_rejected": bool(monomial_residual(coeff, omitted, 5)),
    }
    rec = {"schema": "six-shapes-origin-quartic-1", "t": 3, "s": 1, "algebra": "su(2)",
           "scaled_coefficients": [str(c) for c in coeff],
           "scaled_quartic_by_degree_of_psi3": {k: str(c) for k, c in quartic_parts.items()},
           "coefficient_of_sqrt3_in_e4": str(coeff[4] * 9),
           "hermite_terms": list(map(len, polys)), "monomial_residual_terms": residual_sizes,
           "gates": gates, "pass": all(gates.values())}
    data = json.dumps(rec, indent=2) + "\n"
    with Path(out).open("x", encoding="utf-8", newline="\n") as f:
        f.write(data)
    print(data, end="")
    if not rec["pass"]:
        raise SystemExit("quartic origin check failed")


if __name__ == "__main__":
    main(sys.argv[1])
