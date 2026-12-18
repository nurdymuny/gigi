"""Scoring of L1 local versus global errors (routeB_L1_local.py) against its registration
(docs/research/lattice-routeB-L1-local-registration-2026-12-16.md, e29608dd): gates GA-GD and predictions P1-P4,
on level 1 -> V2w and moved level 1 -> moved V2w.
usage: python3.11 routeB_L1_local_score.py
"""
import json
import math
from decimal import ROUND_CEILING, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
parts = [json.load(open(HERE / f"routeB_L1_local_{k}.json")) for k in ("a", "2w", "2wm")]
M = {}
for p in parts:
    M.update(p["meshes"])
KEYS = (("curv_avg", "curvature term, 24-ordering average"), ("curv_one", "curvature term, single ordering"),
        ("face", "face-error part"), ("interp", "interpolation part"))


def up(x, sig=2):
    e = Decimal(x).adjusted()
    return f"{Decimal(x).quantize(Decimal(1).scaleb(e - sig + 1), rounding=ROUND_CEILING):.{sig - 1}e}"


gates = [("GA, closed-form F against the tiny loops", parts[0]["GA"], 1e-7),
         ("GB, per-tetrahedron continuum summed against the recorded values", max(M[m]["GB"] for m in M), 1e-8),
         ("GC, per-tetrahedron scheme values summed against X.K_W.X and X.C_W.X", max(M[m]["GC"] for m in M), 1e-10),
         ("GD, summed face-error part against the split's receipt (relative to C)", max(M[m]["GD"] for m in M), 1e-10)]
print("Gates")
for name, val, tol in gates:
    print(f"  {name}: {up(val)} (rounded up) against {tol:.0e} -> {'pass' if val <= tol else 'FAIL'}")
print()
for k, label in KEYS:
    print(f"{label}: RMS error density per tetrahedron | per vertex star | global relative error, per field")
    for m in ("0", "1", "2w", "1m", "2wm"):
        r = M[m][k]
        print(f"  mesh {m:>3}: {[f'{v:.4e}' for v in r['tet_rms']]} | {[f'{v:.4e}' for v in r['star_rms']]} | "
              f"{[f'{v:.3e}' for v in r['global_rel']]}")
print()
falls = {}
for a, b, label in (("1", "2w", "unmoved"), ("1m", "2wm", "moved")):
    hr = M[a]["h"] / M[b]["h"]
    print(f"{label}, {a} -> {b}: h ratio {hr:.3f} (first order {hr:.2f}x, second order {hr * hr:.2f}x)")
    for k, lab in KEYS:
        ft = [x / y for x, y in zip(M[a][k]["tet_rms"], M[b][k]["tet_rms"])]
        fs = [x / y for x, y in zip(M[a][k]["star_rms"], M[b][k]["star_rms"])]
        falls[(label, k)] = (ft, fs)
        print(f"  {lab}: tetrahedron level falls by {[round(v, 2) for v in ft]} (orders {[round(math.log(v) / math.log(hr), 2) for v in ft]}); "
              f"star level by {[round(v, 2) for v in fs]} (orders {[round(math.log(v) / math.log(hr), 2) for v in fs]})")
        fg = [abs(x) / abs(y) for x, y in zip(M[a][k]["global_rel"], M[b][k]["global_rel"])]
        signs = [(x > 0) == (y > 0) for x, y in zip(M[a][k]["global_rel"], M[b][k]["global_rel"])]
        print(f"      global relative error falls by {[round(v, 2) if sg else 'sign change' for v, sg in zip(fg, signs)]}")
print()
P1 = all(v >= 3 for lab in ("unmoved", "moved") for v in falls[(lab, "face")][0])
P2 = all(v <= 2.5 for lab in ("unmoved", "moved") for v in falls[(lab, "curv_avg")][0])
P3u = all(v >= 3 for v in falls[("unmoved", "curv_avg")][1])
P3m = all(v <= 2.5 for v in falls[("moved", "curv_avg")][1])
ratio = {m: [x / y for x, y in zip(M[m]["curv_one"]["tet_rms"], M[m]["curv_avg"]["tet_rms"])] for m in ("2w", "2wm")}
P4 = all(v >= 1.2 for m in ratio for v in ratio[m])
print(f"P1 (face-error part, tetrahedron level falls by at least 3x on both steps): {'met' if P1 else 'not met'}")
print(f"P2 (curvature term, tetrahedron level falls by at most 2.5x on both steps): {'met' if P2 else 'not met'}")
print(f"P3 (curvature term, star level: at least 3x unmoved, at most 2.5x moved): unmoved {'met' if P3u else 'not met'}, "
      f"moved {'met' if P3m else 'not met'}")
print(f"P4 (single ordering / average, tetrahedron level, at least 1.2 on V2w and moved V2w): "
      f"{ {m: [round(v, 3) for v in ratio[m]] for m in ratio} } -> {'met' if P4 else 'not met'}")
print(f"\nAll gates pass: {all(v <= t for _, v, t in gates)}")
