#!/usr/bin/env python3
"""kinetic_formula_checks.py

Checks of the one-loop pole equation for a slow direction u at the sourced centre (t = 3, s = 1.15), before any new sum is computed.
  z^2 (1 - gamma C_u) = Omega_u^2 + gamma H_u + gamma [chi_u(0) - chi_u(z)]
  chi_u(z) = sum_j (j+1) sum_{n,m} |K'_nm|^2 (w_n + w_m) / (4 w_n w_m [(w_n + w_m)^2 - z^2])
  C_u      = (3/2) sum_j (j+1) sum_n Q_nn / w_n
  K' = N^T (d_u H) N - B - B^T,  B = N^T (d_u Gamma) (Gamma^T Gamma)^-1 Gamma^T H N,   Q = N^T (d_u Gamma) (Gamma^T Gamma)^-1 (d_u Gamma)^T N
1. restricted to the j = 2 and j = 4 clusters, the pair strength S = (j+1) |D|^2 / (8 mu) and the contact (3/2)(j+1) sum Q/w
   reproduce the values in the displaced-block receipt (centre_clusters), for Helike and breathing;
2. the pair kernel: (3/16) int_0^1 a (1-a) [a x + (1-a) y]^(-5/2) da = 1 / (4 sqrt(xy) (sqrt x + sqrt y)^3);
3. a proper-time cutoff of the zero-point energy, 1/2 sum w [erfc(sqrt(eps mu)) - exp(-eps mu)/sqrt(pi eps mu)] = A + B log(eps),
   gives the zeta value (mu R = 1) as A + psi(-1/2) B, on the closed-form spectrum of extractor_calibration.py;
4. in the frozen-vertex block at M*, the shift of the inputs that brings the gap to zero, and the coupling at which the gap vanishes at the centre.
usage: python kinetic_formula_checks.py centre_force.json centre_shift.json OUT.json
"""
import json, math, sys
import numpy as np
import mpmath as mp
from scipy import integrate, special
import fast_blocks as fb, six_shapes_check as ssc, centre_shift as cs, extractor_calibration as ec

T, S0 = 3.0, 1.15; E3 = fb.EPS
RECEIPT = {(2, "H"): (0.10029090044791072, 0.4692284913423634), (2, "C"): (0.0011911438226813484, 0.27355766329104103),
           (4, "H"): (0.0, 0.16362635979510315), (4, "C"): (3.4758244807000893, 0.0032289322691401072)}   # (strength, contact) from centre_clusters


def sector_full(M, j, u):
    """slice eigenvalues, K'_u in the eigenbasis (transported frame), diagonal of Q_u"""
    d = j + 1; Gam = fb.gauge(M, T, j); r = Gam.shape[1]; Q, _ = np.linalg.qr(Gam, mode="complete"); N = Q[:, r:]
    L = fb.curl(M, T, j); Bf, _ = fb.magnetic(M, T); G9 = np.einsum("ic,ijk,abc->jakb", Bf, E3, E3).reshape(9, 9)
    H = L.conj().T @ L + np.kron(G9, np.eye(d)); K = N.conj().T @ H @ N; mu, V = np.linalg.eigh(0.5*(K + K.conj().T)); c = np.array([2*math.sqrt(T), 2/math.sqrt(T), 2/math.sqrt(T)])
    D9 = np.einsum("kb,ikl,abc->ialc", u, E3, E3).reshape(9, 9); g9 = np.einsum("kb,abc->kac", u, E3).reshape(9, 3)
    dB = -c[:, None]*u + np.einsum("ijk,abc,ja,kb->ic", E3, E3, M, u); dG9 = np.einsum("ic,ijk,abc->jakb", dB, E3, E3).reshape(9, 9)
    dL = np.kron(D9, np.eye(d)); dH = dL.conj().T @ L + L.conj().T @ dL + np.kron(dG9, np.eye(d)); dGam = np.kron(g9, np.eye(d)); R = np.linalg.inv(Gam.conj().T @ Gam)
    B = N.conj().T @ dGam @ R @ Gam.conj().T @ H @ N; Kp = V.conj().T @ (N.conj().T @ dH @ N - B - B.conj().T) @ V; rho = dGam.conj().T @ N @ V
    return mu, Kp, np.real(np.diag(rho.conj().T @ R @ rho))


def root(fn, lo, hi):
    a = fn(lo)
    if a*fn(hi) > 0: return None
    for _ in range(80):
        mid = 0.5*(lo + hi); c = fn(mid)
        if a*c <= 0: hi = mid
        else: lo, a = mid, c
    return 0.5*(lo + hi)


