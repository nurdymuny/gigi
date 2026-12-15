"""Stage D, square 1b, post-hoc diagnostic (written after the level-1 result, committed before its own run; not scored).

Gate 1 certifies the relaxed point as a full critical point by symmetric criticality (a theorem plus a certified root).
This checks the same thing numerically and independently: the full gradient of the action at the relaxed background,
its symmetry blocks, and the doublet-gauge coupling there (2.38e-4 at the restricted midpoint). It reuses the committed
supplement's pipeline and criticality code unchanged, at the relaxed background rebuilt exactly as stageD_square1b.py
built it (same random seed for x, Newton root t~ read from the receipt).
usage: python stageD_square1b_diagnostic.py RECEIPT.json OUT.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageD_square1b as Q              # noqa: E402
import stageD_square1_supplement as SUP  # noqa: E402
import stageD_square1 as D               # noqa: E402
import stageB_measure as SB              # noqa: E402


def main(receipt, out):
    R = json.load(open(receipt))
    log = lambda m: print(m, flush=True)   # noqa: E731
    C = SB.Complex(1)
    bg0 = C.background(0.5)
    M1 = C.M1
    Mir = D.mirror_matrix(C, bg0)
    rng = np.random.default_rng(23)                                     # as in stageD_square1b.gate1
    y = Q.k_project(C, bg0, Q.k_project(C, bg0, rng.standard_normal(3 * C.nE), Mir), Mir)
    x = y / math.sqrt(float(y @ (M1 * y)))
    if float(SUP.gradient(C, bg0) @ x) > 0:
        x = -x
    tt = R["gate1"]["t_tilde"]
    bt = Q.curve_background(C, bg0, x, tt)
    log(f"rebuilt x: f'(0) = {float(SUP.gradient(C, bg0) @ x):+.6e} (receipt {R['gate1']['newton'][0][1]:+.6e}); t~ = {tt:.15e}")
    P = SUP.pipeline(C, bt, 1, log)
    crit = SUP.criticality(C, bt, P, log)
    json.dump(dict(t_tilde=tt, criticality=crit), open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
