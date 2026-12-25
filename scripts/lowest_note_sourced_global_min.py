"""Sanity check (not a proof): is the sourced background the unique global minimum, up to colour rotation, on
1 < s < (t+2)/(t+1)?  V = g^-2 V1(g q), so g = 1.  V1(p) = 1/2 |w o p - cof p|^2 - 1/2 sum_k src_k |p_k|^2."""
import numpy as np
from scipy.optimize import minimize
rng = np.random.default_rng(20261225)
def cof(p): return np.array([np.cross(p[1], p[2]), np.cross(p[2], p[0]), np.cross(p[0], p[1])])
def V1(x, t, s):
    p = x.reshape(3, 3); w = np.array([np.sqrt(t), 1/np.sqrt(t), 1/np.sqrt(t)])
    a = (1 - s) * (t - 2 * s); b = (1 - s) * ((1 - s) / t - s); src = np.array([a, b, b])
    return 0.5 * np.sum((w[:, None] * p - cof(p)) ** 2) - 0.5 * np.sum(src * np.sum(p * p, axis=1))
def grad(x, t, s, h=1e-7):
    g = np.zeros(9)
    for k in range(9):
        e = np.zeros(9); e[k] = h; g[k] = (V1(x + e, t, s) - V1(x - e, t, s)) / (2 * h)
    return g
for t in (1.5, 3.0, 6.0):
    smax = (t + 2) / (t + 1)
    for s in np.linspace(1.0, smax, 6)[1:-1]:
        pbg = s * np.diag([1 / np.sqrt(t), 1, 1]); Vbg = V1(pbg.ravel(), t, s)
        best, other = np.inf, []
        for trial in range(300):
            x0 = rng.normal(size=9) * rng.uniform(0.2, 2.5)
            r = minimize(V1, x0, args=(t, s), jac=lambda x, t=t, s=s: grad(x, t, s), method="BFGS", options={"gtol": 1e-10})
            p = r.x.reshape(3, 3); gram = p @ p.T
            in_orbit = np.allclose(np.sort(np.linalg.eigvalsh(gram)), np.sort(np.diag(pbg @ pbg.T)), atol=1e-6) and np.linalg.det(p) > 0
            best = min(best, r.fun)
            if not in_orbit and r.fun < Vbg + 1e-9: other.append(r.fun)
        print(f"t={t} s={s:.4f}: V_bg = {Vbg:+.8f}, lowest found = {best:+.8f}, gap to background {best - Vbg:+.1e}, "
              f"non-orbit points at or below V_bg: {len(other)}")
