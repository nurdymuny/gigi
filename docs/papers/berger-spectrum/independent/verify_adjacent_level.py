"""Exact checks for the version 4 adjacent-charge proof and root enclosure."""
import json
from pathlib import Path

import sympy as sp


def require_equal(actual, expected, label):
    delta = actual - expected
    if isinstance(delta, sp.MatrixBase):
        equal = all(sp.simplify(v) == 0 for v in delta)
    else:
        equal = sp.simplify(delta) == 0
    if not equal:
        raise ValueError(label)


def main():
    root = Path(__file__).resolve().parents[4]
    rows = root / "research/su2-floor-family-20261119/block_rows_symbolic.json"
    receipt = json.loads(rows.read_bytes())
    charges = list(map(tuple, receipt["charges"]))
    t, l = sp.symbols("t l", positive=True)
    u = sp.Symbol("u")
    w = [sp.sympify(v, locals={"t": t}) for v in receipt["w"]]
    c, up, down = [
        sp.Matrix([[sp.sympify(v, locals={"t": t}) for v in row] for row in receipt[key]])
        for key in ("C", "Omega_plus", "Omega_minus")
    ]

    def block(spin, states):
        out = sp.zeros(len(states))
        for col, (m, a) in enumerate(states):
            out[col, col] += (w[a] - 2*m/sp.sqrt(t))**2 + 4*(spin*(spin + 1) - m*m)
            for row, (n, b) in enumerate(states):
                if n == m:
                    out[row, col] += c[b, a]
                elif n == m + 1:
                    out[row, col] += 2*sp.I*sp.sqrt((spin-m)*(spin+m+1))*down[b, a]
                elif n == m - 1:
                    out[row, col] += 2*sp.I*sp.sqrt((spin+m)*(spin-m+1))*up[b, a]
        return out

    adjacent = [(l, charges.index((1, 0))), (l, charges.index((0, 1))),
                (l-1, charges.index((1, 1)))]
    mu = (2*l+2)**2/t - 2*t
    vector = sp.Matrix([sp.sqrt(t), sp.sqrt(t), -sp.sqrt(l)])
    second = sp.Matrix([0, 1, 0])
    require_equal(block(l, adjacent) - mu*sp.eye(3),
                  4*(vector*vector.T + (t-1)*second*second.T),
                  "adjacent block factorization")
    require_equal((block(l, adjacent) - mu*sp.eye(3))*sp.Matrix([sp.sqrt(l/t), 0, 1]),
                  sp.zeros(3, 1), "adjacent block kernel")

    # For j=1, charge 1/2, compare the remaining block with mu rather than
    # with the twist; Sylvester's criterion uses its leading principal minors.
    half = sp.Rational(1, 2)
    states = [(half-sum(a), k) for k, a in enumerate(charges) if abs(half-sum(a)) <= half]
    order = [(m, charges[k]) for m, k in states]
    if order != [(half, (-1, 1)), (half, (0, 0)), (-half, (0, 1)),
                 (half, (1, -1)), (-half, (1, 0))]:
        raise ValueError("j=1 basis order differs from the paper")
    shifted = block(half, states) - mu.subs(l, half)*sp.eye(5)
    require_equal(shifted, shifted.H, "remaining block Hermiticity")
    factors = [2/t, 4/t**2, 32/t**3, 64*(t-1)/t**4, 256*(t-1)**2/t**5]
    coefficients = [
        (10, 15, 4),
        (76, 252, 255, 96, 12),
        (196, 948, 1713, 1484, 655, 142, 12),
        (296, 3740, 10730, 13117, 8169, 2728, 466, 32),
        (32, 1432, 12804, 24510, 20777, 9345, 2324, 302, 16),
    ]
    for k, (factor, coeffs) in enumerate(zip(factors, coefficients), 1):
        poly = sum(coefficient*(t-2)**degree for degree, coefficient in enumerate(coeffs))
        minor = shifted[:k, :k].det(method="berkowitz")
        require_equal(minor, factor*poly, f"principal minor {k}")
    j = 2*l
    twist = (j*(j+2)-2*(t-3)*j-2*(t-2)*(t+4))/t
    gap = (mu-twist).subs(l, half)
    require_equal(gap, 6-16/t, "j=1 gap formula")
    require_equal(gap.subs(t, sp.Rational(11, 4)), sp.Rational(2, 11), "endpoint gap")

    polynomial = sp.Poly(3*u**8+121*u**7+1066*u**6-2836*u**5-18624*u**4
                         +20992*u**3+181248*u**2-425984*u+262144, u)
    lo = sp.Rational("2.73112227823811362312")
    hi = sp.Rational("2.73112227823811362313")
    if not (polynomial.eval(lo) < 0 < polynomial.eval(hi)
            and polynomial.count_roots(lo, hi) == 1
            and polynomial.count_roots(hi, sp.oo) == 0):
        raise ValueError("largest positive root enclosure")

    x, y = sp.symbols("x y", real=True)
    energy = ((y*y - 2*sp.sqrt(t)*x)**2 + 2*y*y*(x-2/sp.sqrt(t))**2)/2
    require_equal(sp.diff(energy, x, 2), 4*t+2*y*y, "constant trial quotient")
    require_equal(sp.diff(energy, x).subs({x: (2-t)/sp.sqrt(t), y: sp.sqrt(t)}),
                  8*sp.sqrt(t)*(1-t), "nonstationary Berger field for t>1")
    print("PASS: exact adjacent block and kernel, five j=1 principal minors,")
    print("      the exact gap, largest-root enclosure and constant trial quotient.")


if __name__ == "__main__":
    main()
