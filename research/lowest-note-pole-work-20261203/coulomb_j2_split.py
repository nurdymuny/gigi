#!/usr/bin/env python3
"""coulomb_j2_split.py

Where the j = 2 Coulomb term of finite_dk.py comes from, at the sourced centre (t = 3, s = 1.15).
  C_u(j=2) = (3/2)(j+1) sum_n sum_g |<g| (d_u Gamma)^T |n>|^2 / (nu_g w_n),   Gamma^T Gamma g = nu_g g,   K n = mu_n n on the slice
1. C_u(j=2) split by eigenvalue nu_g of Gamma^T Gamma and by slice mode n, for Helike and breathing;
2. the lowest eigenvalue of Gamma^T Gamma in the sectors j = 0..4 along the ray M = s M_MC (the centre is s = 1.15; s = 1 is the flat connection).
usage: python coulomb_j2_split.py centre_force.json
"""
import json, math, sys
import numpy as np
import fast_blocks as fb, six_shapes_check as ssc

T, S0 = 3.0, 1.15; E3 = fb.EPS


def main(fjson):
    R = json.load(open(fjson)); M0 = np.array(R["M0"]); uC = np.array(R["uC"]); ev, U = np.linalg.eigh(4*np.asarray(ssc.Model(ssc.lie_su2(), T, 1.0, S0).hessV(M0/2)).reshape(9, 9)); uH = U[:, 3].reshape(3, 3)
    MC = 2*np.diag([1/math.sqrt(T), 1.0, 1.0]); print("centre minus 1.15 M_MC: %.1e" % float(np.abs(M0 - S0*MC).max()))
    j = 2; d = j + 1; Gam = fb.gauge(M0, T, j); r = Gam.shape[1]; Q, _ = np.linalg.qr(Gam, mode="complete"); N = Q[:, r:]; L = fb.curl(M0, T, j); Bf, _ = fb.magnetic(M0, T)
    G9 = np.einsum("ic,ijk,abc->jakb", Bf, E3, E3).reshape(9, 9); H = L.conj().T @ L + np.kron(G9, np.eye(d)); K = N.conj().T @ H @ N; mu, V = np.linalg.eigh(0.5*(K + K.conj().T)); om = np.sqrt(mu); nu, Gv = np.linalg.eigh(Gam.conj().T @ Gam)
    print("j = 2: eigenvalues of Gamma^T Gamma %s" % np.round(nu, 5).tolist()); print("j = 2: slice eigenvalues %s" % np.round(mu, 4).tolist())
    for name, u in (("Helike", uH), ("breathing", uC)):
        g9 = np.einsum("kb,abc->kac", u, E3).reshape(9, 3); amp = np.abs(Gv.conj().T @ (np.kron(g9, np.eye(d)).conj().T @ N @ V))**2; term = 1.5*d*amp/nu[:, None]/om[None, :]
        print("%-9s C(j=2) = %.5f | from nu = %.5f: %.5f, from the other eigenvalues: %.5f | by slice mode: %s" % (name, term.sum(), nu[0], term[0].sum(), term[1:].sum(), np.round(term.sum(0), 4).tolist()))
    for s in (1.0, 1.01, 1.05, 1.10, 1.15, 1.20, 1.30):
        low = [float(np.linalg.eigvalsh(fb.gauge(s*MC, T, jj).conj().T @ fb.gauge(s*MC, T, jj))[0]) for jj in range(5)]
        print("s = %.2f: lowest eigenvalue of Gamma^T Gamma for j = 0..4: %s%s" % (s, np.round(low, 5).tolist(), "" if s == 1 else "   j = 2 value / (s-1)^2 = %.4f" % (low[2]/(s - 1)**2)))


if __name__ == "__main__":
    main(sys.argv[1])
