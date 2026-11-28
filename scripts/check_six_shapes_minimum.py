"""Check the proof of (M) at the control (The Six Shapes of the Small Room, Section 8): at t = 3, s = 23/20 the minimum set
of the scaled sourced potential V^1 is the background orbit p_bg SO(3), with minimum -12167/64000.

Two parts:
  1. exact rational arithmetic (sympy) for every algebraic step of the proof: the coefficients alpha_1, alpha_2, the
     factorization of 9 F'(X), the roots of the quadratic factor, F(23/20), and agreement with V^1(p_bg) from Section 2;
  2. an independent direct check: V^1 evaluated on random and adversarial 3x3 matrices never goes below the minimum, and
     equals it on the background orbit.
usage: python scripts/check_six_shapes_minimum.py OUT.json"""
import json
import sys

import numpy as np
import sympy as sp

T = sp.Integer(3)
S_SRC = sp.Rational(23, 20)


def exact():
    X = sp.symbols("X", real=True)
    a = (1 - S_SRC) * (T - 2 * S_SRC)
    b = (1 - S_SRC) * ((1 - S_SRC) / T - S_SRC)
    a1, a2 = T - a, 1 / T - b
    B = (5 * X - X ** 2) / 3 - sp.Rational(23, 150)
    F = sp.Rational(1, 2) * (a1 * X ** 2 / 3 - B ** 2)
    claimed = (X - sp.Rational(23, 20)) * (-2 * X ** 2 + sp.Rational(127, 10) * X - 2)
    q = -2 * X ** 2 + sp.Rational(127, 10) * X - 2
    roots = sorted(sp.solve(q, X), key=lambda r: float(r))
    fmin = F.subs(X, sp.Rational(23, 20))
    v_bg = -(T + 2) * S_SRC ** 3 * (S_SRC - 1) / (2 * T)
    out = {
        "alpha1": str(sp.nsimplify(a1)), "alpha2": str(sp.nsimplify(a2)),
        "alpha_match": bool(sp.nsimplify(a1) == sp.Rational(621, 200) and sp.nsimplify(a2) == sp.Rational(23, 150)),
        "factorization_exact": bool(sp.expand(9 * sp.diff(F, X) - claimed) == 0),
        "quadratic_values_0_1_5": [str(q.subs(X, v)) for v in (0, 1, 5)],
        "quadratic_roots": [float(r) for r in roots],
        "one_root_in_0_1_and_one_above_5": bool(0 < float(roots[0]) < 1 and float(roots[1]) > 5),
        "F_min": str(fmin), "V1_bg_from_section_2": str(sp.nsimplify(v_bg)),
        "F_min_equals_V1_bg": bool(sp.simplify(fmin - v_bg) == 0),
        "B_at_min_equals_x_squared": bool(sp.simplify(B.subs(X, sp.Rational(23, 20)) - sp.Rational(23, 20) ** 2) == 0),
    }
    out["exact_pass"] = all(out[k] for k in ("alpha_match", "factorization_exact", "one_root_in_0_1_and_one_above_5",
                                              "F_min_equals_V1_bg", "B_at_min_equals_x_squared"))
    return out, float(fmin)


def V1(p, t=3.0, s=23 / 20):
    """Scaled sourced potential (g = 1): sum_k sum_c 1/2 (w_k p_kc - cof(p)_kc)^2 - 1/2 sum_k src_k |p_k|^2."""
    w = np.array([np.sqrt(t), 1 / np.sqrt(t), 1 / np.sqrt(t)])
    a = (1 - s) * (t - 2 * s); b = (1 - s) * ((1 - s) / t - s)
    src = np.array([a, b, b])
    cof = np.array([np.cross(p[1], p[2]), np.cross(p[2], p[0]), np.cross(p[0], p[1])])
    return float(sum(0.5 * np.sum((w[k] * p[k] - cof[k]) ** 2) - 0.5 * src[k] * np.sum(p[k] ** 2) for k in range(3)))


def direct(fmin):
    rng = np.random.default_rng(20261128)
    s = 23 / 20
    pbg = np.diag([s / np.sqrt(3), s, s])
    vals = []
    for scale in (0.3, 0.7, 1.0, 1.5, 2.5):                    # random matrices at several sizes
        for _ in range(4000):
            vals.append(V1(scale * rng.normal(size=(3, 3))))
    for _ in range(4000):                                       # near the background orbit, random colour rotations
        Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        if np.linalg.det(Q) < 0: Q[:, 0] *= -1
        vals.append(V1(pbg @ Q + 0.05 * rng.normal(size=(3, 3))))
    Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    if np.linalg.det(Q) < 0: Q[:, 0] *= -1
    on_orbit = V1(pbg @ Q)
    return {"samples": len(vals), "min_sampled": min(vals), "claimed_min": fmin,
            "no_sample_below_min": bool(min(vals) >= fmin - 1e-12),
            "value_on_orbit": on_orbit, "orbit_attains_min": bool(abs(on_orbit - fmin) < 1e-12)}


def main(out):
    ex, fmin = exact()
    di = direct(fmin)
    rec = {"exact": ex, "direct": di, "pass": bool(ex["exact_pass"] and di["no_sample_below_min"] and di["orbit_attains_min"])}
    open(out, "w").write(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))
    assert rec["pass"], rec


if __name__ == "__main__":
    main(sys.argv[1])
