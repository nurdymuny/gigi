"""POST HOC (not registered): is L1's |G*B| = 7e-12 at s = 0.8 eigenvector round-off?
Recompute the gauge-blind block with three fresh random class-sum combinations at s = 0.8, and report |G*B| relative to |G|.
Writes lattice_posthoc.json."""
import json
import numpy as np
import lattice as LT

L = LT.Lattice(); U = L.background(0.8); G = LT.gauge_map(L, U)
nG = np.linalg.norm(G, 2); out = []
for seed in (1, 2, 3):
    comps, _ = LT.isotypic(L, U, np.random.default_rng(seed))
    B = np.hstack([c["vecs"] for c in comps if c["blind"]])
    B, _ = np.linalg.qr(B)
    v = float(np.abs(G.T @ B).max()); out.append(dict(seed=seed, blind_total=int(B.shape[1]), GstarB=v, rel=v / nG))
    print(out[-1])
json.dump(dict(norm_G=nG, runs=out), open("lattice_posthoc.json", "w"), indent=1)
