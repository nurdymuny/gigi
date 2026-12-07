"""P0.6 certificate: each one-loop zero of E_alpha(t) in the holonomy paper's brackets is unique and simple.

I enclose E_alpha'(t) over each whole bracket and show it has one sign. Then E_alpha is strictly monotone there, so
the zero is unique and simple. As in the holonomy paper (T = 1/20000, J = 1800),
  2 Gamma(-1/2) E_alpha(t) = S(t) + R_high(t) + R_small(t),
  S(t)       = 6/sqrt(T) + sum_{j<=J} w(j) sum_{lambda in j} f(lambda(t)),   f(x) = x Gamma(-1/2, T x^2),
  R_high     = the same sum over j > J,
  R_small    = int_0^T tau^{-3/2} (D_alpha(tau) + 3) dtau   (the deck-transformation side).
Three parts:
  (1) S'(t) on the bracket: a Taylor expansion at the midpoint, order 4, computed with arb_series (cancellation kept),
      plus the fifth coefficient enclosed over the whole bracket.
  (2) |R_high'| <= sum_{j>J} 6(j+1) * 2(j+1) * 2 sqrt(pi) e^{-T j^2/3} (5j+6), since f'(x) = -2 sqrt(pi) erfc(sqrt(T) x).
  (3) |R_small'|: Duhamel plus finite propagation speed. With a C^6 cutoff equal to 1 on |s| <= a = 1/5 and 0 on
      |s| >= b = 43/200, the near parts' kernels have support at most 2b = 0.43, below the deck displacement
      min(1, sqrt t) pi/5 >= 0.4363 on the brackets. The far parts are bounded by Phi(tau) = ||(1-d^2)^3[(1-eta) f_tau]||_1.
      The t-derivative of each Laplacian has the form bound |<u, P u>| <= C_P <u, (1+K) u>.
Writes p06_cert.json beside this script.
"""
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

import sympy as sp
from flint import arb, arb_series, ctx, fmpq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs/papers/berger-poincare"))
sys.path.insert(0, str(HERE))
import certify_brackets as CB  # noqa: E402  (exact character weights; the published bracket certificate)
import berger_geom as BG  # noqa: E402

ctx.prec = 160
J = 1800
T = arb(fmpq(1, 20000))
BRACKETS = [("0.48220", "0.48222"), ("2.11166", "2.11168")]
A_CUT, B_CUT = Fraction(1, 5), Fraction(43, 200)


def q(x):
    x = Fraction(x)
    return arb(fmpq(x.numerator, x.denominator))