def main(fjson, sjson, out):
    R = json.load(open(fjson)); S = json.load(open(sjson)); M0 = np.array(R["M0"]); uC = np.array(R["uC"]); res = {}
    ev, U = np.linalg.eigh(4*np.asarray(ssc.Model(ssc.lie_su2(), T, 1.0, S0).hessV(M0/2)).reshape(9, 9)); uH = U[:, 3].reshape(3, 3); worst = 0.0
    print("1. clusters at the centre: strength and contact from the formula against the receipt")
    for j, ncl in ((2, 2), (4, 1)):
        for name, u in (("H", uH), ("C", uC)):
            mu, Kp, Qd = sector_full(M0, j, u); st = (j + 1)/(8*mu[0])*np.linalg.norm(Kp[:ncl, :ncl])**2; ct = 1.5*(j + 1)*float(np.sum(Qd[:ncl]/np.sqrt(mu[:ncl]))); a, b = RECEIPT[(j, name)]
            worst = max(worst, abs(st - a), abs(ct - b)); print("   j = %d %s: strength %.12f (receipt %.12f)   contact %.12f (receipt %.12f)" % (j, name, st, a, ct, b)); res["cluster j%d %s" % (j, name)] = [st, a, ct, b]
    print("   largest difference %.1e  (%s, bound 1e-9)" % (worst, "PASS" if worst < 1e-9 else "FAIL")); res["cluster_worst"] = worst
    worst = 0.0
    for x, y in ((1.3, 1.3), (1.3, 7.0), (0.4, 55.0)):
        worst = max(worst, abs(3/16*integrate.quad(lambda a: a*(1 - a)*(a*x + (1 - a)*y)**-2.5, 0, 1)[0]*4*math.sqrt(x*y)*(math.sqrt(x) + math.sqrt(y))**3 - 1))
    print("2. pair kernel identity: largest relative difference %.1e  (%s, bound 1e-9)" % (worst, "PASS" if worst < 1e-9 else "FAIL")); res["kernel_worst"] = worst
    psi = float(mp.digamma(-0.5)); f = lambda x: special.erfc(np.sqrt(x)) - np.exp(-x)/np.sqrt(np.pi*x); eps = np.geomspace(0.003, 0.03, 60); lam0, h = 1.0, 0.05; exact = ec.exact_quotient(lam0, h)
    def Ept(pt):
        E = np.zeros(len(eps))
        for s in pt["sectors"]: mu = np.array(s["slice"], dtype=float); E += 0.5*s["mult"]*(f(np.outer(eps, mu)) @ np.sqrt(mu))
        return E
    F = (Ept(ec.point(lam0 + h)) - Ept(ec.point(lam0 - h)))/(2*h); worst = 0.0
    for win in ((0.003, 0.02), (0.004, 0.03), (0.003, 0.03)):
        m = (eps >= win[0]*0.9999) & (eps <= win[1]*1.0001); x = eps[m]/eps.max(); c = np.linalg.lstsq(np.stack([np.ones_like(x), np.log(eps[m]), x, x**1.5, x**2, x**3], 1), F[m], rcond=None)[0]; worst = max(worst, abs(c[0] + psi*c[1] - exact))
    print("3. proper-time cutoff on the known case: psi(-1/2) = %.6f; largest |A + psi(-1/2) B - exact| = %.1e  (%s, bound 1e-6)" % (psi, worst, "PASS" if worst < 1e-6 else "FAIL")); res["proper_time_worst"] = worst
    base, slope = S["base"], S["slope"]; gap = lambda v, gam: 0.5*(cs.low_block(v, gam)[1] - cs.low_block(v, gam)[0]); res["thresholds"] = {}
    print("4. frozen-vertex block: shift x of the inputs that brings the gap to zero")
    for g2 in (0.002, 0.004):
        gam = 8*g2; rows = S["couplings"]["%g" % g2]["rows"]; d = [float(np.median([r[q] for k, r in rows.items() if k.endswith("fixed")])) for q in ("delta_breathing", "delta_orthogonal")]
        v0 = {q: base[q] + slope[q][0]*d[0] + slope[q][1]*d[1] for q in base}; print("   g^2 = %g: gap at M* %+.6f; tree splitting Omega_C^2 - Omega_H^2 at the centre = %.4f = %.1f gamma" % (g2, gap(v0, gam), base["C2"] - base["H2"], (base["C2"] - base["H2"])/gam))
        tests = {"Omega_H^2 lowered by x": lambda x: gap({**v0, "H2": v0["H2"] - x}, gam), "Omega_C^2 raised by x": lambda x: gap({**v0, "C2": v0["C2"] + x}, gam), "4 mu_4 raised by x": lambda x: gap({**v0, "P4": v0["P4"] + x}, gam),
                 "splitting raised by x, half on each": lambda x: gap({**v0, "C2": v0["C2"] + x/2, "H2": v0["H2"] - x/2}, gam)}
        out_t = {}
        for name, fn in tests.items(): x = root(fn, 0.0, 3.0); out_t[name] = x; print("      %-38s %s" % (name, "none below 3" if x is None else "x = %.4f = %.1f gamma" % (x, x/gam)))
        res["thresholds"]["%g" % g2] = out_t
    g = root(lambda g2: gap(base, 8*g2), 1e-6, 0.004); res["critical_g2_centre"] = g; print("   at the centre (tree inputs) the gap vanishes at g^2 = %.6f" % g)
    with open(out, "w") as fh: json.dump(res, fh, indent=1)
    print("written to %s" % out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
