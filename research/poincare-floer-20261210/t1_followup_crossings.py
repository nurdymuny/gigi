"""Post-hoc diagnostic after T1 (not registered): locate every crossing of the alpha -> beta path at J_K = 36 on a
fine grid, using the cached beta coefficients and the T1/F3 construction. Writes t1_followup_crossings.json."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "poincare-small-volume-20261206")); sys.path.insert(0, str(HERE))
import e03_potential as P, f3_spectral_flow as F3
ROOT = HERE.parents[1]; JK = 36
if __name__ == "__main__":
    G2I = P.group_2i(ROOT)
    js = [j for j in F3.SURV if j <= JK]
    sectors = {j: F3.Sector(j, G2I) for j in js if j}
    _, Wb, a1, a2, ai, au = F3.hopf_rule(122, 31)
    for j in sectors: sectors[j].fit(sectors[j].g(a1, a2, ai, au), Wb)
    coef = np.load(HERE / "t1_beta_coef.npz")["coef"]
    D = 2 * JK + 30
    _, _, nf, Gram, Cd, Gb = F3.build(JK, sectors, coef, D + 2, D // 4 + 2)
    Ga = np.zeros((3, 3, nf, nf))
    for i in range(3): Ga[i, i] = 2 * Gram
    Ka, Kb = F3.kmat(Cd, Ga), F3.kmat(Cd, Gb)
    nneg = lambda s: int((np.linalg.eigvalsh((1 - s) * Ka + s * Kb) < -1e-9).sum())
    grid = np.linspace(0, 1, 401)
    counts = [nneg(s) for s in grid]
    cross = []
    for a in range(len(grid) - 1):
        if counts[a] != counts[a + 1]:
            lo, hi = grid[a], grid[a + 1]
            # each step of 0.0025 may hold more than one crossing: subdivide finely before bisecting
            sub = np.linspace(lo, hi, 51); sc = [nneg(s) for s in sub]
            for b in range(50):
                if sc[b] != sc[b + 1]:
                    l, h = sub[b], sub[b + 1]
                    for _ in range(30):
                        m = 0.5 * (l + h)
                        if nneg(m) == sc[b]: l = m
                        else: h = m
                    cross.append(dict(s=0.5 * (l + h), net_neg_to_pos=sc[b] - sc[b + 1]))
    out = dict(JK=JK, grid_points=len(grid), sf_alpha_to_beta=counts[0] - counts[-1], crossings=cross)
    (HERE / "t1_followup_crossings.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
