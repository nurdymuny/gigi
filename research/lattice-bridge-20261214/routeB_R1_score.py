"""Route B, R1 scoring (registration amendment 3). Reads routeB_R1_level1_{unmoved,moved}.json, routeB_R1_level2w_moved.json
and, for the control, variant (c)'s block lines on the unmoved level 1 (routeB_m2c_blocks_level1.json).
usage: python3.11 routeB_R1_score.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ld = lambda n: json.load(open(HERE / n))                                         # noqa: E731
u1, m1, m2 = ld("routeB_R1_level1_unmoved.json"), ld("routeB_R1_level1_moved.json"), ld("routeB_R1_level2w_moved.json")
blk = ld("routeB_m2c_blocks_level1.json")

# control 1: the full-space solver reproduces the block lines, each repeated d_a d_b times
expect = []
for r in blk["blocks"]:
    a, b = r["block"].split("x")
    d = int(a[0]) * int(b[0])
    expect += [x for x in r.get("c_lines", []) if x < 19.5] * d
expect.sort()
got = u1["eigenvalues"][:len(expect)]
dev = max(abs(x - y) for x, y in zip(sorted(got), expect))
print(f"control 1: unmoved level 1, full-space solver vs the block lines with multiplicities ({len(expect)} values): "
      f"largest difference {dev:.1e} -> {'PASS' if dev < 1e-8 and len(expect) == 135 else 'FAIL'}")
for tag, d in (("level 1", m1), ("V2w", m2)):
    print(f"  moved {tag}: {d['info']}; smallest gap between groups {min(d['gaps']):.4f}; LU nnz {d['solve']['lu_nnz']}, "
          f"factorisation {d['solve']['factor_seconds']:.0f}s")
print()
f1 = {c["smooth"]: c for c in m1["flat"]}; f2 = {c["smooth"]: c for c in m2["flat"]}
rat = {s: f1[s]["mean_error"] / f2[s]["mean_error"] for s in (4, 9)}
print("control 2 (s = 0, moved meshes): flat errors level 1 -> V2w: " + ", ".join(
    f"{s}: {f1[s]['mean_error']:+.6f} -> {f2[s]['mean_error']:+.6f} (ratio {rat[s]:.2f})" for s in (4, 9))
    + f" -> {'PASS' if all(v >= 3 for v in rat.values()) else 'FAIL'} (registered: ratio >= 3)")
print()
g1 = {c["smooth"]: c for c in m1["groups"]}; g2 = {c["smooth"]: c for c in m2["groups"]}; gu = {c["smooth"]: c for c in u1["groups"]}
print("s = 1/2, cluster means (error against smooth) and spreads")
print(f"{'smooth':>6} {'mult':>4} | {'unmoved L1':>12} | {'moved L1':>12} {'spread':>9} | {'moved V2w':>12} {'spread':>9} | ratio L1/V2w")
for s, m in [(c["smooth"], c["mult"]) for c in m1["groups"]]:
    r = g1[s]["mean_error"] / g2[s]["mean_error"]
    print(f"{s:6.1f} {m:4d} | {gu[s]['mean_error']:+12.6f} | {g1[s]['mean_error']:+12.6f} {g1[s]['spread']:9.2e} | "
          f"{g2[s]['mean_error']:+12.6f} {g2[s]['spread']:9.2e} | {r:7.2f}")
print()
ra = {s: g1[s]["mean_error"] / g2[s]["mean_error"] for s in (-2.0, 1.0)}
print(f"R1-a: the errors at -2 and 1 fall by at least 3 from level 1 to V2w: {all(v >= 3 for v in ra.values())} "
      f"(ratios {ra[-2.0]:.2f}, {ra[1.0]:.2f})")
mx = max(abs(c["mean_error"]) for c in m2["groups"])
print(f"R1-b: on moved V2w the largest cluster-mean error is below 0.05: {mx < 0.05} (largest {mx:.5f})")
split = all(g1[s]["spread"] > 1e-6 and g2[s]["spread"] > 1e-6 for s in g1 if g1[s]["mult"] > 1)
shrink = all(g2[s]["spread"] < g1[s]["spread"] for s in g1 if g1[s]["mult"] > 1)
print(f"R1-c: the clusters split on the moved meshes and their spreads shrink from level 1 to V2w: {split and shrink} "
      f"(split {split}, shrink {shrink})")
