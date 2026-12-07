"""Certified first Dirichlet eigenvalue of geodesic balls in H^n, n = 2..10, from the all-order series, with no solver.

alpha = (n-1)/2, lambda_1 = alpha^2 + k_1^2. Radial eigenfunction phi_k(r) = 2F1((alpha+ik)/2, (alpha-ik)/2; alpha+1/2; -sinh^2 r).
The two-term connection formula (DLMF 15.8.2) and Legendre duplication give, for real k > 0,
    phi_k(R) = 2 |A(k)| (sinh R)^(-alpha) |F| cos(psi),   psi = Theta(k) - pi/2,
    Theta(k) = k R + delta_alpha(k) + eps(k, R),
    eps = k log(1 - e^{-2R}) + arg 2F1((alpha-ik)/2, (1-alpha-ik)/2; 1-ik; -csch^2 R).
So the zeros of phi_k(R) in k are Theta(k) in pi Z (the zero at Theta = 0 is k = 0, where the two terms merge).
Chain of bounds (all evaluated in interval arithmetic):
 * phase: g(u) = l u - delta(u) = sum_{m odd >= 3} c_m u^m, c_m = (-1)^((m+1)/2) (zeta(m,alpha) - zeta(m,1)) / m.
   n = 2: |c_m| <= 2^m zeta(3)/m, radius r = 0.44; n >= 3: |c_m| <= zeta(3)/m, radius r = 0.88.
   G = sup_{|u|=r} |g|, Pf(u) >= sup_{[0,u]} |g'|. Rouche + Cauchy: unique analytic phase root q(t) for |t| < 1/W0,
   W0 = (pi + G)/r, and |q^2 - sum_{j<=N} C_j W^-j| <= r^2 (W0/W)^(N+1) / (1 - W0/W).
 * wall: for |kappa| <= K = 0.9 the hypergeometric series is bounded termwise (|c + m| >= (m+1)(1-K)), giving
   |log F| <= L. For real k, F(-k) = conj F(k), so arg F(k) = h(k) with h(kappa) = (log F(kappa) - log F(-kappa))/(2i),
   analytic, odd, h(0) = 0, |h| <= L on |kappa| = K; Schwarz gives |arg F(k)| <= L k / K. Hence |eps(k)| <= k E1 on [0, K].
 * first branch: Rayleigh quotient of the conjugated radial operator -u'' + (alpha(alpha-1)/sinh^2 r) u with a sine on
   [r0, R] gives k_1 <= k_ray. On (0, k_ray], Theta(k) >= k (W - Pf(k_ray) - E1) > 0 and Theta(k_1) < 2 pi, so
   Theta(k_1) = pi: the first eigenvalue is the root of the exact condition on the first branch.
 * eigenvalue: |k_1 - q| <= eta = k_up E1 / (W - Pf(k_up)), so
   |lambda_1 - alpha^2 - sum_{j<=N} C_j W^-j| <= r^2 (W0/W)^(N+1)/(1 - W0/W) + eta (2 q_up + eta).
Checks: the exact condition against first zeros of phi found by sign change (n = 2..10); H^3 eps = 0 identically;
every enclosure against the directly computed first zero. Writes certified-all-dimensions.csv and
coefficients-n4-n6.md."""
import csv
from pathlib import Path

import mpmath as mp
import sympy as sp
from mpmath import iv

HERE = Path(__file__).resolve().parent
NTERMS = 80
DIMS = range(2, 11)


