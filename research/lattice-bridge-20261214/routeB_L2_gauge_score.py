"""Scoring of route B L2, the gauge slice (routeB_L2_gauge.py), against its registration
(docs/research/lattice-routeB-L2-gauge-registration-2026-12-17.md, 2e7a9fb8): gates H0-H3 and predictions Q1-Q3,
on level 1 -> V2w and moved level 1 -> moved V2w, with level 0 reported.
usage: python3.11 routeB_L2_gauge_score.py
"""
import json
import math
from decimal import ROUND_CEILING, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = {}
for part in ("a", "2w", "2wm"):
    M.update(json.load(open(HERE / f"routeB_L2_gauge_{part}.json"))["meshes"])
SCORED = ("1", "2w", "1m", "2wm")
THRESH, SMOOTH = (1.5, 2.5, 6.5, 7.5), (4, 10, 19, 35)


def up(x, sig=2):
    e = Decimal(x).adjusted()
    return f"{Decimal(x).quantize(Decimal(1).scaleb(e - sig + 1), rounding=ROUND_CEILING):.{sig - 1}e}"


h0 = max(M[m]["0.5"]["H0_exact"] for m in M)
h1 = max(M[m]["H1_mass"] for m in M)
h2 = max(max(M[m]["0.5"]["residuals"]) for m in M)
h3 = []
for m in ("1", "2w"):
    mu = M[m]["0.0"]["eigenvalues"]
    h3.append(all(abs(x) <= 1e-10 for x in mu[:3]) and all(abs(x - 3) / 3 <= 0.1 for x in mu[3:15]))
print("Gates")
print(f"  H0, exactness (twisted de Rham map of D_A xi against -G xi): {up(h0)} (rounded up) against 1e-12 -> {'pass' if h0 <= 1e-12 else 'FAIL'}")
print(f"  H1, scalar mass against 2 pi^2: {up(h1)} (rounded up) against 1e-8 -> {'pass' if h1 <= 1e-8 else 'FAIL'}")
print(f"  H2, solver residuals at s = 1/2: {up(h2)} (rounded up) against 1e-8 -> {'pass' if h2 <= 1e-8 else 'FAIL'}")
print(f"  H3, the s = 0 control on level 1 and V2w (0 three times, then 3 twelve times within 10%): "
      f"{'pass' if all(h3) else 'FAIL'}; s = 0 spectra: " + "; ".join(
          f"{m}: {[round(x, 6) for x in M[m]['0.0']['eigenvalues'][:4]]}" for m in ("1", "2w")))
print()
print("Lowest eigenvalues at s = 1/2 (smooth: 1 x4, 2 x6, 6 x9, 7 x16)")
for m in ("0", "1", "2w", "1m", "2wm"):
    r = M[m]["0.5"]; mu = r["eigenvalues"]
    print(f"  mesh {m:>3} (h {M[m]['h']:.4f}): lowest 4 {[round(x, 6) for x in mu[:4]]}; next 6 {[round(x, 6) for x in mu[4:10]]}; "
          f"counts below {THRESH}: {r['counts']}; largest computed {r['top_computed']:.3f}; cluster errors "
          f"{[f'{v:.3e}' for v in r['cluster_errors']]}")
print()
q3 = []
for a, b, label in (("1", "2w", "unmoved"), ("1m", "2wm", "moved")):
    hr = M[a]["h"] / M[b]["h"]
    f = [x / y for x, y in zip(M[a]["0.5"]["cluster_errors"], M[b]["0.5"]["cluster_errors"])]
    q3.append(all(v >= 3 for v in f))
    print(f"{label}, {a} -> {b}: h ratio {hr:.3f} (second order {hr * hr:.2f}x); cluster errors fall by "
          f"{[round(v, 2) for v in f]} (orders {[round(math.log(v) / math.log(hr), 2) for v in f]})")
q1 = all(min(M[m]["0.5"]["eigenvalues"]) >= 0.9 for m in SCORED)
q2 = {m: M[m]["0.5"]["counts"] == list(SMOOTH) for m in SCORED}
print()
print(f"Q1 (lowest eigenvalue at least 0.9 on every scored mesh): {'met' if q1 else 'not met'} "
      f"(lowest: {min(min(M[m]['0.5']['eigenvalues']) for m in SCORED):.6f})")
print(f"Q2 (counts {SMOOTH} below {THRESH} on every scored mesh): {'met' if all(q2.values()) else 'not met'} "
      f"({ {m: M[m]['0.5']['counts'] for m in SCORED} })")
print(f"Q3 (both cluster errors fall at least 3x on both steps): {'met' if all(q3) else 'not met'}")
print(f"\nAll gates pass: {h0 <= 1e-12 and h1 <= 1e-8 and h2 <= 1e-8 and all(h3)}")
