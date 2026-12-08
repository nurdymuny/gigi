"""Checks for the three expansions added after review, and the corrected constants.

1. Explicit first wall term. Expanding the hypergeometric factor to first order in csch^2 R gives
   eps ~ alpha(alpha-1) k e^{-2R} / (1 + k^2), hence lambda_1 - alpha^2 - q^2 ~ -2 pi^2 alpha(alpha-1) e^{-2R} / W^3.
   Compared with the exact difference (direct zero minus the phase root q, 110 digits) for n = 2, 4, 6 at R = 10, 20.
2. Every radial eigenvalue. The j-th radial Dirichlet eigenvalue is alpha^2 + q_j^2 with q_j = t (j pi + g(q_j)), so
   C_N^{(j)} = (2/N)[u^{N-2}](j pi + g)^N. Compared with the j-th zero (j = 2, 3) at R = 20, 40.
3. The dimension shift and the fundamental gap. An eigenfunction of angular degree l in H^n is sinh^l(r) times a
   radial eigenfunction in H^{n+2l} (with the spherical harmonic), and lambda = lambda_rad^{(n+2l)} - l(l+n-1).
   Checked by shooting the degree-l radial ODE in H^n directly. Then lambda_2 - lambda_1 = q(alpha+1)^2 - q(alpha)^2,
   each at its own W, with leading term 4 pi^2/((n-1) R^3); compared with direct zeros.
4. Constants: G = zeta(3)(artanh 0.88 - 0.88) and the resulting W0 = (pi + G)/r.
Writes review-expansions.json."""
import json
from pathlib import Path

import mpmath as mp

HERE = Path(__file__).resolve().parent
mp.mp.dps = 60


