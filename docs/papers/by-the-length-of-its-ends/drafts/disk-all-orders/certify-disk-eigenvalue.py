"""Certified first Dirichlet eigenvalue of the hyperbolic disk (n = 2), from the all-order series, with no solver.

Exact root condition (conical function P_{-1/2+ik}(cosh R), two-term large-argument connection formula):
    k R + delta(k) + eps(k, R) = pi,   eps = k log(1 + e^{-2R}) + arg 2F1(1/4 - ik/2, 3/4 - ik/2; 1 - ik; sech^2 R),
for the first root k_1, lambda_1 = 1/4 + k_1^2. Chain of bounds (W = R + 2 log 2 > 8.5):
  |eps| <= E := k_up e^{-2R} + (pi/2) |a||b| x/(1-x),  x = sech^2 R, |a| = sqrt(1/16 + k^2/4), |b| = sqrt(9/16 + k^2/4)
            (all hypergeometric coefficients are at most |ab| because |a|, |b| < 1 and |c + i| >= 1 + i);
  k_1, q in (0, k_up], k_up = (pi + G + E)/W, G = zeta(3)(artanh(0.88) - 0.88) >= sup_{|u|<=0.44} |g(u)|;
  |k_1 - q| <= eta := E / (W - P),  P = 2 zeta(3) (2 k_up)^2 / (1 - (2 k_up)^2) >= sup_{[0,k_up]} |g'|;
  |q^2 - sum_{j<=N} C_j W^{-j}| <= T_N := 0.1936 (8.5/W)^{N+1} / (1 - 8.5/W)    (Rouche on |u| = 0.44, Cauchy);
  hence |lambda_1 - 1/4 - sum_{j<=N} C_j W^{-j}| <= T_N + eta (2 q_up + eta),  q_up = (pi + G)/W.
Interval arithmetic (mpmath.iv) for the bounds; C_j from the coefficient rule in 80-digit arithmetic.
Checks: the exact condition against true zeros of the conical function; the enclosures against those zeros and the
three saved roots. Writes certified-eigenvalues.csv."""
import csv
from pathlib import Path

import mpmath as mp
from mpmath import iv

HERE = Path(__file__).resolve().parent
NTERMS = 80


