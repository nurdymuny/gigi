"""A priori bound for the high sectors (Paper B, 'All sectors at the round metric'). Added after review on
12 December 2026; NOT a registered computation. Writes reg1_apriori.json.

Two sets of constants, both in floating point (not certified):
1. Along the t = 1 instanton: sup_r ||V(M(r))|| and sup_r ||K_j'(r)|| = sup_r ||V(M'(r))||, where
   V(M) = K_j(M) - K_j(0) is the connection term. V does not act on the spin factor, so its norm is the
   same in every sector; that is checked at several sectors.
2. Along the round path K_s = K_theta + s V (Proposition, Paper B): ||K_alpha - K_theta|| per sector and
   the smallest |eigenvalue| of K_theta, for the Weyl argument that no eigenvalue crosses zero in j >= 12.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f2_spectral_flow as F2  # noqa: E402
import reg1_regularity as R  # noqa: E402


def opnorm(A):
    return float(np.abs(np.linalg.eigvalsh(A)).max())


def main():
    t0 = time.time()
    t = 1.0
    M, lam, tc = R.instanton(t)
    Z = np.zeros((3, 3))
    taus = np.linspace(-20, 20, 4001)
    V = lambda j, Mx: R.Kop(j, Mx, t) - R.Kop(j, Z, t)  # noqa: E731
    supV = max(opnorm(V(0, M(r))) for r in taus)
    supKp = max(opnorm(V(0, R.Bflow(M(r), t))) for r in taus)
    probe = [M(r) for r in (-3.0, 0.3, 4.0)]
    jind = {str(j): [opnorm(V(j, P)) for P in probe] for j in (0, 1, 3, 12, 20)}
    spread = max(abs(a - b) for vals in zip(*jind.values()) for a in vals for b in vals)
    gaps = {}
    for j in (12, 20, 24, 30, 32, 36):
        gaps[str(j)] = dict(min_abs_eig_along_path=min(float(np.abs(np.linalg.eigvalsh(R.Kop(j, M(r), t))).min())
                                                      for r in taus[::40]), lower_bound=j - supV)
    j0 = int(np.ceil(supV + np.sqrt(supKp)))
    path = {}
    for j in range(0, 37):
        Kt, Ka = F2.operator(j, 0.0), F2.operator(j, 1.0)
        path[str(j)] = dict(norm_Kalpha_minus_Ktheta=opnorm(Ka - Kt),
                            min_abs_eig_Ktheta=float(np.abs(np.linalg.eigvalsh(Kt)).min()))
    out = dict(registered=False, note="added after review; floating point, not certified", t=t,
               sup_norm_V_along_instanton=supV, sup_norm_Kprime_along_instanton=supKp,
               j_independence_probe=jind, j_independence_max_spread=spread,
               sector_gaps_along_instanton=gaps, sectors_closed_from=j0,
               closes_all_surviving_sectors_ge_12=bool((12 - supV) ** 2 > supKp),
               round_path=path,
               round_path_max_norm=max(v["norm_Kalpha_minus_Ktheta"] for v in path.values()),
               seconds=time.time() - t0)
    (HERE / "reg1_apriori.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("round_path", "j_independence_probe")}, indent=1))


if __name__ == "__main__":
    main()
