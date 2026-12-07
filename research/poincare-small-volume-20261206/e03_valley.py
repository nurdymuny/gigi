"""E0.3, the truncated 18-dim potential along the round valley M = lambda * 1 (computed): for each lambda, the lowest
local minimum over the soft coordinates psi with |psi| > 1 (BFGS from 40 random starts, |psi0| in [4, 14], exact
gradient), compared with psi = 0. Locates the spinodal (branch appears) and the crossing (branch becomes lower).
Writes e03_valley.json."""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize

import e03_poly as Q

HERE = Path(__file__).resolve().parent
T = dict(np.load(HERE / "poly_t1.npz"))
T["quad"] = [(a, b) for a in range(18) for b in range(a, 18)]
V = Q.Poly(T)


def condensed(lam, seed):
    rng = np.random.default_rng(seed)
    zM = lam * np.eye(3).ravel()
    f = lambda c: V.value(np.r_[zM, c])  # noqa: E731
    g = lambda c: V.grad(np.r_[zM, c])[9:]  # noqa: E731
    e0 = f(np.zeros(9))
    best = None
    for _ in range(40):
        x0 = rng.normal(size=9)
        x0 *= rng.uniform(4, 14) / np.linalg.norm(x0)
        r = minimize(f, x0, jac=g, method="BFGS", options=dict(gtol=1e-10, maxiter=3000))
        if np.linalg.norm(r.x) > 1 and np.linalg.norm(g(r.x)) < 1e-6 and (best is None or r.fun < best[0]):
            best = (r.fun, r.x)
    return (None, None) if best is None else (best[0] - e0, float(np.linalg.norm(best[1])))


def main():
    rows = []
    for k, lam in enumerate(np.round(np.arange(2.40, 4.01, 0.04), 4)):
        d, n = condensed(float(lam), 1000 + k)
        rows.append(dict(lam=float(lam), condensed_minus_valley=d, psi_norm=n))
        print(rows[-1], flush=True)
    exist = [r["lam"] for r in rows if r["condensed_minus_valley"] is not None]
    lower = [r for r in rows if r["condensed_minus_valley"] is not None and r["condensed_minus_valley"] < 0]
    above = [r for r in rows if r["condensed_minus_valley"] is not None and r["condensed_minus_valley"] >= 0]
    cross = None
    if lower and above:
        a, b = max(above, key=lambda r: r["lam"]), min(lower, key=lambda r: r["lam"])
        cross = a["lam"] + (b["lam"] - a["lam"]) * a["condensed_minus_valley"] / (a["condensed_minus_valley"] - b["condensed_minus_valley"])
    out = dict(rows=rows, spinodal_between=[max([r["lam"] for r in rows if r["lam"] < min(exist)], default=None), min(exist)],
               crossing_linear_interpolation=cross, psi_zero_instability=36 / 11)
    print(out["spinodal_between"], cross)
    (HERE / "e03_valley.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
