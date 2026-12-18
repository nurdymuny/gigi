"""Scoring of the global L1 checks (routeB_L1_global.json) against the registration
(lattice-routeB-L1-twisted-consistency-registration-2026-12-16.md).
- N2 (registered): the curvature term's relative error falls by at least 3x from level 1 to V2w on the unmoved meshes,
  and by at most 2.5x on the moved ones (a registered prediction of failure).
- N3 and N4 (diagnostics, no prediction): the mass and the curl energy, twisted and untwisted.
For each step the reference factors h_coarse/h_fine (first order) and its square (second order) are printed, with h the
longest geodesic edge.
usage: python3.11 routeB_L1_global_score.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
d = json.load(open(HERE / "routeB_L1_global.json"))
M = d["meshes"]

print("relative errors of the interpolant energies against the continuum, per field (seeds 7, 8, 9)")
for name in ("0", "1", "2w", "1m", "2wm"):
    r = M[name]
    tw, un = r["twisted"], r["untwisted"]
    print(f"  mesh {name:>3} (h {r['h']:.4f}): twisted mass {[round(x['rel_mass'], 6) for x in tw]}, curl "
          f"{[round(x['rel_curl'], 6) for x in tw]}, curvature {[round(x['rel_curv'], 6) for x in tw]}; untwisted mass "
          f"{[round(x['rel_mass'], 6) for x in un]}, curl {[round(x['rel_curl'], 6) for x in un]}")
print()
verdict = {}
for a, b, label in (("1", "2w", "unmoved"), ("1m", "2wm", "moved")):
    A, B = M[a], M[b]
    hr = A["h"] / B["h"]
    print(f"{label}, {a} -> {b}: h ratio {hr:.3f} (first order {hr:.2f}x, second order {hr * hr:.2f}x)")
    for key in ("rel_mass", "rel_curl", "rel_curv"):
        r = [abs(x[key]) / abs(y[key]) for x, y in zip(A["twisted"], B["twisted"])]
        print(f"  twisted {key[4:]:>4}: error falls by {[round(v, 2) for v in r]}")
        if key == "rel_curv":
            verdict[label] = r
    for key in ("rel_mass", "rel_curl"):
        r = [abs(x[key]) / abs(y[key]) for x, y in zip(A["untwisted"], B["untwisted"])]
        print(f"  untwisted {key[4:]:>4}: error falls by {[round(v, 2) for v in r]}")
print()
un_ok = all(v >= 3 for v in verdict["unmoved"])
mv_ok = all(v <= 2.5 for v in verdict["moved"])
print(f"N2, unmoved half (falls by at least 3x): {'met' if un_ok else 'not met'} (smallest {min(verdict['unmoved']):.2f}x)")
print(f"N2, moved half (falls by at most 2.5x, the registered prediction of first order): {'met' if mv_ok else 'not met'} "
      f"(smallest {min(verdict['moved']):.2f}x)")
print(f"N2 as registered: {'met' if un_ok and mv_ok else 'not met'}")
