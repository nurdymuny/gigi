"""Exploratory (not registered; run after the identification results): the two smooth (2,1) slice clusters near s = 1/2.

The identification run found the pair exactly degenerate at s = 1/2 on the smooth side and split on the 600-cell. This
prints both clusters on a fine grid around 1/2. A gap linear in |s - 1/2| means the analytic branches cross (Rellich: an
analytic Hermitian family has analytic eigenvalue branches, so a kink is impossible); a quadratic gap would mean they touch.
usage: python research/lattice-bridge-20261214/crossing_smooth.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smooth_round as SR   # noqa: E402

for s in (0.35, 0.40, 0.45, 0.48, 0.49, 0.495, 0.5, 0.505, 0.51, 0.52, 0.55, 0.60, 0.65):
    rows = SR.labelled_spectrum(2, s, (1, 1, 1))
    v = sorted(x for row in rows if abs(row["r"] - 1) < 1e-9 for x in row["slice"])
    lo, hi = v[0], v[1]
    ratio = (hi - lo) / abs(s - 0.5) if s != 0.5 else float("nan")
    print(f"s={s:.3f}  (2,1) slice clusters {lo:.8f} {hi:.8f}  gap {hi - lo:.8f}  gap/|s-1/2| {ratio:.5f}")
