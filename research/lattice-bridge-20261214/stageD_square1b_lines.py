"""Stage D, square 1b: per-line changes, read from the receipt (computes nothing new).
Which individual line moves by a certified amount when the background is relaxed? The centre and split changes are
scored in stageD_square1b_score.py; this prints each line's two enclosures and whether they are disjoint.
usage: python3 research/lattice-bridge-20261214/stageD_square1b_lines.py
"""
import json
from pathlib import Path

R = json.load(open(Path(__file__).resolve().parent / "stageD_square1b_level1.json"))
for k, name in enumerate(("lower line", "upper line")):
    a, b = R["control"]["enclosures"][k]["interval"], R["relaxed"]["enclosures"][k]["interval"]
    lo, hi = b[0] - a[1], b[1] - a[0]
    print(f"{name}: control [{a[0]:.10f}, {a[1]:.10f}], relaxed [{b[0]:.10f}, {b[1]:.10f}]; change in [{lo:+.3e}, {hi:+.3e}]; "
          f"point estimate {R['relaxed']['lines'][k] - R['control']['lines'][k]:+.3e}; "
          f"{'certified increase' if lo > 0 else ('certified decrease' if hi < 0 else 'not certified (enclosures overlap)')}")
