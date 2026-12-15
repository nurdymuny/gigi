"""Post hoc (after the stage B run): B2 rescored with correct matching between levels.

stageB_measure.py's score() matched level-0 and level-1 clusters through a dictionary keyed by (j, r). At s = 0.2 and 0.35
the two (2,1) clusters share that key, so the dictionary kept only the upper one, and the lower cluster was compared with
the upper cluster's lattice value: two false misses. Here clusters with the same (j, r) are matched in order of their
smooth values, which identifies them uniquely. Everything else (errors, the 2.06 target, tau = 0.02, 18 of 23) is the
registered rule, unchanged. Reads stageB_measure.json; computes nothing new.
usage: python research/lattice-bridge-20261214/stageB_b2_corrected.py
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
d = json.load(open(HERE / "stageB_measure.json"))
r0, r1 = d["levels"]["0"], d["levels"]["1"]
TARGET, TAU = 2.06, 0.02
hmax = r0["h_max"] / r1["h_max"]; hmean = r0["h_mean"] / r1["h_mean"]
rows = []
for s in ("0.20", "0.35", "0.50"):
    def keyed(groups):
        out = {}
        for g in sorted((g for g in groups if g["in_eight"]), key=lambda g: g["smooth"]):
            k = (g["j"], g["r"])
            out.setdefault(k, []).append(g)
        return out
    k0, k1 = keyed(r0["per_s"][s]["groups"]), keyed(r1["per_s"][s]["groups"])
    for k, lst in k0.items():
        for i, g in enumerate(lst):
            h = k1.get(k, [None] * (i + 1))[i]
            e0 = max(abs(x - g["smooth"]) for x in g["lattice"])
            if h is None or h["named_lines"] is None:
                rows.append((s, k, g["content"], g["smooth"], e0, None, None, False)); continue
            assert abs(h["smooth"] - g["smooth"]) < 1e-9
            e1 = max(abs(x - h["smooth"]) for x in h["lattice"])
            ratio = e0 / e1
            ok = (e1 <= TAU) if e0 <= TAU else (ratio >= TARGET)
            rows.append((s, k, g["content"], g["smooth"], e0, e1, ratio, ok))
rows.sort(key=lambda r: (r[0], r[3]))
print(f"h ratios: max {hmax:.4f}, mean {hmean:.4f}")
for s, k, c, sm, e0, e1, ratio, ok in rows:
    print(f"   s={s} ({k[0]},{k[1]:g}) {c:6s} smooth {sm:9.5f}  e0 {e0:.5f}  e1 {e1:.5f}  ratio {ratio:6.2f}  "
          f"p_max {math.log(ratio) / math.log(hmax):5.2f}  p_mean {math.log(ratio) / math.log(hmean):5.2f}  {'pass' if ok else 'MISS'}")
n = len(rows); npass = sum(r[-1] for r in rows)
strict = [r for r in rows if not (r[0] == "0.50" and r[2] in ("4sx2", "5x1"))]
ratios = sorted(r[6] for r in rows)
print(f"B2 corrected: {npass} of {n} pass (needed 18); strict count {sum(r[-1] for r in strict)} of {len(strict)}; "
      f"ratio range {ratios[0]:.2f} to {ratios[-1]:.2f}, median {ratios[len(ratios) // 2]:.2f}")
