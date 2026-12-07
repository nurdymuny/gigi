"""Disk (alpha = 1/2): closed-form coefficients through W^-14, partial sums against the exact phase root, and a
sharper explicit convergence radius. Companion to all-order-disk-review-draft.md.

Coefficients: C_N = (2/N) [u^{N-2}] (pi + g(u))^N with g(u) = sum_{m odd >= 3} c_m u^m,
c_m = -delta_m = (-1)^((m+1)/2) (2^m - 2) zeta(m) / m (the draft's Hurwitz form at alpha = 1/2).
Exact root: q solving W q + delta(q) - (2 log 2) q = pi with the full log-Gamma phase (no truncation), 60 digits.
Radius: on |u| = 0.44, |g(u)| <= zeta(3) (artanh(0.88) - 0.88), so |pi + g| <= 3.73754 and |t (pi + g)| < 0.44 for
|t| < 1/8.5. Writes coefficients-w2-w14.md and exact-root-partial-sums.csv."""
import csv
from pathlib import Path

import mpmath as mp
import sympy as sp

HERE = Path(__file__).resolve().parent
NMAX = 16
Z = {m: sp.Symbol(f"zeta{m}") for m in range(3, NMAX, 2)}


def c_m(m):
    return sp.Integer(-1) ** ((m + 1) // 2) * (2 ** m - 2) * Z[m] / m


def coefficient(N):
    if N == 2:
        return sp.pi ** 2
    deg = N - 2
    base = [sp.pi] + [sp.Integer(0)] * deg
    for m in range(3, deg + 1, 2):
        base[m] = c_m(m)
    power = [sp.Integer(1)] + [sp.Integer(0)] * deg
    for _ in range(N):
        new = [sp.Integer(0)] * (deg + 1)
        for i, a in enumerate(power):
            if a != 0:
                for j in range(deg + 1 - i):
                    if base[j] != 0:
                        new[i + j] += a * base[j]
        power = [sp.expand(x) for x in new]
    return sp.expand(sp.Rational(2, N) * power[deg])


def as_text(expr):
    s = sp.sstr(sp.expand(expr))
    for m in Z:
        s = s.replace(f"zeta{m}", f"ζ({m})")
    return s.replace("**", "^").replace("*", "·").replace("pi", "π")


def main():
    mp.mp.dps = 60
    phase = lambda k: mp.im(mp.loggamma(1 + 1j * k) - mp.loggamma(mp.mpf(1) / 2 + 1j * k))  # noqa: E731
    for m in range(3, 14, 2):
        closed = -((-1) ** ((m + 1) // 2) * (2 ** m - 2) * mp.zeta(m) / m)
        if abs(closed - mp.diff(phase, 0, m) / mp.factorial(m)) > mp.mpf("1e-30"):
            raise ValueError(f"phase coefficient mismatch at m={m}")
    C = {N: coefficient(N) for N in range(2, NMAX + 1)}
    published = {5: 4 * sp.pi ** 4 * Z[3], 7: -12 * sp.pi ** 6 * Z[5], 8: 28 * sp.pi ** 6 * Z[3] ** 2, 9: 36 * sp.pi ** 8 * Z[7],
                 10: -216 * sp.pi ** 8 * Z[3] * Z[5], 11: 240 * Z[3] ** 3 * sp.pi ** 8 - sp.Rational(340, 3) * Z[9] * sp.pi ** 10,
                 12: (792 * Z[3] * Z[7] + 396 * Z[5] ** 2) * sp.pi ** 10}
    for N, v in published.items():
        if sp.expand(C[N] - v) != 0:
            raise ValueError(f"coefficient {N} disagrees with the drafts")
    vals = {Z[m]: sp.Float(mp.nstr(mp.zeta(m), 55), 55) for m in Z}
    Cn = {N: mp.mpf(str(sp.N(C[N].subs(vals), 55))) for N in C}
    rows = []
    for W in (mp.mpf(30), mp.mpf(100)):
        R = W - 2 * mp.log(2)
        q = mp.findroot(lambda k: k * R + phase(k) - mp.pi, mp.pi / W)
        partial = mp.mpf(0)
        for N in range(2, NMAX + 1):
            partial += Cn[N] / W ** N
            bound = mp.mpf("0.1936") * (mp.mpf("8.5") / W) ** (N + 1) / (1 - mp.mpf("8.5") / W)
            rows.append((mp.nstr(W, 4), N, mp.nstr(q * q - partial, 6), mp.nstr(bound, 4)))
            if abs(q * q - partial) > bound:
                raise ValueError(f"truncation bound violated at W={W}, N={N}")
    with (HERE / "exact-root-partial-sums.csv").open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(("W", "through_N", "exact_minus_partial_sum", "explicit_bound"))
        w.writerows(rows)
    with (HERE / "coefficients-w2-w14.md").open("w", encoding="utf-8", newline="\n") as fh:
        print("| $N$ | $C_N$ (coefficient of $W^{-N}$ in $\\lambda_1-1/4$) |", "| ---: | --- |", sep="\n", file=fh)
        for N in range(2, 15):
            print(f"| {N} | {as_text(C[N])} |", file=fh)
    M = mp.pi + mp.zeta(3) * (mp.atanh(mp.mpf("0.88")) - mp.mpf("0.88"))
    print(f"PASS: phase coefficients, drafts' C5..C12 reproduced, partial sums within the explicit bound. M(0.44) <= {mp.nstr(M, 8)}, W0 = {mp.nstr(M / mp.mpf('0.44'), 8)}")


if __name__ == "__main__":
    main()
