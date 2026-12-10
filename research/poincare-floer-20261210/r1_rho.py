"""R1 (registered in docs/research/poincare-floer-R1-rho-prereg-2026-12-10.md, 361e5be3, before this code was written):
the rho invariant rho(alpha) = eta(K_alpha) - eta(K_theta) on the Poincare sphere, exactly.

Closed forms (single untwisted copy S(k) for right-factor spin k/2; checked against F2's operator in every room):
  S(0) = {0, -2 x3};  S(k), k >= 1: {+-sqrt(k(k+2)) x(k+1) each, -(k+2) x(k+3), +k x(k-1)}.
  theta, room j: 3 copies of S(j).  alpha (Maurer-Cartan; D_i = spin-j/2 (x) spin-1 = spins j/2+1, j/2, j/2-1):
  room 0: S(2);  room j >= 2: S(j+2) u S(j) u S(j-2);  room 1: S(3) u S(1).
eta_S(k)(s) = -(k+3)(k+2)^{-s} + (k-1) k^{-s} for k >= 1, eta_S(0)(s) = -3 * 2^{-s} (the +- pairs cancel, kernel excluded).
Sum over rooms with Molien multiplicities m_j (quasi-polynomial, period 60), continued to s = 0 exactly through
zeta(-k, a) = -B_{k+1}(a)/(k+1). Cross-checked with two smooth cutoffs. Writes r1_rho.json.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f2_spectral_flow as F2  # noqa: E402


def S(k):
    if k == 0:
        return np.array([0.0, -2, -2, -2])
    r = np.sqrt(k * (k + 2))
    return np.concatenate([np.full(k + 1, r), np.full(k + 1, -r), np.full(k + 3, -(k + 2.0)), np.full(k - 1, float(k))])


def spec_theta(j):
    return np.sort(np.tile(S(j), 3))


def spec_alpha(j):
    if j == 0:
        return np.sort(S(2))
    if j == 1:
        return np.sort(np.concatenate([S(3), S(1)]))
    return np.sort(np.concatenate([S(j + 2), S(j), S(j - 2)]))


def molien_quasi():
    """m_{r + 60 n} = A_r n + B_r, checked for n = 0..12."""
    m = F2.molien(60 * 14)
    AB = {}
    for r in range(60):
        A, B = int(m[r + 60] - m[r]), int(m[r])
        assert all(m[r + 60 * n] == A * n + B for n in range(13)), r
        AB[r] = (A, B)
    return AB, m


def hurwitz_sum(Q_coeffs_in_n, shift, n0):
    """sum_{n >= n0} Q(n) (60 n + shift)^{-s} at s = 0, Q polynomial in n (coefficients low -> high), exact."""
    n, y = sp.symbols("n y")
    a = sp.Rational(shift, 60)
    Q = sum(sp.Rational(c) * n**i for i, c in enumerate(Q_coeffs_in_n))
    Qy = sp.Poly(sp.expand(Q.subs(n, y - a)), y)           # in powers of y = n + a
    total = sp.Rational(0)
    for (k,), qk in Qy.terms():
        # sum_{n >= n0} y^k (60 y)^{-s} -> at s = 0: zeta(-k, n0 + a) = -B_{k+1}(n0 + a)/(k+1)
        total += qk * (-sp.bernoulli(k + 1, n0 + a) / (k + 1))
    return sp.nsimplify(total)


def eta_rooms(weight_terms):
    """sum over rooms j >= 12 (surviving, j even) of m_j * sum of (poly in j) * (j + c)^{-s}, exact at s = 0.
    weight_terms: list of (P, c) with P a list of polynomial coefficients in j (low -> high)."""
    AB, _ = molien_quasi()
    total = sp.Rational(0)
    n = sp.symbols("n")
    for r in range(60):
        A, B = AB[r]
        if A == 0 and B == 0:
            continue
        j = r + 60 * n
        for P, c in weight_terms:
            n0 = 1 if r == 0 else 0                         # room 0 is handled separately
            while r + c + 60 * n0 <= 0:                     # (60 n + r + c)^{-s} undefined: the room must be empty
                assert A * n0 + B == 0, ("non-empty room at a non-positive shift", r, c, n0)
                n0 += 1
            Pj = sum(sp.Rational(p) * j**i for i, p in enumerate(P))
            Q = sp.Poly(sp.expand((A * n + B) * Pj), n)
            coeffs = [Q.coeff_monomial(n**i) for i in range(Q.degree() + 1)]
            total += hurwitz_sum(coeffs, r + c, n0)
    return total


def main():
    out = {}
    # R1-a: closed forms against F2's operator, every room j <= 120
    dev_t = max(float(np.abs(np.linalg.eigvalsh(F2.operator(j, 0.0)) - spec_theta(j)).max()) for j in range(121))
    dev_a = max(float(np.abs(np.linalg.eigvalsh(F2.operator(j, 1.0)) - spec_alpha(j)).max()) for j in range(121))
    out["R1a_closed_form_max_dev"] = dict(theta=dev_t, alpha=dev_a)
    print("R1-a", out["R1a_closed_form_max_dev"], flush=True)
    AB, m = molien_quasi()
    # eta_S(k) as terms in k: -(k+3)(k+2)^{-s} -> (P=[-3,-1], c=+2); (k-1) k^{-s} -> (P=[-1, 1], c=0)
    # theta: 3 * sum_j m_j eta_S(j); room 0: 3 * eta_S(0) = -9 at s = 0
    eta_theta_tail = 3 * eta_rooms([([-3, -1], 2), ([-1, 1], 0)])
    eta_theta = sp.Rational(-9) + eta_theta_tail
    # alpha: room 0 -> eta_S(2) = -5 + 1 = -4; room j >= 12: eta_S(j+2) + eta_S(j) + eta_S(j-2)
    # eta_S(j+2): -(j+5)(j+4)^{-s} + (j+1)(j+2)^{-s};  eta_S(j-2): -(j+1) j^{-s} + (j-3)(j-2)^{-s}
    terms_alpha = [([-5, -1], 4), ([1, 1], 2), ([-3, -1], 2), ([-1, 1], 0), ([-1, -1], 0), ([-3, 1], -2)]
    eta_alpha = sp.Rational(-4) + eta_rooms(terms_alpha)
    rho = sp.nsimplify(eta_alpha - eta_theta)
    out["eta_theta"], out["eta_alpha"], out["rho_alpha"] = str(eta_theta), str(eta_alpha), str(rho)
    print("eta_theta", eta_theta, "eta_alpha", eta_alpha, "rho", rho, float(rho), flush=True)
    # R1-d: two smooth cutoffs on the difference, extrapolated to eps -> 0
    m = F2.molien(6000)                                     # multiplicities for the cutoff sums

    def cut(eps, kind, J=6000):
        tot = 0.0
        for j in range(J + 1):
            if not m[j]:
                continue
            for sgn, w in ((1, spec_alpha(j)), (-1, spec_theta(j))):
                w = w[np.abs(w) > 1e-12]
                f = np.exp(-eps * np.abs(w)) if kind == "exp" else np.exp(-(eps * w) ** 2)
                tot += sgn * m[j] * float((np.sign(w) * f).sum())
        return tot
    est = {}
    for kind in ("exp", "gauss"):
        es = np.array([0.02, 0.01, 0.005, 0.0025])
        vals = np.array([cut(e, kind) for e in es])
        coef = np.polyfit(es, vals, 3)                      # fit c0 + c1 eps + c2 eps^2 + c3 eps^3
        est[kind] = dict(eps=es.tolist(), values=vals.tolist(), extrapolated=float(coef[-1]))
        print(kind, est[kind], flush=True)
    out["R1d_cutoffs"] = est
    # predictions: P1 from F2's own count (integer, not reduced), P2 = Auckly 73/15 with F2's orientation
    f2 = json.loads((HERE / "f2_spectral_flow.json").read_text()) if (HERE / "f2_spectral_flow.json").exists() else None
    sf = f2["SF_theta_to_alpha"] if f2 else None
    P1 = None if sf is None else 2 * (sp.Rational(sf) - 8 * sp.Rational(1, 120)) + 3
    sign = {1: 1, 4: -1}.get(None if sf is None else sf % 8)
    P2 = None if sign is None else sign * sp.Rational(73, 15)
    out["F2_SF_used"] = sf
    out["P1"], out["P2"] = str(P1), str(P2)
    out["gate"] = dict(
        R1a=bool(dev_t < 1e-10 and dev_a < 1e-10),
        R1b=None if P1 is None else bool(rho == P1),
        R1c=None if P2 is None else bool(rho == P2),
        R1d=bool(all(abs(e["extrapolated"] - float(rho)) < 1e-6 for e in est.values())))
    out["gate"]["pass_"] = None if None in out["gate"].values() else all(out["gate"].values())
    (HERE / "r1_rho.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["gate"], indent=1))


if __name__ == "__main__":
    main()