def coefficients(nmax):
    """C_N = (2/N)[u^{N-2}](pi + g(u))^N, g = sum_{m odd>=3} c_m u^m, c_m = (-1)^((m+1)/2)(2^m-2)zeta(m)/m."""
    deg = nmax
    g = [mp.mpf(0)] * (deg + 1)
    g[0] = mp.pi
    for m in range(3, deg + 1, 2):
        g[m] = (-1) ** ((m + 1) // 2) * (2 ** m - 2) * mp.zeta(m) / m
    C = {2: mp.pi ** 2}
    power = [mp.mpf(1)] + [mp.mpf(0)] * deg
    for N in range(1, nmax + 1):
        new = [mp.mpf(0)] * (deg + 1)
        for i, a in enumerate(power):
            if a:
                for j in range(deg + 1 - i):
                    if g[j]:
                        new[i + j] += a * g[j]
        power = new
        if N >= 3:
            C[N] = 2 * power[N - 2] / N
    return C


def delta(k):
    return mp.im(mp.loggamma(1 + 1j * k) - mp.loggamma(mp.mpf(1) / 2 + 1j * k))


def eps_exact(k, R):
    x = 1 / mp.cosh(R) ** 2
    F = mp.hyp2f1(mp.mpf(1) / 4 - 1j * k / 2, mp.mpf(3) / 4 - 1j * k / 2, 1 - 1j * k, x)
    return k * mp.log(1 + mp.exp(-2 * R)) + mp.arg(F)


def true_first_zero(R):
    f = lambda k: mp.re(mp.legenp(-mp.mpf(1) / 2 + 1j * k, 0, mp.cosh(R), type=3))  # noqa: E731
    step = mp.mpf(1) / 4000
    a, fa = step, f(step)
    while True:
        b = a + step
        fb = f(b)
        if mp.sign(fb) != mp.sign(fa):
            return mp.findroot(f, (a, b), solver="anderson")
        a, fa = b, fb


def certify(R, C, N):
    iv.dps = 50
    R_ = iv.mpf(R)
    W = R_ + 2 * iv.log(2)
    assert W.a > 8.5
    z3 = iv.mpf(mp.zeta(3))
    G = z3 * (iv.log((1 + iv.mpf("0.88")) / (1 - iv.mpf("0.88"))) / 2 - iv.mpf("0.88"))
    x = 4 / (iv.exp(R_) + iv.exp(-R_)) ** 2
    k_up = (iv.pi + G + 1) / W                          # first pass with E <= 1, then tighten
    for _ in range(3):
        a_ = iv.sqrt(iv.mpf(1) / 16 + k_up ** 2 / 4)
        b_ = iv.sqrt(iv.mpf(9) / 16 + k_up ** 2 / 4)
        assert b_.b < 1
        E = k_up * iv.exp(-2 * R_) + iv.pi / 2 * a_ * b_ * x / (1 - x)
        assert (a_ * b_ * x / (1 - x)).b < 1
        k_up = (iv.pi + G + E) / W
    assert k_up.b < 0.44
    P = 2 * z3 * (2 * k_up) ** 2 / (1 - (2 * k_up) ** 2)
    eta = E / (W - P)
    q_up = (iv.pi + G) / W
    T = iv.mpf("0.1936") * (iv.mpf("8.5") / W) ** (N + 1) / (1 - iv.mpf("8.5") / W)
    bound = T + eta * (2 * q_up + eta)
    Wm = mp.mpf(R) + 2 * mp.log(2)
    S = sum(C[j] / Wm ** j for j in range(2, N + 1))
    return mp.mpf(1) / 4 + S, mp.mpf(bound.b) * (1 + mp.mpf("1e-30")) + mp.mpf("1e-55"), mp.mpf(E.b), mp.mpf(T.b)


def main():
    mp.mp.dps = 80
    C = coefficients(NTERMS)
    rows = []
    # 1. the exact condition reproduces true zeros of the conical function
    for R in (2, 4, 8, 15):
        kz = true_first_zero(mp.mpf(R))
        kc = mp.findroot(lambda k: k * R + delta(k) + eps_exact(k, R) - mp.pi, kz)
        assert abs(kz - kc) < mp.mpf("1e-40"), (R, kz - kc)
    # 2. certified enclosures; compare with true zeros and the three saved roots
    saved = {40: mp.mpf("462.025231368901921629824"), 80: mp.mpf("466.638315627052277775514"),
             160: mp.mpf("467.915519645912072971356")}
    for R in (8, 10, 15, 20, 40, 80, 160):
        lam, b, E, T = certify(R, C, NTERMS)
        W = mp.mpf(R) + 2 * mp.log(2)
        if R in saved:
            ref = mp.mpf(1) / 4 + mp.pi ** 2 / W ** 2 + saved[R] / W ** 5
            ref_tol = mp.mpf("5e-22") / W ** 5          # the saved S values carry 21 decimal places
            src = "saved root (21 decimals in S)"
        else:
            kz = true_first_zero(mp.mpf(R))
            ref = mp.mpf(1) / 4 + kz ** 2
            ref_tol = mp.mpf("1e-60")
            src = "conical zero"
        inside = abs(lam - ref) <= b + ref_tol
        assert inside, (R, lam - ref, b)
        rows.append(dict(R=R, terms=NTERMS, lambda1_from_series=mp.nstr(lam, 30), certified_half_width=mp.nstr(b, 4),
                         wall_term_bound=mp.nstr(E, 4), truncation_bound=mp.nstr(T, 4), reference=src,
                         reference_minus_series=mp.nstr(ref - lam, 4), reference_precision=mp.nstr(ref_tol, 3)))
        print(rows[-1], flush=True)
    with (HERE / "certified-eigenvalues.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("PASS: exact condition matches conical zeros; every reference lies inside its certified enclosure.")


if __name__ == "__main__":
    main()
