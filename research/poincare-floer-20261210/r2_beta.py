"""R2 (docs/research/poincare-floer-R2-beta-twisted-prereg-2026-12-11.md, registered before this code): beta's spectrum
as the round spectrum with Galois-twisted multiplicities n_k = dim(V_k (x) 3')^{2I}, and rho(beta) exactly.

Exact arithmetic in Q(sqrt 5) (pairs of Fractions a + b sqrt5). eta via R1's Hurwitz continuation, for a quasi-
polynomial n_k (period 60). R2a compares the predicted low spectrum with F3's numerical K_beta at J_K = 36.
Writes r2_beta.json.
"""
import json
import sys
import time
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f2_spectral_flow as F2  # noqa: E402
import r1_rho as R1  # noqa: E402

KMAX = 1200


class Q5:
    """a + b sqrt5 with Fraction coefficients."""
    def __init__(self, a, b=0):
        self.a, self.b = Fr(a), Fr(b)

    def __add__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__


# classes of 2I: (size, cos(phi)), phi the SU(2) half-angle; sigma swaps pi/5 <-> 3pi/5 and 2pi/5 <-> 4pi/5
CLASSES = {
    "0": (1, Q5(1)), "pi": (1, Q5(-1)), "pi/2": (30, Q5(0)), "pi/3": (20, Q5(Fr(1, 2))), "2pi/3": (20, Q5(Fr(-1, 2))),
    "pi/5": (12, Q5(Fr(1, 4), Fr(1, 4))), "3pi/5": (12, Q5(Fr(1, 4), Fr(-1, 4))),
    "2pi/5": (12, Q5(Fr(-1, 4), Fr(1, 4))), "4pi/5": (12, Q5(Fr(-1, 4), Fr(-1, 4))),
}
SIGMA = {"pi/5": "3pi/5", "3pi/5": "pi/5", "2pi/5": "4pi/5", "4pi/5": "2pi/5"}
assert sum(s for s, _ in CLASSES.values()) == 120


def chi3(c):
    return 4 * c * c - 1                          # 1 + 2 cos(2 phi)


def characters(kmax):
    """chi_{V_k}(class) = U_k(cos phi) for k <= kmax, exact."""
    out = {}
    for name, (_, c) in CLASSES.items():
        u = [Q5(1), 2 * c]
        for _k in range(2, kmax + 1):
            u.append(2 * c * u[-1] - u[-2])
        out[name] = u
    return out


def multiplicities(kmax):
    ch = characters(kmax)
    rep = {"theta": {n: Q5(3) for n in CLASSES},
           "alpha": {n: chi3(CLASSES[n][1]) for n in CLASSES},
           "beta": {n: chi3(CLASSES[SIGMA.get(n, n)][1]) for n in CLASSES}}
    res = {}
    for r, chi in rep.items():
        vals = []
        for k in range(kmax + 1):
            tot = Q5(0)
            for n, (size, _) in CLASSES.items():
                tot = tot + size * ch[n][k] * chi[n]
            assert tot.b == 0 and tot.a % 120 == 0 and tot.a >= 0, (r, k, tot.a, tot.b)
            vals.append(int(tot.a / 120))
        res[r] = vals
    return res