def g_coeffs(alpha, deg):
    c = [mp.mpf(0)] * (deg + 1)
    for m in range(3, deg + 1, 2):
        c[m] = (-1) ** ((m + 1) // 2) * (mp.zeta(m, alpha) - mp.zeta(m, 1)) / m
    return c


def series(alpha, j, W, nmax=70):
    """sum_N C_N^{(j)} W^-N with C_N^{(j)} = (2/N)[u^{N-2}](j pi + g)^N."""
    base = g_coeffs(alpha, nmax)
    base[0] = j * mp.pi
    power, total = [mp.mpf(1)] + [mp.mpf(0)] * nmax, mp.mpf(0)
    for N in range(1, nmax + 1):
        new = [mp.mpf(0)] * (nmax + 1)
        for i, a in enumerate(power):
            if a:
                for m in range(nmax + 1 - i):
                    if base[m]:
                        new[i + m] += a * base[m]
        power = new
        if N >= 2:
            total += 2 * power[N - 2] / N / W ** N
    return total


def phase_root(alpha, j, W):
    ell = mp.digamma(1) - mp.digamma(alpha)
    return mp.findroot(lambda k: W * k - ell * k + mp.im(mp.loggamma(1 + 1j * k) - mp.loggamma(alpha + 1j * k)) - j * mp.pi,
                       j * mp.pi / W)


def zeros(alpha, R, count):
    """First `count` positive zeros in k of phi_k(R) = 2F1((a+ik)/2,(a-ik)/2;a+1/2;-sinh^2 R), at 110 digits."""
    with mp.workdps(110):
        phi = lambda k: mp.re(mp.hyp2f1((alpha + 1j * k) / 2, (alpha - 1j * k) / 2, alpha + mp.mpf(1) / 2, -mp.sinh(R) ** 2))  # noqa: E731
        out, step = [], mp.pi / (16 * R)
        a, fa = step / 4, phi(step / 4)
        while len(out) < count:
            b = a + step
            fb = phi(b)
            if mp.sign(fb) != mp.sign(fa):
                out.append(+mp.findroot(phi, (a, b), solver="anderson"))
            a, fa = b, fb
        return out


def shoot_degree_l(n, l, R):
    """First Dirichlet eigenvalue of f'' + (n-1) coth r f' - l(l+n-2)/sinh^2 r f + lam f = 0 on (0, R), f ~ r^l,
    by shooting with mpmath's Taylor ODE solver from a small r0 with the regular series start."""
    def endval(lam):
        r0 = mp.mpf("1e-3")
        f0, df0 = r0 ** l, l * r0 ** (l - 1)
        sol = mp.odefun(lambda r, y: [y[1], -(n - 1) * mp.coth(r) * y[1] + (l * (l + n - 2) / mp.sinh(r) ** 2 - lam) * y[0]],
                        r0, [f0, df0])
        return sol(R)[0]
    return endval


def main():
    out = {}
    # 4. constants
    G = mp.zeta(3) * (mp.atanh(mp.mpf("0.88")) - mp.mpf("0.88"))
    out["G"] = mp.nstr(G, 10)
    out["W0_disk"] = mp.nstr((mp.pi + G) / mp.mpf("0.44"), 10)
    out["W0_n_ge_3"] = mp.nstr((mp.pi + G) / mp.mpf("0.88"), 10)
    # 1. first wall term
    rows = []
    for n in (2, 4, 6):
        a = mp.mpf(n - 1) / 2
        for R in (10, 20):
            R = mp.mpf(R)
            W = R + mp.digamma(1) - mp.digamma(a)
            k1 = zeros(a, R, 1)[0]
            q = phase_root(a, 1, W)
            actual = k1 ** 2 - q ** 2
            pred = -2 * mp.pi ** 2 * a * (a - 1) * mp.exp(-2 * R) / W ** 3
            rows.append(dict(n=n, R=int(R), actual=mp.nstr(actual, 4), predicted=mp.nstr(pred, 4),
                             rel_err=mp.nstr(abs(pred / actual - 1), 3)))
    out["first_wall_term"] = rows
    # 2. j-th radial eigenvalue
    rows = []
    for n in (2, 4):
        a = mp.mpf(n - 1) / 2
        for R in (20, 40):
            R = mp.mpf(R)
            W = R + mp.digamma(1) - mp.digamma(a)
            zs = zeros(a, R, 3)
            for j in (2, 3):
                rows.append(dict(n=n, R=int(R), j=j, direct_minus_series=mp.nstr(zs[j - 1] ** 2 - series(a, j, W), 3)))
    out["jth_radial"] = rows
    # 3. dimension shift (direct shooting) and the gap
    rows = []
    for n, l, R in ((2, 1, 5), (3, 1, 5), (2, 2, 6)):
        a, a2 = mp.mpf(n - 1) / 2, mp.mpf(n + 2 * l - 1) / 2
        k = zeros(a2, mp.mpf(R), 1)[0]
        lam_shift = a2 ** 2 + k ** 2 - l * (l + n - 1)
        with mp.workdps(30):
            ev = shoot_degree_l(n, l, mp.mpf(R))
            lam_shoot = mp.findroot(ev, (lam_shift - mp.mpf("1e-3"), lam_shift + mp.mpf("1e-3")), solver="anderson")
        rows.append(dict(n=n, l=l, R=R, via_shift=mp.nstr(lam_shift, 20), shooting=mp.nstr(lam_shoot, 20),
                         diff=mp.nstr(lam_shift - lam_shoot, 3)))
    out["dimension_shift"] = rows
    rows = []
    for n in (2, 3, 4):
        a = mp.mpf(n - 1) / 2
        for R in (20, 40):
            R = mp.mpf(R)
            W, W1 = R + mp.digamma(1) - mp.digamma(a), R + mp.digamma(1) - mp.digamma(a + 1)
            direct = zeros(a + 1, R, 1)[0] ** 2 - zeros(a, R, 1)[0] ** 2
            ser = series(a + 1, 1, W1) - series(a, 1, W)
            lead = 4 * mp.pi ** 2 / ((n - 1) * R ** 3)
            rows.append(dict(n=n, R=int(R), gap_direct=mp.nstr(direct, 15), series_minus_direct=mp.nstr(ser - direct, 3),
                             leading_4pi2_over_n1R3=mp.nstr(lead, 6)))
    out["gap"] = rows
    (HERE / "review-expansions.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
