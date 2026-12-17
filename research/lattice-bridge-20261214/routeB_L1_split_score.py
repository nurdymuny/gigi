"""Scoring of the twisted curl-energy split (routeB_L1_split.py) against its registration
(docs/research/lattice-routeB-L1-curl-split-registration-2026-12-16.md, 414ef811).
- Gates G1-G5.
- Predictions S1-S3, on level 1 -> V2w and moved level 1 -> moved V2w.
- A consistency check: r_total must reproduce the global checks' N4 numbers.
usage: python3.11 routeB_L1_split_score.py
"""
import json
import math
from decimal import ROUND_CEILING, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
parts = [json.load(open(HERE / f"routeB_L1_split_{k}.json")) for k in ("a", "2w", "2wm")]
M = {}
for p in parts:
    M.update(p["meshes"])
A = parts[0]
glob = json.load(open(HERE / "routeB_L1_global.json"))["meshes"]

g1, g2 = A["G1_density"], A["G2_continuum"]
g3 = max(M[m][s]["G3_rebuild"] for m in M for s in ("0.5", "0.0"))
g4 = max(M[m]["G4_rule"] for m in M)
g5 = max(abs(v) for m in M for v in M[m]["0.0"]["r_face"])
gates = [("G1, the density (closed form vs tiny loops)", g1, 1e-7), ("G2, the continuum (recomputed vs recorded)", g2, 1e-8),
         ("G3, the rebuild (face values vs X.K_W.X)", g3, 1e-10), ("G4, the face rule (64 vs 144 points)", g4, 1e-9),
         ("G5, the s = 0 control (|r_face|)", g5, 1e-9)]
def up(x, sig=2):
    """A measured maximum, printed rounded up."""
    e = Decimal(x).adjusted()
    return f"{Decimal(x).quantize(Decimal(1).scaleb(e - sig + 1), rounding=ROUND_CEILING):.{sig - 1}e}"


print("Gates")
for name, val, tol in gates:
    print(f"  {name}: {up(val)} (rounded up) against {tol:.0e} -> {'pass' if val <= tol else 'FAIL'}")
all_pass = all(val <= tol for _, val, tol in gates)
cons = max(abs(a - b["rel_curl"]) for m in M if m in glob for a, b in zip(M[m]["0.5"]["r_total"], glob[m]["twisted"]))
print(f"  consistency: r_total against the global checks' N4 numbers, largest difference {up(cons)} (rounded up)")
print()
print("Signed parts at s = 1/2, per field (seeds 7, 8, 9), relative to the same continuum energy")
for m in ("0", "1", "2w", "1m", "2wm"):
    r = M[m]["0.5"]
    print(f"  mesh {m:>3} (h {M[m]['h']:.4f}): r_int {[round(v, 6) for v in r['r_int']]}, r_face {[round(v, 6) for v in r['r_face']]}, "
          f"total {[round(v, 6) for v in r['r_total']]}")
print()
verdict = {}
for a, b, label in (("1", "2w", "unmoved"), ("1m", "2wm", "moved")):
    hr = M[a]["h"] / M[b]["h"]
    fi = [abs(x) / abs(y) for x, y in zip(M[a]["0.5"]["r_int"], M[b]["0.5"]["r_int"])]
    ff = [abs(x) / abs(y) for x, y in zip(M[a]["0.5"]["r_face"], M[b]["0.5"]["r_face"])]
    print(f"{label}, {a} -> {b}: h ratio {hr:.3f} (first order {hr:.2f}x, second order {hr * hr:.2f}x)")
    print(f"  |r_int| falls by {[round(v, 2) for v in fi]}; |r_face| falls by {[round(v, 2) for v in ff]}")
    print(f"  effective orders log(fall)/log(h ratio): interpolation {[round(math.log(v) / math.log(hr), 2) for v in fi]}, "
          f"face error {[round(math.log(v) / math.log(hr), 2) for v in ff]}")
    s1 = all(x < 0 for x in M[a]["0.5"]["r_int"]) and all(x > 0 for x in M[a]["0.5"]["r_face"])
    verdict[label] = dict(S1=s1, S2=all(v >= 3 for v in ff), S3=all(v >= 2.5 for v in fi))
print()
for key, text in (("S1", "at the coarse mesh, r_int < 0 and r_face > 0 for every field"),
                  ("S2", "|r_face| falls by at least 3x"), ("S3", "|r_int| falls by at least 2.5x")):
    res = {lab: verdict[lab][key] for lab in verdict}
    print(f"{key} ({text}): unmoved {'met' if res['unmoved'] else 'not met'}, moved {'met' if res['moved'] else 'not met'}")
print(f"\nAll gates pass: {all_pass}")
