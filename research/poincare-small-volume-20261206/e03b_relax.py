"""E0.3 second order: relax the sector-0+12 local minimum with sectors 20 and 24 free (540 real coordinates).

1. Map the saved sector-0+12 minimum into the new quadrature's basis: both bases span the same 13 real functions,
   so the change of basis is orthogonal; it is computed on the old (exact, degree <= 48) rule.
2. Check the mapped start reproduces E = 377.6216... with sectors 20 and 24 at zero.
3. L-BFGS-B on the exact energy and adjoint gradient. Report the trajectory, the end state's energy, gradient,
   per-sector norms, the fraction in the soft multiplet, and its homogeneous part.
4. The lowest Hessian eigenvalues at the end state, by Lanczos on finite-difference Hessian-vector products.
Writes e03b_relax.json and y540_end.npy."""
import json
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.sparse.linalg import LinearOperator, eigsh

import e03_potential as P
import e03b_sectors as B

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    t0 = time.time()
    S = B.Sectors(ROOT)
    old = P.Sector12(ROOT)
    print("setup", round(time.time() - t0), "s; orthonormality", S.orthonormality(), flush=True)
    c = np.vdot(old.u, S.u[12])                       # u_new = c u_old, |c| = 1
    assert abs(abs(c) - 1) < 1e-9
    h_new_on_old = np.real(np.conj(c) * old.g @ S.wr[12])
    O = h_new_on_old.T @ (old.W[:, None] * old.h)     # h_old = h_new O  (on the exact old rule)
    assert np.abs(O @ O.T - np.eye(13)).max() < 1e-10
    d = json.loads((HERE / "relaxed_point_t1.json").read_text())
    y126 = np.array(d["y"])
    y = np.zeros(S.n)
    y[:9] = y126[:9]
    psi_old = y126[9:].reshape(3, 3, 13)
    y[S.offsets[12]:S.offsets[12] + S.dim[12]] = np.einsum("rs,ics->icr", O, psi_old).ravel()
    E0, g0 = S.energy_grad(y)
    o = S.offsets
    start = dict(energy=E0, saved_energy=d["energy"], grad_0_12=float(np.linalg.norm(g0[:o[20]])),
                 grad_20=float(np.linalg.norm(g0[o[20]:o[24]])), grad_24=float(np.linalg.norm(g0[o[24]:])))
    print("start", start, flush=True)
    assert abs(E0 - d["energy"]) < 1e-8 * d["energy"], "mapped start does not reproduce the saved energy"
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
    soft = np.load(HERE / "soft_basis.npy")
    psi12_old_basis = np.einsum("rs,icr->ics", O, psi[12]).ravel()
    soft_frac = float(np.linalg.norm(soft.T @ psi12_old_basis) ** 2 / max(np.linalg.norm(psi12_old_basis) ** 2, 1e-300))
    end = dict(energy=E, grad=float(np.linalg.norm(g)), iterations=r.nit, message=str(r.message),
               M_singular=sorted(np.linalg.svd(M, compute_uv=False).round(5).tolist()), det_M=float(np.linalg.det(M)),
               norms={str(j): float(np.linalg.norm(psi[j])) for j in S.js}, soft_fraction_of_sector12=soft_frac)
    print("end", end, flush=True)
    np.save(HERE / "y540_end.npy", ye)
    # lowest Hessian eigenvalues by Lanczos on finite-difference Hessian-vector products
    h = 1e-5

    def Hv(v):
        v = np.asarray(v).ravel()
        nv = np.linalg.norm(v)
        if nv == 0:
            return np.zeros_like(v)
        u = v / nv
        return nv * (S.energy_grad(ye + h * u)[1] - S.energy_grad(ye - h * u)[1]) / (2 * h)
    lowest = None
    if E > 1e-6:
        Lop = LinearOperator((S.n, S.n), matvec=Hv, dtype=float)
        lowest = sorted(eigsh(Lop, k=12, which="SA", tol=1e-6, maxiter=600, return_eigenvectors=False).tolist())
        print("lowest Hessian eigenvalues", lowest, flush=True)
    out = dict(start=start, end=end, lowest_hessian=lowest, trajectory=[x for x in traj if x],
               seconds=round(time.time() - t0))
    (HERE / "e03b_relax.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