# ---------------------------------------------------------------- (1) S'(t) by Taylor models
def S_series(t0, rad, length):
    """Sum_j w(j) sum_lambda f(lambda(t0 + d)) as a series in d. With rad > 0 the expansion point is the ball
    t0 +/- rad, so coefficient k encloses S^(k)/k! over the whole bracket."""
    ctx.cap = length
    w = WA
    t = arb_series([t0 + arb(0, rad) if rad else t0, arb(1)], prec=length)
    root = t.sqrt()
    inv = 1 / root
    sT = T.sqrt()
    two_sqrt_pi = 2 * arb.pi().sqrt()
    an = 4 * (1 / t - 1)

    def f(lam):
        return 2 * (-(T * lam * lam)).exp() / sT - two_sqrt_pi * lam * (sT * lam).erfc()

    total = arb_series([arb(0)], prec=length)
    for j in range(0, J + 1, 2):
        if w[j] == 0:
            continue
        part = (1 if j == 0 else 2) * f(2 * root + j * inv) + 2 * f((j + 2) * inv)
        base = t + j * (j + 2)
        for m in range(j // 2):
            mid = (base + m * m * an).sqrt()
            term = f(mid - root) + f(mid + root)
            part += term if m == 0 else 2 * term
        total += w[j] * part
    return [total.coeffs()[k] if k < len(total.coeffs()) else arb(0) for k in range(length)]


def Sprime_enclosure(lo, hi):
    t0 = (q(lo) + q(hi)) / 2
    h = (q(hi) - q(lo)) / 2
    pt = S_series(t0, 0, 5)                       # c0..c4 at the midpoint
    iv = S_series(t0, h, 6)                       # c5 over the whole bracket
    d = arb(0, h)                                 # delta in [-h, h]
    d2 = d * d                                    # integer powers by multiplication (no exp/log on balls)
    enc = pt[1] + 2 * pt[2] * d + 3 * pt[3] * d2 + 4 * pt[4] * d2 * d + 5 * iv[5] * d2 * d2
    return enc, pt, iv[5]


# ---------------------------------------------------------------- (2) R_high'
def R_high_bound():
    twosp = 2 * arb.pi().sqrt()
    term = lambda j: 12 * arb(j + 1) ** 2 * twosp * (5 * j + 6) * (-T * arb(j) ** 2 / 3).exp()  # noqa: E731
    j0 = J + 1
    first = term(j0)
    # ratio term(j+1)/term(j) <= ((j+2)/(j+1))^2 (5j+11)/(5j+6) e^{-T(2j+1)/3}, decreasing in j for j >= j0
    ratio = (arb(j0 + 2) / (j0 + 1)) ** 2 * arb(5 * j0 + 11) / (5 * j0 + 6) * (-T * (2 * j0 + 1) / 3).exp()
    assert ratio < 1
    return first / (1 - ratio)


# ---------------------------------------------------------------- (3) R_small'
def cutoff_sups():
    """sup over [0,1] of |S^(i)|, i = 1..6, for S(u) = 12012 int_0^u v^6 (1-v)^6 dv, bounded by the sum of
    absolute coefficients."""
    u = sp.symbols('u')
    dS = 12012 * u ** 6 * (1 - u) ** 6
    assert sp.integrate(dS, (u, 0, 1)) == 1
    out = {}
    p = dS
    for i in range(1, 7):
        poly = sp.Poly(sp.expand(p), u)
        out[i] = sum(abs(sp.Rational(cf)) for cf in poly.all_coeffs())
        p = sp.diff(p, u)
    return out


SUPS = None


def Phi_upper(x):
    """Upper bound for ||(1 - d^2)^3 [(1-eta) f_x]||_1, using erfc(y) <= e^{-y^2}:
    int_{|s|>=a} |f_x^(k)| <= (2x)^{-k/2} sqrt(k!) e^{-a^2/(8x)}."""
    a = q(A_CUT)
    width = q(B_CUT - A_CUT)
    sig = {0: arb(1)}
    for i in range(1, 7):
        sig[i] = arb(fmpq(SUPS[i].p, SUPS[i].q)) / width ** i
    I = lambda k: (2 * x) ** (-arb(k) / 2) * arb(math.factorial(k)).sqrt() * (-(a * a) / (8 * x)).exp()  # noqa: E731
    tot = arb(0)
    for n in range(4):
        inner = arb(0)
        for i in range(2 * n + 1):
            inner += math.comb(2 * n, i) * sig[i] * I(2 * n - i)
        tot += math.comb(3, n) * inner
    return tot


def C_P_bounds(lo, hi):
    """Form bounds |<u, dK/dt u>| <= C_P <u, (1+K) u> on the bracket, scalar (p = 0) and 1-forms (p = 1)."""
    t = sp.symbols('t', positive=True)
    tb = arb((q(lo) + q(hi)) / 2, (q(hi) - q(lo)) / 2)
    B = [BG.Gam[0].diff(BG.t) + BG.Gam[0] / (2 * BG.t), BG.Gam[1].diff(BG.t), BG.Gam[2].diff(BG.t)]
    normsB = []
    for Bi in B:
        # antisymmetric 3x3: 2-norm = sqrt(sum of squares of the upper triangle)
        expr = sp.sqrt(sum(sp.simplify(Bi[r, c]) ** 2 for r in range(3) for c in range(r + 1, 3)))
        normsB.append(evalf_arb(expr, tb))
    beta = max_upper(normsB)
    sumB = sum(normsB, arb(0))
    dRic = BG.Ric.diff(BG.t)
    nric = max_upper([abs(evalf_arb(dRic[i, i], tb)) for i in range(3)])
    rmin = min(2 * tb, 4 - 2 * tb)                      # Ric = diag(2t, 4-2t, 4-2t)
    r = arb(max(0.0, -float(rmin.lower())))
    inv_t = 1 / tb
    c1 = inv_t + beta
    cp1 = max_upper([c1, c1 * r + sumB + nric])
    cp0 = arb(float(inv_t.upper()))
    return arb(float(cp0.upper()) * (1 + 1e-15)), arb(float(cp1.upper()) * (1 + 1e-15)), dict(
        B_norms=[str(x) for x in normsB], Ric_dot=str(nric), r=str(r))


def evalf_arb(expr, tb):
    f = sp.lambdify(BG.t, expr, modules=[{"sqrt": lambda z: z.sqrt()}])
    return arb(f(tb))


def max_upper(xs):
    return arb(max(float(abs(x).upper()) for x in xs))


def R_small_bound(lo, hi, cp0, cp1):
    """|R_small'| / |2 Gamma(-1/2)| contribution, before division: bound on |int_0^T tau^{-3/2} d/dt (D+3) dtau|.
    |d/dt Tr(U_g e^{-tau K})| <= C_P Tr_p Phi(tau) [tau (2 + Phi(tau)) + 2 sqrt(2 tau / e)]   (Duhamel),
    |d/dt (D+3)| <= (119/120) * 4 * sum_p (...),  Tr_0 + Tr_1 <= 4 + 36 (zeta(2) + 2 zeta(3) + zeta(4)).
    Phi(tau)/tau is increasing on (0, T], so int_0^T Phi tau^{-1} <= Phi(T), int_0^T Phi tau^{-1/2} <= 2 sqrt(T) Phi(T)."""
    # displacement condition
    # Berger g_t >= min(t,1) g_round and the round deck displacement is >= pi/5, so d >= min(1, sqrt t) pi/5.
    # The bracket's lower end gives the smallest sqrt(t) when t < 1.
    dmin = min(arb(1), q(lo).sqrt()) * arb.pi() / 5
    assert dmin > 2 * q(B_CUT), "near parts would see the deck"
    # monotonicity of Phi(x)/x on (0,T]: each term x^{-k/2-1} e^{-a^2/(8x)} increases for x < a^2/(8(k/2+1)), k <= 6
    assert q(A_CUT) ** 2 / 32 > T
    trace = 4 + 36 * (arb.zeta(arb(2)) + 2 * arb.zeta(arb(3)) + arb.zeta(arb(4)))
    PhiT = Phi_upper(T)
    cp = max(float(cp0.upper()), float(cp1.upper()))
    # integrand tau^{-3/2} * cp * trace * Phi(tau) * [tau (2 + Phi) + 2 sqrt(2 tau/e)]
    bound = cp * trace * (PhiT * (2 + PhiT) * 2 * T.sqrt() + 2 * (2 / arb(1).exp()).sqrt() * PhiT)
    return (arb(119) / 120) * 4 * bound, dict(Phi_T=str(PhiT), trace_bound=str(trace), dmin=str(dmin))


def main():
    global WA, SUPS
    out = {"script": "p06_cert.py", "precision_bits": ctx.prec, "T": "1/20000", "J": J,
           "cutoff": {"a": str(A_CUT), "b": str(B_CUT), "smoothstep": "12012 int_0^u v^6 (1-v)^6 dv (C^6)"}}
    WA, _ = CB.relative_weights(J)
    SUPS = cutoff_sups()
    out["cutoff_sups"] = {i: str(v) for i, v in SUPS.items()}
    gam = 2 * (-arb(1) / 2).gamma()                    # 2 Gamma(-1/2) = -4 sqrt(pi)
    rh = R_high_bound()
    out["R_high_prime_bound"] = str(rh)
    rows = []
    for lo, hi in BRACKETS:
        t0 = time.time()
        cp0, cp1, geo = C_P_bounds(lo, hi)
        rs, info = R_small_bound(lo, hi, cp0, cp1)
        enc, pt, c5 = Sprime_enclosure(lo, hi)
        Eprime = (enc + arb(0, float((rh + rs).upper()))) / gam
        sign = 1 if Eprime > 0 else (-1 if Eprime < 0 else 0)
        row = dict(bracket=[lo, hi], Eprime_enclosure=str(Eprime), sign=sign, unique_simple_zero=sign != 0,
                   Sprime_terms=dict(c1=str(pt[1]), c2=str(pt[2]), c3=str(pt[3]), c4=str(pt[4]), c5_bracket=str(c5)),
                   R_small_prime_bound=str(rs), C_P_scalar=str(cp0), C_P_forms=str(cp1), geometry=geo, **info,
                   seconds=round(time.time() - t0, 1))
        print(json.dumps({k: row[k] for k in ("bracket", "Eprime_enclosure", "sign", "R_small_prime_bound",
                                               "C_P_forms", "seconds")}), flush=True)
        rows.append(row)
    out["brackets"] = rows
    out["status"] = "PASS" if all(r["unique_simple_zero"] for r in rows) else "FAIL"
    (HERE / "p06_cert.json").write_text(json.dumps(out, indent=1) + "\n")
    print(out["status"])
    return 0 if out["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