def phase_coeffs(alpha, deg):
    c = [mp.mpf(0)] * (deg + 1)
    for m in range(3, deg + 1, 2):
        c[m] = (-1) ** ((m + 1) // 2) * (mp.zeta(m, alpha) - mp.zeta(m, 1)) / m
    return c


def series_coeffs(alpha, nmax):
    g = phase_coeffs(alpha, nmax)
    g[0] = mp.pi
    C, power = {}, [mp.mpf(1)] + [mp.mpf(0)] * nmax
    for N in range(1, nmax + 1):
        new = [mp.mpf(0)] * (nmax + 1)
        for i, a in enumerate(power):
            if a:
                for j in range(nmax + 1 - i):
                    if g[j]:
                        new[i + j] += a * g[j]
        power = new
        if N >= 2:
            C[N] = 2 * power[N - 2] / N
    return C


def delta(alpha, k):
    return mp.im(mp.loggamma(1 + 1j * k) - mp.loggamma(alpha + 1j * k))


def eps(alpha, k, R):
    F = mp.hyp2f1((alpha - 1j * k) / 2, (1 - alpha - 1j * k) / 2, 1 - 1j * k, -1 / mp.sinh(R) ** 2)
    return k * mp.log(1 - mp.exp(-2 * R)) + mp.arg(F)


def phi(alpha, k, R):
    return mp.re(mp.hyp2f1((alpha + 1j * k) / 2, (alpha - 1j * k) / 2, alpha + mp.mpf(1) / 2, -mp.sinh(R) ** 2))


def first_zero(alpha, R):
    with mp.workdps(110):                       # -sinh^2 R is huge: the direct sum cancels ~R/2.3 digits
        return +_first_zero(alpha, R)


def _first_zero(alpha, R):
    step = mp.pi / (12 * R)
    a, fa = step / 4, phi(alpha, step / 4, R)
    while True:
        b = a + step
        fb = phi(alpha, b, R)
        if mp.sign(fb) != mp.sign(fa):
            return mp.findroot(lambda k: phi(alpha, k, R), (a, b), solver="anderson")
        a, fa = b, fb


def pad(x):
    x = mp.mpf(x)
    return iv.mpf([x - mp.mpf("1e-45") * (1 + abs(x)), x + mp.mpf("1e-45") * (1 + abs(x))])


def certify(n, R):
    """Return (half-width bound, k_up) or None if the chain does not close at this R."""
    iv.dps = 50
    alpha = mp.mpf(n - 1) / 2
    ell = mp.digamma(1) - mp.digamma(alpha)
    R_, W = iv.mpf(R), iv.mpf(R) + pad(ell)
    z3 = pad(mp.zeta(3))
    artanh = lambda y: iv.log((1 + y) / (1 - y)) / 2  # noqa: E731
    if n == 2:
        r = iv.mpf("0.44")
        G = z3 * (artanh(2 * r) - 2 * r)
        Pf = lambda u: 2 * z3 * (2 * u) ** 2 / (1 - (2 * u) ** 2)  # noqa: E731
    else:
        r = iv.mpf("0.88")
        G = z3 * (artanh(r) - r)
        Pf = lambda u: z3 * u ** 2 / (1 - u ** 2)  # noqa: E731
    W0 = (iv.pi + G) / r
    if not W.a > W0.b:
        return None
    # wall term, linear in k on [0, K]
    K = iv.mpf("0.9")
    x = 4 / (iv.exp(R_) - iv.exp(-R_)) ** 2
    A_ = max(mp.mpf(1), (alpha + mp.mpf("0.9")) / 2)
    B_ = max(mp.mpf(1), (abs(1 - alpha) + mp.mpf("0.9")) / 2)
    ab = (iv.mpf(alpha) + K) / 2 * ((iv.mpf(abs(1 - alpha)) + K) / 2)
    ratio = iv.mpf(A_) * iv.mpf(B_) * x / (1 - K)
    if not ratio.b < 1:
        return None
    s = ab * x / (1 - K) / (1 - ratio)
    if not s.b < mp.mpf("0.5"):
        return None
    L = s / (1 - s)
    e2 = iv.exp(-2 * R_)
    E1 = e2 / (1 - e2) + L / K
    # Rayleigh a-priori bound, best r0 on a grid
    V = alpha * (alpha - 1)
    Vi = iv.mpf(V)
    best = None
    for i in range(0, 100):
        r0 = iv.mpf(mp.mpf(R) * i / 100)
        if V > 0 and i == 0:
            continue
        kr2 = iv.pi ** 2 / (R_ - r0) ** 2 + (4 * Vi / (iv.exp(r0) - iv.exp(-r0)) ** 2 if V > 0 else 0)
        if best is None or kr2.b < best.b:
            best = kr2
    k_ray = iv.sqrt(best)
    if not (k_ray.b < r.a and k_ray.b < K.a):
        return None
    if not (W - Pf(k_ray) - E1).a > 0:
        return None
    if not (W * k_ray + k_ray * (Pf(k_ray) + E1)).b < 2 * iv.pi.a:
        return None
    k_up = (iv.pi + G + k_ray * E1) / W                # |g| <= G on [0, k_ray], k_ray < r
    for _ in range(4):                                   # tighten: |g(k)| <= k Pf(k)
        tight = (iv.pi + k_up * Pf(k_up) + k_ray * E1) / W
        if tight.b < k_up.b:
            k_up = tight
    if not (k_up.b < r.a and (W - Pf(k_up)).a > 0):
        return None
    eta = k_up * E1 / (W - Pf(k_up))
    assert eta.a > 0
    q_up = (iv.pi + G) / W
    T = r ** 2 * (W0 / W) ** (NTERMS + 1) / (1 - W0 / W)
    bound = T + eta * (2 * q_up + eta)
    return mp.mpf(bound.b), mp.mpf(T.b), mp.mpf((eta * (2 * q_up + eta)).b)


def closed_forms():
    """Symbolic C_N through W^-11 for n = 4 (alpha = 3/2) and n = 6 (alpha = 5/2)."""
    out = []
    Z = {m: sp.Symbol(f"zeta{m}") for m in range(3, 10, 2)}
    for n, p in ((4, 1), (6, 2)):
        u = sp.Symbol("u")
        g = sp.pi
        for m in range(3, 10, 2):
            hz = (2 ** m - 1) * Z[m] - 2 ** m * sum(sp.Rational(1, (2 * j + 1) ** m) for j in range(p))
            g += sp.Integer(-1) ** ((m + 1) // 2) * (hz - Z[m]) / m * u ** m
        rows = []
        for N in range(2, 12):
            c = sp.Rational(2, N) * sp.expand(sp.series(g ** N, u, 0, N - 1).removeO()).coeff(u, N - 2)
            s = sp.sstr(sp.factor_terms(sp.expand(c)))
            for m in Z:
                s = s.replace(f"zeta{m}", f"ζ({m})")
            rows.append((N, s.replace("**", "^").replace("*", "·").replace("pi", "π")))
        out.append((n, rows))
    return out


def main():
    mp.mp.dps = 60
    rows = []
    for n in DIMS:
        alpha = mp.mpf(n - 1) / 2
        # exact condition vs direct first zeros
        for R in (3, 6, 10):
            kz = first_zero(alpha, mp.mpf(R))
            kc = mp.findroot(lambda k: k * R + delta(alpha, k) + eps(alpha, k, R) - mp.pi, kz)
            assert abs(kz - kc) < mp.mpf("1e-45"), (n, R, kz - kc)
        if n == 3:
            for k in (mp.mpf("0.3"), mp.mpf("1.7")):
                assert abs(eps(alpha, k, mp.mpf(4))) < mp.mpf("1e-50")
        C = series_coeffs(alpha, NTERMS)
        ell = mp.digamma(1) - mp.digamma(alpha)
        Rmin = next(R for R in [mp.mpf(i) / 4 for i in range(8, 200)] if certify(n, R) is not None)
        for R in sorted({Rmin, mp.mpf(8), mp.mpf(10), mp.mpf(15), mp.mpf(20), mp.mpf(40)}):
            if R < Rmin:
                continue
            bound, T, wall = certify(n, R)
            W = R + ell
            lam = alpha ** 2 + sum(C[j] / W ** j for j in range(2, NTERMS + 1))
            kz = first_zero(alpha, R)
            ref = alpha ** 2 + kz ** 2
            assert abs(ref - lam) <= bound, (n, R, ref - lam, bound)
            rows.append(dict(n=n, R=mp.nstr(R, 4), W=mp.nstr(W, 8), lambda1_from_series=mp.nstr(lam, 25),
                             certified_half_width=mp.nstr(bound, 3), truncation_part=mp.nstr(T, 3), wall_part=mp.nstr(wall, 3),
                             direct_zero_minus_series=mp.nstr(ref - lam, 3), first_certified_R=mp.nstr(Rmin, 4)))
            print(rows[-1], flush=True)
    with (HERE / "certified-all-dimensions.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with (HERE / "coefficients-n4-n6.md").open("w", encoding="utf-8", newline="\n") as fh:
        for n, cf in closed_forms():
            print(f"\n**n = {n}.**\n\n| $N$ | $C_N$ |\n| ---: | --- |", file=fh)
            for N, s in cf:
                print(f"| {N} | {s} |", file=fh)
    print("PASS: exact condition matches direct zeros in n = 2..10; H^3 wall term vanishes; all enclosures hold.")


if __name__ == "__main__":
    main()
