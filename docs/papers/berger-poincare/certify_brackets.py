#!/usr/bin/env python3
"""Independently enclose four endpoint signs; requires python-flint."""

import argparse
from fractions import Fraction
import json
from pathlib import Path
from time import perf_counter

import flint
from flint import arb, ctx, fmpq


ENDPOINTS = (("0.48220", -1), ("0.48222", 1), ("2.11166", 1), ("2.11168", -1))
J = 1800
T = arb(fmpq(1, 20000))
CLASSES = (
    (1, (2, 0)), (1, (-2, 0)), (30, (0, 0)), (20, (1, 0)), (20, (-1, 0)),
    (12, (0, 1)), (12, (1, -1)), (12, (-1, 1)), (12, (0, -1)),
)


def mul(p, q):
    """Multiply in Z[phi], phi^2 = phi + 1."""
    a, b = p
    c, d = q
    return a*c + b*d, a*d + b*c + b*d


def relative_weights(last):
    numerators = [[[0, 0] for _ in range(last + 1)] for _ in range(2)]
    for size, x in CLASSES:
        a, b = mul(x, x)
        characters = ((a - 4, b), (a + b - 4, -b))
        prev, curr = (0, 0), (1, 0)
        for j in range(last + 1):
            for num, chi in zip(numerators, characters):
                u, v = mul(curr, chi)
                num[j][0] += size*u
                num[j][1] += size*v
            u, v = mul(x, curr)
            prev, curr = curr, (u - prev[0], v - prev[1])
    for num in numerators:
        if not all(v == 0 and u % 120 == 0 for u, v in num):
            raise ArithmeticError("nonintegral character multiplicity")
    return tuple([u // 120 for u, _ in num] for num in numerators)


def round_energy(w):
    """Exact sum of the quadratic frequency polynomial in each residue class."""
    result = Fraction(0)
    for r in range(2, 61, 2):
        a = Fraction(r, 60)
        z1 = -(a*a - a + Fraction(1, 6))/2
        z2 = -(a**3 - 3*a*a/2 + a/2)/3
        left, right = w[(r - 2) % 60], w[r % 60]
        result += ((left + right)*60**2*z2 + (left - right)*60*z1)/2
    return result


def bounds():
    c = arb(fmpq(1, 200))
    below = (arb("8e16") * c**(-arb(5)/2)
             * (c / T).gamma_upper(arb(5)/2))
    q = (arb(J + 3)/arb(J + 2))**2 * (-T*(2*J + 3)/3).exp()
    if not q < 1:
        raise ArithmeticError("spectral tail ratio not below one")
    above = 24/T.sqrt() * (J + 2)**2 * (-T*(J + 1)**2/3).exp() / (1 - q)
    return below, above


def integrated_level(level):
    return level * (T * level**2).gamma_upper(-arb(1)/2)


def endpoint(t, w, error):
    if not (arb(fmpq(9, 20)) <= t <= arb(3)):
        raise ValueError("outside the analytic bound's t-range")
    root = t.sqrt()
    scale = 1 / root
    anisotropy = 4*(1/t - 1)
    total = 6 / T.sqrt()
    for j in range(0, J + 1, 2):
        if w[j] == 0:
            continue
        part = (1 if j == 0 else 2) * integrated_level(2*root + j*scale)
        part += 2 * integrated_level((j + 2)*scale)
        for m in range(j // 2):
            middle = (t + j*(j + 2) + m*m*anisotropy).sqrt()
            term = integrated_level(middle - root) + integrated_level(middle + root)
            part += term if m == 0 else 2*term
        total += w[j] * part
    total += arb(0, error.upper())
    return total / (2 * (-arb(1)/2).gamma())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    ctx.prec = 96
    # T was created at import at the default precision. Rebuild it and prove
    # that the specified exact rational remains enclosed at this precision.
    global T
    T = arb(fmpq(1, 20000))
    wa, wb = relative_weights(J)
    exact = tuple(round_energy(w) for w in (wa, wb))
    if exact != (Fraction(7, 90), Fraction(187, 90)):
        raise ArithmeticError("exact round-energy control failed")
    if not all(w[j] == w[j % 60] and (j % 2 == 0 or not w[j])
               for w in (wa, wb) for j in range(J + 1)):
        raise ArithmeticError("character periodicity or central parity failed")
    below, above = bounds()
    print(f"Round offsets exact: {exact}; integral tails: {below}, {above}", flush=True)
    rows = []
    for label, sign in ENDPOINTS:
        start = perf_counter()
        result = endpoint(arb(label), wa, below + above)
        row = {
            "t": label, "expected_sign": sign, "energy_ball": str(result),
            "pass": result*sign > 0, "seconds": round(perf_counter() - start, 2),
        }
        print(row, flush=True)
        rows.append(row)
    passed = all(row["pass"] for row in rows)
    result = {
        "status": "PASS" if passed else "FAIL",
        "scope": "endpoint signs only; at least one zero in each bracket",
        "python_flint": flint.__version__, "precision_bits": ctx.prec,
        "T": "1/20000", "max_j": J, "round_offsets_exact": list(map(str, exact)),
        "below_T_integral_bound": str(below), "above_J_integral_bound": str(above),
        "endpoints": rows,
    }
    if args.receipt:
        args.receipt.write_text(json.dumps(result, indent=2) + "\n", encoding="ascii")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
