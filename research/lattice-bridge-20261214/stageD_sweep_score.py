"""The all-blocks sweep, scored from the receipts (reads JSON only). Registration: lattice-stageD-sweep-registration."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
runs = {m: json.load(open(HERE / f"stageD_sweep_level{m}.json")) for m in ("1", "2w")}
for m, R in runs.items():
    B = R["blocks"]
    inv = max(b.get("invariance", 0.0) for b in B)
    indep = all(b.get("constraints_independent", True) for b in B)
    cert = all(c["certified"] for b in B for c in b["counts"])
    match = all(b.get("counts_match", True) for b in B)
    lines = sum(len([x for x in b["lines"] if x < 19.5]) for b in B)
    print(f"level {m}: blocks {len(B)}; S0 invariance residual <= {inv:.1e}, constraints independent {indep}; "
          f"S1 every count certified {cert} and equal to the smooth prediction {match}; lines below 19.5: {lines} (smooth: 14)")
print("lines below 19.5, by block: lattice (error against smooth) on level 1 and V2w, and the ratio of the errors")
L1 = {b["block"]: b for b in runs["1"]["blocks"]}; L2 = {b["block"]: b for b in runs["2w"]["blocks"]}
for name in L1:
    p = L1[name].get("predicted_lines", [])
    p = [x for x in p if x < 19.5]
    if not p:
        continue
    a = [x for x in L1[name]["lines"] if x < 19.5]; b = [x for x in L2[name]["lines"] if x < 19.5]
    for k, s in enumerate(p):
        e1, e2 = a[k] - s, b[k] - s
        print(f"  {name:6s} smooth {s:7.3f}: level 1 {a[k]:10.6f} ({e1:+.5f}), V2w {b[k]:10.6f} ({e2:+.5f}), |e1|/|e2| {abs(e1) / abs(e2):6.2f}")
