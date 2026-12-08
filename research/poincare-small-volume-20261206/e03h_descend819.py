"""E0.3: continue downhill from y819_end.npy, which the full Hessian (e03e_fullhess819.json) shows is a shallow
saddle: six negative eigenvalues (-0.00488 x3, -0.00263 x3) beyond the six symmetry zeros, gradient 9e-7.
Step along the most negative eigenvector (both signs, step 0.05 in coordinate norm), keep the lower energy, relax by
L-BFGS-B, repeat until the step no longer lowers the energy. Reports energy, gradient and the CS value (e03f_cs) after
each round. Writes y819_descended.npy and e03h_descend819.json."""
import json
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

import e03b_sectors as B
import e03f_cs as C

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    t0 = time.time()
    S = B.Sectors(ROOT, js=(12, 20, 24, 30), n_xi=122, n_u=31)
    y = np.load(HERE / "y819_end.npy")
    H = np.load(HERE / "hess819.npy")
    w, V = np.linalg.eigh(H)
    E = S.energy_grad(y)[0]
    rows = [dict(round=0, energy=E, CS120=120 * C.cs(S, y), lowest_eig=float(w[0]))]
    print(rows[-1], flush=True)
    for rnd in range(1, 6):
        v = V[:, 0]
        cands = []
        for sgn in (1, -1):
            r = minimize(S.energy_grad, y + sgn * 0.05 * v, jac=True, method="L-BFGS-B",
                         options=dict(maxiter=20000, maxcor=50, ftol=1e-16, gtol=1e-10))
            cands.append((r.fun, r.x, sgn, r.nit))
        Enew, ynew, sgn, nit = min(cands, key=lambda c: c[0])
        g = S.energy_grad(ynew)[1]
        rows.append(dict(round=rnd, sign=sgn, iterations=nit, energy=float(Enew), grad=float(np.linalg.norm(g)),
                         CS120=120 * C.cs(S, ynew), seconds=round(time.time() - t0)))
        print(rows[-1], flush=True)
        if Enew > E - 1e-9:
            break
        y, E = ynew, Enew
        np.save(HERE / "y819_descended.npy", y)
        # cheap curvature probe along the old negative directions (Rayleigh quotients by finite differences)
        h = 1e-5
        q = []
        for k in range(6):
            vk = V[:, k]
            hv = (S.energy_grad(y + h * vk)[1] - S.energy_grad(y - h * vk)[1]) / (2 * h)
            q.append(float(vk @ hv))
        rows[-1]["rayleigh_old_negative_dirs"] = q
        print("  curvature along the old negative directions:", np.round(q, 6).tolist(), flush=True)
        if min(q) > 0:
            break
        # rotate into the most negative of the probed directions for the next round
        V = V[:, [int(np.argmin(q))] + [i for i in range(V.shape[1]) if i != int(np.argmin(q))]]
    (HERE / "e03h_descend819.json").write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main()
