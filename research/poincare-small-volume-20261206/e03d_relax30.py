"""E0.3 third order: add sector 30 (spin 15, one 2I invariant, 279 real coordinates) and relax from the 540-dim end point.

Quadrature: 122 x 122 x 31 = 461,404 points, exact to degree 120, which bounds |F|^2 for fields up to spin 15.
1. Map y540_end.npy into the new bases. Each sector's basis is orthonormal on both rules and spans the same j+1 real
   functions, so the change of basis is orthogonal; it is computed on the new rule, which is exact for both.
   u_new = c u_old with |c| = 1, so g_old = c g_new and h_old = Re(c g_new w_old).
2. Check the mapped start reproduces E = 0.1555613530276828 with sector 30 at zero.
3. L-BFGS-B on the exact energy and adjoint gradient; report energy, gradient, per-sector norms, the soft fraction.
Writes e03d_relax30.json and y819_end.npy. The Hessian is a separate step (e03e_fullhess819.py)."""
import json
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

import e03b_sectors as B

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD_E = 0.1555613530276828


def main():
    t0 = time.time()
    old = B.Sectors(ROOT)                                           # 540-dim object, 98 x 98 x 25
    S = B.Sectors(ROOT, js=(12, 20, 24, 30), n_xi=122, n_u=31)
    print("setup", round(time.time() - t0), "s; orthonormality", S.orthonormality(), flush=True)
    y_old = np.load(HERE / "y540_end.npy")
    assert abs(old.energy_grad(y_old)[0] - OLD_E) < 1e-12
    y = np.zeros(S.n)
    y[:9] = y_old[:9]
    _, psi_old = old.split(y_old)
    for j in (12, 20, 24):
        c = np.vdot(old.u[j], S.u[j])
        assert abs(abs(c) - 1) < 1e-9
        h_old_on_new = np.real(c * S.g[j] @ old.wr[j])               # old basis on the new (exact) rule
        O = S.h[j].T @ (S.W[:, None] * h_old_on_new)                # h_old = h_new O
        assert np.abs(O @ O.T - np.eye(j + 1)).max() < 1e-9, j
        y[S.offsets[j]:S.offsets[j] + S.dim[j]] = np.einsum("rs,ics->icr", O, psi_old[j]).ravel()
    del old
    E0, g0 = S.energy_grad(y)
    o = S.offsets
    start = dict(energy=E0, saved_energy=OLD_E, grad_old_sectors=float(np.linalg.norm(g0[:o[30]])),
                 grad_30=float(np.linalg.norm(g0[o[30]:])))
    print("start", start, flush=True)
    assert abs(E0 - OLD_E) < 1e-9, "mapped start does not reproduce the 540-dim energy"
    traj = []

    def cb(yk):
        if len(traj) % 25 == 0:
            e, g = S.energy_grad(yk)
            traj.append(dict(iter=len(traj), energy=e, grad=float(np.linalg.norm(g))))
            print(traj[-1], flush=True)
        else:
            traj.append(None)
    r = minimize(S.energy_grad, y, jac=True, method="L-BFGS-B", callback=cb,
                 options=dict(maxiter=20000, maxcor=50, ftol=1e-15, gtol=1e-9))
    ye = r.x
    E, g = S.energy_grad(ye)
    M, psi = S.split(ye)
    end = dict(energy=E, grad=float(np.linalg.norm(g)), iterations=int(r.nit), message=str(r.message),
               M_singular=np.round(np.linalg.svd(M, compute_uv=False), 5).tolist(),
               norms={str(j): float(np.linalg.norm(psi[j])) for j in S.js})
    print("end", end, flush=True)
    np.save(HERE / "y819_end.npy", ye)
    (HERE / "e03d_relax30.json").write_text(json.dumps(dict(start=start, end=end, trajectory=[x for x in traj if x],
                                                             seconds=round(time.time() - t0)), indent=1) + "\n")


if __name__ == "__main__":
    main()
