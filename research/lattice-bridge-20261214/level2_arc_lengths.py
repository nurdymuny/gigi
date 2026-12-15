"""Link lengths on stage B's convention (geodesic arcs on S^3), levels 1 and 2 (V2: level 1 plus its link midpoints).
The registration draft quoted chord-length ratios; stage B used arcs. Geometry only.
usage: python3 research/lattice-bridge-20261214/level2_arc_lengths.py
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import level2_complex as L      # noqa: E402
import stageB_measure as SB     # noqa: E402

C1 = SB.Complex(1)
E1 = np.array(C1.edges)
P2 = L.midpoint_refine(C1.P, E1)
M2 = L.Mesh(P2, [tuple(q) for q in C1.P[:120]])
out = {}
for name, P, E in (("level 1", C1.P, E1), ("level 2", P2, M2.edges)):
    arc = np.arccos(np.clip(np.einsum("ea,ea->e", P[E[:, 0]], P[E[:, 1]]), -1, 1))
    ch = np.linalg.norm(P[E[:, 1]] - P[E[:, 0]], axis=1)
    out[name] = (arc, ch)
    print(f"{name}: {len(E)} links; arc max {arc.max():.6f}, mean {arc.mean():.6f}, min {arc.min():.6f}; chord max {ch.max():.6f}, mean {ch.mean():.6f}")
a1, c1 = out["level 1"]; a2, c2 = out["level 2"]
print(f"level 1 / level 2: arc max {a1.max() / a2.max():.4f}, arc mean {a1.mean() / a2.mean():.4f}; chord max {c1.max() / c2.max():.4f}, chord mean {c1.mean() / c2.mean():.4f}")
assert np.allclose(np.arccos(np.clip(np.einsum("ea,ea->e", C1.P[E1[:, 0]], C1.P[E1[:, 1]]), -1, 1)), C1.arc)
print("level-1 arcs agree with stage B's stored arcs")
