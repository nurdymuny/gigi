"""Sweep step 0: the 3x3 midpoint doublet on V2w, read from the receipts and set beside level 1 and V2 (reads JSON only)."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
W = json.load(open(HERE / "stageD_level2w.json"))
V2 = json.load(open(HERE / "stageD_level2.json"))
C_LO, D_LO = 0.0550898353, 0.0073873836                    # square 1 (level 1), certified lower bounds
idf = W["identification"]
print(f"V2w identification: controls {W['controls']['pass']}, I1 overlap {idf['I1_overlap']} (sin <= {W['angle']['bound']:.6f}), "
      f"I2 parities {idf['I2_parities']}, I3 counts {idf['I3_counts']} -> {idf['all']}")
for name, R in (("V2", V2), ("V2w", W)):
    c, ac, d = R["centre_error"], R["abs_centre_error"], R["split"]
    print(f"{name}: lines {R['lines'][0]:.10f}, {R['lines'][1]:.10f}; c in [{c[0]:.10f}, {c[1]:.10f}]; d in [{d[0]:.10f}, {d[1]:.10f}]; "
          f"level-1 lower / this upper: |c| {C_LO / ac[1]:.3f}, d {D_LO / d[1]:.3f}")
o, o2 = W["offshell"], V2["offshell"]
print(f"off-shell (reported): ||grad S|| V2w {o['grad_norm']:.4e} (V2 {o2['grad_norm']:.4e}); coupling V2w {o['coupling']:.4e} "
      f"(V2 {o2['coupling']:.4e}); coupling / split V2w {o['coupling_over_split']:.4f} (V2 {o2['coupling_over_split']:.4f})")