def quasi(n_k):
    AB = []
    for r in range(60):
        A, B = n_k[r + 60] - n_k[r], n_k[r]
        assert all(n_k[r + 60 * t] == A * t + B for t in range((len(n_k) - 1 - r) // 60 + 1)), r
        AB.append((A, B))
    return AB


def eta(n_k):
    """eta(K) = sum_k n_k eta(S(k)) at s = 0: S(0) -> -3 * 2^{-s}; S(k>=1) -> (k-1) k^{-s} - (k+3)(k+2)^{-s}."""
    AB = quasi(n_k)
    n = sp.symbols("n")
    total = sp.Rational(-3 * n_k[0])
    for r in range(60):
        A, B = AB[r]
        if A == 0 and B == 0:
            continue
        n0 = 1 if r == 0 else 0
        k = 60 * n + r
        for weight, shift in (((k - 1), r), (-(k + 3), r + 2)):
            Q = sp.Poly(sp.expand((A * n + B) * weight), n)
            coeffs = [Q.coeff_monomial(n ** i) for i in range(Q.degree() + 1)]
            total += R1.hurwitz_sum(coeffs, shift, n0)
    return sp.nsimplify(total)


def predicted_low(n_k, bound=12.0):
    vals = []
    for k, mult in enumerate(n_k):
        if not mult:
            continue
        spec = [0.0, -2.0, -2.0, -2.0] if k == 0 else (
            [np.sqrt(k * (k + 2))] * (k + 1) + [-np.sqrt(k * (k + 2))] * (k + 1) + [-(k + 2.0)] * (k + 3) + [float(k)] * (k - 1))
        vals += [v for v in spec for _ in range(mult) if abs(v) <= bound]
        if k > bound + 2:
            break
    return np.sort(vals)


def f3_beta_spectrum(JK=36):
    import f3_spectral_flow as F3
    import e03_potential as P
    ROOT = HERE.parents[1]
    G2I = P.group_2i(ROOT)
    js = [j for j in F3.SURV if j <= JK]
    sectors = {j: F3.Sector(j, G2I) for j in js if j}
    _, Wb, bX1, bX2, biu, bu = F3.hopf_rule(122, 31)
    for j in sectors:
        sectors[j].fit(sectors[j].g(bX1, bX2, biu, bu), Wb)
    coef = np.load(HERE / "t1_beta_coef.npz")["coef"]
    D = 2 * JK + 30
    _, _, nf, Gram, C, Gb = F3.build(JK, sectors, coef, D + 2, D // 4 + 2)
    return np.linalg.eigvalsh(F3.kmat(C, Gb))


def main():
    t0 = time.time()
    m = F2.molien(KMAX + 4)
    nk = multiplicities(KMAX)
    controls = dict(
        C_theta=all(nk["theta"][k] == 3 * m[k] for k in range(601)),
        C_alpha=all(nk["alpha"][k] == (m[k - 2] if k >= 2 else 0) + m[k] + m[k + 2] for k in range(601)),
        C_0=nk["beta"][0] == 0)
    e = {r: eta(nk[r]) for r in ("theta", "alpha", "beta")}
    controls["C_eta"] = (e["theta"] == sp.Rational(-361, 60)) and (e["alpha"] == sp.Rational(-23, 20))
    rho_beta = sp.nsimplify(e["beta"] - e["theta"])
    rho_alpha = sp.nsimplify(e["alpha"] - e["theta"])
    in_class = sp.nsimplify((rho_beta - sp.Rational(97, 15)) / 16).is_integer
    # implied lift of CS(beta) for SF = -3:  rho = 2(SF - 8 CS) + 3  ->  CS = (SF - (rho - 3)/2) / 8
    cs_lift = sp.nsimplify((-3 - (rho_beta - 3) / 2) / 8)
    pred = predicted_low(nk["beta"])
    print("controls", controls, "rho_beta", rho_beta, f"{time.time() - t0:.0f}s", flush=True)
    ev = f3_beta_spectrum(36)
    num = np.sort(ev[np.abs(ev) <= 12.0])
    r2a = dict(predicted_count=len(pred), numerical_count=len(num),
               predicted_smallest_abs=float(np.min(np.abs(pred))), numerical_smallest_abs=float(np.min(np.abs(num))))
    if len(pred) == len(num):
        r2a["max_dev"] = float(np.abs(pred - num).max())
    r2a["pass"] = len(pred) == len(num) and r2a.get("max_dev", 1) <= 1e-3
    out = dict(controls=controls, eta={r: str(v) for r, v in e.items()}, rho_alpha=str(rho_alpha), rho_beta=str(rho_beta),
               rho_beta_in_predicted_class=bool(in_class), implied_cs_lift_for_SF_minus3=str(cs_lift),
               n_beta_first=nk["beta"][:61], n_alpha_first=nk["alpha"][:61], R2a=r2a,
               predicted_low=[round(float(x), 6) for x in pred], numerical_low=[round(float(x), 6) for x in num],
               seconds=time.time() - t0)
    out["R2"] = "pass" if all(controls.values()) and r2a["pass"] and in_class else "fail"
    (HERE / "r2_beta.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("predicted_low", "numerical_low", "n_beta_first", "n_alpha_first")}, indent=1))


if __name__ == "__main__":
    main()
