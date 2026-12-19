"""Exploratory, binary64: on every cell of level 0 and level 1, compare the pinned 1536-point rule (degree 7) with a
degree-15 rule of the same construction (eight points per direction, 12,288 points), block by block, using the
repository's own routeB_m2c.metric_masses. Corollary 1 predicts that the two-form block M2 and the curvature block I
agree to rounding, and that only the one-form mass M1 differs, by truncation. Not a certificate.

Run from the repository root (about 20 minutes):
    python research/routeB-quadrature-20261219/replay/check_real_cells.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lattice-bridge-20261214"))
import numpy as np                                                                  # noqa: E402
import scipy                                                                        # noqa: E402
import routeB_m2c as MC                                                             # noqa: E402


def blocks(level, rule):
    MC.RULE = rule
    MC.FORMS = [MC.forms_at(lam) for lam in rule[0]]
    MC.CROSS = [np.array([[np.cross(Wp[p], Wp[q]) for q in range(6)] for p in range(6)]) for Wp, _ in MC.FORMS]
    C = MC.SB.Complex(level)
    T = MC.M2.tets_of(C)
    return MC.metric_masses(C.P, T), C, T


print(f"environment: NumPy {np.__version__}, SciPy {scipy.__version__}")
low, high = MC.symmetric_rule(4), MC.symmetric_rule(8)
for level in (0, 1):
    (a1, a2, aI, _), C, T = blocks(level, low)
    (b1, b2, bI, _), _, _ = blocks(level, high)
    X = C.P[T]
    h = max(np.linalg.norm(X[:, i] - X[:, j], axis=1).max() for i in range(4) for j in range(i + 1, 4))
    rel = lambda a, b: float(np.abs(a - b).max() / np.abs(b).max())                # noqa: E731
    print(f"level {level}: {len(T)} cells, longest edge {h:.4f}; worst entry difference between the degree-7 and "
          f"degree-15 rules, relative to the block's largest entry: M1 {rel(a1, b1):.2e}, M2 {rel(a2, b2):.2e}, "
          f"I {rel(aI, bI):.2e}")
