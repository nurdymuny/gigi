"""Check (M) on the whole source window (The Six Shapes of the Small Room, Section 8, Corollary cor:source-minimum-window):
at t = 3 and every s in (1, 5/4) the minimum set of the scaled sourced potential V^1 is the background orbit
p_bg SO(3), with minimum -5 s^3 (s - 1) / 6.

Two parts:
  1. exact symbolic arithmetic (sympy) with s as a symbol: alpha_1, alpha_2 against Lemma lem:window, the factorization
     9 F'(X) = (X - s) Q_s(X), the signs of Q_s at 0, 1, 5 on the window, B(s) = s^2, and F(s) = V^1(p_bg);
  2. an independent direct check at several s: V^1 on random and near-orbit matrices never goes below the claimed
     minimum, and equals it on the orbit.
usage: python scripts/check_six_shapes_minimum_window.py OUT.json"""
import json
import sys
from pathlib import Path

import numpy as np
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_six_shapes_minimum import V1  # noqa: E402  (the same potential as the endpoint check)


def exact():
    X, s = sp.symbols("X s", real=True)
    t = sp.Integer(3)
    a = (1 - s) * (t - 2 * s)
    b = (1 - s) * ((1 - s) / t - s)
    a1, a2 = sp.expand(t - a), sp.expand(1 / t - b)
    lem_a1, lem_a2 = s * (t + 2 - 2 * s), s * ((t + 2) - s * (t + 1)) / t        # Lemma lem:window
    B = (5 * X - X ** 2) / 3 - a2
    F = sp.Rational(1, 2) * (a1 * X ** 2 / 3 - B ** 2)                         # on the active set B > 0
    Q = -2 * X ** 2 + (15 - 2 * s) * X + 20 * s - 25
    Fs = sp.expand(F.subs(X, s))
    vbg = -(t + 2) * s ** 3 * (s - 1) / (2 * t)
    # sign conditions on the window, as polynomials in s
    q0, q1, q5 = sp.expand(Q.subs(X, 0)), sp.expand(Q.subs(X, 1)), sp.expand(Q.subs(X, 5))
    out = {
        "alpha1": str(sp.factor(a1)), "alpha2": str(sp.factor(a2)),
        "alphas_match_lemma_window": bool(sp.simplify(a1 - lem_a1) == 0 and sp.simplify(a2 - lem_a2) == 0),
        "alpha1_minus_alpha2": str(sp.factor(a1 - a2)),
        "factorization_exact": bool(sp.expand(9 * sp.diff(F, X) - (X - s) * Q) == 0),
        "Q_at_0_1_5": [str(q0), str(q1), str(q5)],
        "B_at_s_equals_s_squared": bool(sp.simplify(B.subs(X, s) - s ** 2) == 0),
        "F_at_s": str(sp.factor(Fs)),
        "F_at_s_equals_V1_bg": bool(sp.simplify(Fs - vbg) == 0),
    }
    # q0 = 20 s - 25 < 0 iff s < 5/4; q1 = 18 s - 12 > 0 iff s > 2/3; q5 = 10 s > 0; alpha2 > 0 iff 0 < s < 5/4
    win = sp.Interval.open(1, sp.Rational(5, 4))
    out["signs_hold_on_window"] = bool(
        sp.solve_univariate_inequality(q0 < 0, s, relational=False).is_superset(win)
        and sp.solve_univariate_inequality(q1 > 0, s, relational=False).is_superset(win)
        and sp.solve_univariate_inequality(sp.factor(a2) > 0, s, relational=False).is_superset(win)
        and sp.solve_univariate_inequality(sp.factor(a1 - a2) > 0, s, relational=False).is_superset(win))
    out["exact_pass"] = all(out[k] for k in ("alphas_match_lemma_window", "factorization_exact",
                                              "B_at_s_equals_s_squared", "F_at_s_equals_V1_bg",
                                              "signs_hold_on_window"))
    return out


def direct(s, rng, n=3000):
    fmin = -5 * s ** 3 * (s - 1) / 6
    pbg = np.diag([s / np.sqrt(3), s, s])
    vals = [V1(sc * rng.normal(size=(3, 3)), s=s) for sc in (0.3, 0.7, 1.0, 1.5, 2.5) for _ in range(n)]
    for _ in range(n):
        Qm, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        if np.linalg.det(Qm) < 0: Qm[:, 0] *= -1
        vals.append(V1(pbg @ Qm + 0.05 * rng.normal(size=(3, 3)), s=s))
    Qm, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    if np.linalg.det(Qm) < 0: Qm[:, 0] *= -1
    on = V1(pbg @ Qm, s=s)
    return {"s": s, "claimed_min": fmin, "min_sampled": min(vals), "samples": len(vals),
            "no_sample_below_min": bool(min(vals) >= fmin - 1e-12), "orbit_attains_min": bool(abs(on - fmin) < 1e-12)}


def main(out):
    ex = exact()
    rng = np.random.default_rng(20261128)
    di = [direct(s, rng) for s in (1.01, 1.03, 1.06, 1.10, 1.15, 1.20, 1.24)]
    rec = {"exact": ex, "direct": di,
           "pass": bool(ex["exact_pass"] and all(d["no_sample_below_min"] and d["orbit_attains_min"] for d in di))}
    Path(out).write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))
    assert rec["pass"], rec


if __name__ == "__main__":
    main(sys.argv[1])
