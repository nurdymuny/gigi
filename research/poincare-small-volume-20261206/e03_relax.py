"""Relax the condensed 18-dim critical point in the full homogeneous + sector-12 field space (126 real coordinates):
exact energy by quadrature, exact gradient <F . L_x>. Reports the gradient in the omitted 108 directions at the
start and where BFGS goes."""
import json
import numpy as np
from pathlib import Path
from scipy.optimize import minimize
import e03_potential as P
import e03_fullhess as FH

S, soft = FH.S, FH.soft
N = len(S.W)
D, dD = FH.directions()
PAIRS = FH.PAIRS


def unpack(y):
    M = y[:9].reshape(3, 3)
    psi = y[9:].reshape(3, 3, 13)
    return M, psi


def E_and_grad(y):
    M, psi = unpack(y)
    F = P.curvature(S, M, psi, 1.0)
    a, da = P.field(S, psi, 1.0)
    A = 2 * M[None] + a
    e = float((S.W * 0.5 * sum((F[p] ** 2).sum(-1) for p in F)).sum())
    g = np.zeros(len(D))
    for p, (i, j) in enumerate(PAIRS):
        v = dD[:, :, i, j] - dD[:, :, j, i] + np.cross(A[None, :, i], D[:, :, j]) + np.cross(D[:, :, i], A[None, :, j])
        for k in range(3):
            if P.EPS[i, j, k]:
                v = v - 2 * P.EPS[i, j, k] * D[:, :, k]
        g += np.einsum("n,nc,anc->a", S.W, F[(i, j)], v)
    return e, g


def main():
  crit = json.load(open(str(Path(__file__).resolve().parent / "crit_t1.json")))
  out = []
  for c in crit:
      if c["psi_norm"] < 1:
          continue
      z = np.array(c["z"])
      y0 = np.r_[z[:9], soft @ z[9:]]
      e0, g0 = E_and_grad(y0)
      Psoft = np.zeros((126, 126)); Psoft[:9, :9] = np.eye(9); Psoft[9:, 9:] = soft @ soft.T
      g_slow = np.linalg.norm(Psoft @ g0); g_fast = np.linalg.norm(g0 - Psoft @ g0)
      r = minimize(E_and_grad, y0, jac=True, method="BFGS", options=dict(gtol=1e-8, maxiter=4000))
      M, psi = unpack(r.x)
      y = r.x
      row = dict(start_energy=e0, grad_slow=g_slow, grad_fast=g_fast, relaxed_energy=r.fun, relaxed_grad=float(np.linalg.norm(r.jac)),
                 relaxed_M_singular=sorted(np.linalg.svd(M, compute_uv=False).round(4).tolist()),
                 relaxed_psi_norm=float(np.linalg.norm(psi)), relaxed_soft_fraction=float(np.linalg.norm(soft.T @ y[9:]) ** 2 / max(np.linalg.norm(y[9:]) ** 2, 1e-30)),
                 iterations=r.nit, status=r.message)
      print(row, flush=True)
      out.append(row)
  json.dump(out, open(str(Path(__file__).resolve().parent / "relax_t1.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
