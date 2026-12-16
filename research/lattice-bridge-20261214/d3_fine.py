import sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import d3_wellcentred as W
C1, M1, els = W.level1()
lab1, rev, orient = W.oriented_link_orbits(M1)
plab = W.LC.orbits([M1.vmap[s][k] for s in ("L", "R") for k in range(120)], M1.n)
sizes = {int(o): int((plab == o).sum()) for o in np.unique(plab)}
name = {o: {120: "V", 600: "C", 720: "E"}[n] for o, n in sizes.items()}
for o in (0, 24, 7700):
    e = int(np.where(lab1 == o)[0][0]); a, b = M1.edges[e]
    if orient[e] < 0: a, b = b, a
    print(f"orbit {o}: alpha is measured from {name[int(plab[a])]} toward {name[int(plab[b])]}", flush=True)
best = None
for a24 in np.round(np.arange(0.60, 0.701, 0.01), 3):
    Q = W.quality(W.refine(M1, lab1, orient, {24: float(a24)}), els)
    print(f"alpha_VC {a24}: manifold {Q.get('ok')}, min barycentric {Q.get('min_bary', float('nan')):.4f}, outside {Q.get('outside')}, tets {Q.get('tets')}" + (f" ({Q['why']})" if 'why' in Q else ""), flush=True)
    if Q.get("ok") and (best is None or Q["min_bary"] > best[1]):
        best = (float(a24), Q["min_bary"])
print("best 1D:", best, flush=True)
from scipy.optimize import minimize
def f(x):
    al = {0: float(x[0]), 24: float(x[1]), 7700: float(x[2])}
    Q = W.quality(W.refine(M1, lab1, orient, al), els)
    v = Q["min_bary"] if Q.get("ok") else -1.0
    print(f"  alpha VE {x[0]:.4f} VC {x[1]:.4f} EC {x[2]:.4f}: min barycentric {v:.4f}, tets {Q.get('tets')}", flush=True)
    return -v
x0 = np.array([0.5, best[0], 0.5])
simplex = np.array([x0, x0 + [0.02, 0, 0], x0 + [0, 0.01, 0], x0 + [0, 0, 0.02]])
r = minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=60, initial_simplex=simplex, xatol=1e-3, fatol=1e-5))
print(f"best 3D: alpha VE {r.x[0]:.4f}, VC {r.x[1]:.4f}, EC {r.x[2]:.4f}: min barycentric {-r.fun:.4f}", flush=True)
