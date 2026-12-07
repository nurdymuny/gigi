"""Numerical receipts for each step of the connection-formula derivation in all-order-disk-review-draft.md.

1. phi(r) = 2F1(a, b; c; -sinh^2 r), a = (alpha+ik)/2, b = (alpha-ik)/2, c = alpha + 1/2, solves the radial equation
   phi'' + 2 alpha coth(r) phi' + (alpha^2 + k^2) phi = 0, with phi(0) = 1.
2. Large-argument connection (DLMF 15.8.2): phi = T + conj(T), with
   T = Gamma(c) Gamma(a-b) / (Gamma(a) Gamma(c-b)) (sinh R)^(-2b) 2F1(b, b-c+1; b-a+1; -csch^2 R).
3. Duplication: Gamma(a) Gamma(c-b) = 2^(1-alpha-ik) sqrt(pi) Gamma(alpha+ik), so
   arg T = Theta - pi/2 with Theta = k R + delta_alpha(k) + eps, and phi_k(R) = 2 |T| sin(Theta).
4. H^3 quadratic transformation: eps_1 = 0.
Each step is checked to 1e-40 at several (n, k, R); Theta is taken as the continuous branch from k = 0."""
import mpmath as mp

mp.mp.dps = 80


def delta(alpha, k):
    return mp.im(mp.loggamma(1 + 1j * k) - mp.loggamma(alpha + 1j * k))


def eps(alpha, k, R):
    F = mp.hyp2f1((alpha - 1j * k) / 2, (1 - alpha - 1j * k) / 2, 1 - 1j * k, -1 / mp.sinh(R) ** 2)
    return k * mp.log(1 - mp.exp(-2 * R)) + mp.arg(F)


def main():
    worst = 0
    for n in (2, 3, 4, 5, 6, 9):
        alpha = mp.mpf(n - 1) / 2
        for k in (mp.mpf("0.2"), mp.mpf("0.9"), mp.mpf("2.3")):
            a, b, c = (alpha + 1j * k) / 2, (alpha - 1j * k) / 2, alpha + mp.mpf(1) / 2
            ph = lambda r: mp.re(mp.hyp2f1(a, b, c, -mp.sinh(r) ** 2))  # noqa: E731
            for r in (mp.mpf("0.7"), mp.mpf("2.5")):
                res = mp.diff(ph, r, 2) + 2 * alpha * mp.coth(r) * mp.diff(ph, r) + (alpha ** 2 + k ** 2) * ph(r)
                worst = max(worst, abs(res))                                   # step 1
            for R in (mp.mpf(3), mp.mpf(7)):
                T = (mp.gamma(c) * mp.gamma(a - b) / (mp.gamma(a) * mp.gamma(c - b)) * mp.sinh(R) ** (-2 * b)
                     * mp.hyp2f1(b, b - c + 1, b - a + 1, -1 / mp.sinh(R) ** 2))
                worst = max(worst, abs(ph(R) - 2 * mp.re(T)))                 # step 2
                dup = mp.gamma(a) * mp.gamma(c - b) - 2 ** (1 - alpha - 1j * k) * mp.sqrt(mp.pi) * mp.gamma(alpha + 1j * k)
                worst = max(worst, abs(dup))                                   # step 3a
                Theta = k * R + delta(alpha, k) + eps(alpha, k, R)
                worst = max(worst, abs(mp.exp(1j * mp.arg(T)) - mp.exp(1j * (Theta - mp.pi / 2))))  # step 3b (mod 2 pi)
                worst = max(worst, abs(ph(R) - 2 * abs(T) * mp.sin(Theta)))   # step 3c
                if n == 3:
                    worst = max(worst, abs(eps(alpha, k, R)))                  # step 4
    assert worst < mp.mpf("1e-40"), worst
    print(f"PASS: radial equation, connection formula, duplication, phi = 2|T| sin(Theta), H^3 eps = 0; worst {mp.nstr(worst, 3)}")


if __name__ == "__main__":
    main()
