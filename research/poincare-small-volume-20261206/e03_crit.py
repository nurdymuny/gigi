"""Critical points of the truncated 18-dimensional potential at t = 1 (computed): Newton/LM root-finding on the exact
gradient from many random starts in |z| <= 16, deduplicated by energy and |psi|; Morse index from the Hessian with
the three directions of the diagonal SO(3) (an exact symmetry at t = 1) counted separately."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import root, minimize
import e03_poly as Q

T = dict(np.load(str(Path(__file__).resolve().parent / "poly_t1.npz"))); T["quad"] = [(a, b) for a in range(18) for b in range(a, 18)]
V = Q.Poly(T)
rng = np.random.default_rng(7)


def hess(z):
    return V.hess(z, h=1e-5)


found = []
for s in range(1500):
    z0 = rng.normal(size=18)
    z0 *= rng.uniform(0.2, 16) / np.linalg.norm(z0)
    r = root(V.grad, z0, jac=hess, method="lm", options=dict(xtol=1e-13, maxiter=4000))
    z = r.x
    g = np.linalg.norm(V.grad(z))
    if g > 1e-7 * max(1.0, abs(V.value(z))) or np.linalg.norm(z) > 40:
        continue
    e = V.value(z)
    ev = np.linalg.eigvalsh(hess(z))
    scale = max(1.0, np.abs(ev).max())
    neg = int((ev < -1e-6 * scale).sum()); zero = int((np.abs(ev) <= 1e-6 * scale).sum())
    key = (round(e, 4), round(float(np.linalg.norm(z[9:])), 3), round(float(np.linalg.norm(z[:9])), 3))
    if not any(abs(f["energy"] - e) < 1e-4 * max(1, abs(e)) and abs(f["psi_norm"] - key[1]) < 1e-3 and abs(f["M_norm"] - key[2]) < 1e-3 for f in found):
        found.append(dict(energy=e, psi_norm=key[1], M_norm=key[2], index=neg, zero_modes=zero,
                          M_singular_values=sorted(np.linalg.svd(z[:9].reshape(3, 3), compute_uv=False).round(5).tolist()),
                          det_M=float(np.linalg.det(z[:9].reshape(3, 3))), z=z.tolist()))
found.sort(key=lambda f: (f["energy"], f["psi_norm"]))
for f in found:
    print(f"E={f['energy']:12.5f} |psi|={f['psi_norm']:7.3f} |M|={f['M_norm']:7.3f} index={f['index']} zero={f['zero_modes']} svM={f['M_singular_values']} detM={f['det_M']:+.4f}")
json.dump(found, open(str(Path(__file__).resolve().parent / "crit_t1.json"), "w"), indent=1)
print(len(found), "distinct critical points")
