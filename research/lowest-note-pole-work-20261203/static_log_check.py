#!/usr/bin/env python3
"""static_log_check.py

Stage 1 of the static curvature in the common proper-time scheme (t = 3, s = 1.15): logarithmic slopes only.
  E(eps; M) = -(1/(4 sqrt pi)) sum_j (j+1) sum_n int_eps^inf dtau tau^(-3/2) exp(-tau mu_n(M)),      H_u(eps) = d^2/dx^2 E(eps; M0 + x u) at x = 0
  G_u(eps; M) = dE/dx = sum_j (j+1) sum_n (K'_u)_nn erfc(sqrt(eps mu_n)) / (4 sqrt(mu_n))            (the analytic force; not evaluated here)
  dG_u/dlog(eps) = g_u(s; M) = -(sqrt(s) / (4 sqrt pi)) sum_j (j+1) sum_n (K'_u)_nn exp(-s mu_n),  s = eps:  an exact sum, with no fit of a logarithm
  dH_u/dlog(eps) = PhiH_u(s) = d/dx g_u(s; M0 + x u):  central differences D_h, D_2h at x = +-h and +-2h, and the Richardson combination (4 D_h - D_2h)/3
(K'_u)_nn are the transported-frame slopes of centre_force.sector, evaluated at each displaced field.  Sectors j = 1..jmax; the 24-point grid of sourced_log_check.py.
Expected limit as s -> 0:  PhiH_u -> beta K_u,   beta = (22/3) Vol/(16 pi^2) = 1.587713,   K_u = Omega_u^2 - Sigma_u = the unsourced curvature along u
(Omega_u^2: sourced slow Hessian; Sigma_u = -4 sum_k src_k |u_k|^2: the curvature of the model's quadratic source).
This script computes the slopes only.  It does not compute H_u, G_u, their finite parts or any difference between directions.
With a cache folder, the spectra and slopes (mu_n, (K'_u)_nn) of the eight displaced fields are saved for the next stage.

Gates, declared before the run
  1. each of the two limits within 0.2 percent of beta K_u.  The limit is the intercept of a least-squares polynomial of degree 5 in sqrt(s) on the whole grid,
     applied to the Richardson combination (the rule of sourced_log_check.py); other fits are printed as sensitivity.
  2. step check: D_h and D_2h agree to 1e-4 relative at every grid point, both directions (h = 0.002).
Reported, not gated: truncation (sectors above jmax - 10 at the smallest s); oddness of g_u under x -> -x for Helike; K_u from the magnetic field of
fast_blocks against the model value.
usage: python static_log_check.py centre_force.json OUT.json [jmax] [CACHE_DIR]
"""
import json, math, os, sys, time
import numpy as np
import fast_blocks as fb, six_shapes_check as ssc, centre_force as cfm, sourced_log_check as slc

T, S0, HSTEP = 3.0, 1.15, 0.002; SGRID = slc.SGRID; E3 = fb.EPS; BETA = 22/3*2*math.pi**2*math.sqrt(T)/(16*math.pi**2); STEPS = (-2, -1, 1, 2)


def field(M, u, jmax, path=None):
    """g_u(s; M) on the grid, the same without the last ten sectors, from the spectra and slopes of all sectors (saved to path if given)"""
    if path and os.path.exists(path): store = dict(np.load(path))
    else:
        store = {}
        for j in range(1, jmax + 1): mu, dd = cfm.sector(M, j, [u]); store["mu%d" % j] = mu; store["d%d" % j] = dd[0]
        if path: np.savez(path, **store)
    S = np.zeros(len(SGRID)); Sc = np.zeros_like(S)
    for j in range(1, jmax + 1):
        c = (j + 1)*(np.exp(-np.outer(SGRID, store["mu%d" % j])) @ store["d%d" % j]); S += c
        if j <= jmax - 10: Sc += c
    pref = -np.sqrt(SGRID)/(4*math.sqrt(math.pi)); return pref*S, pref*Sc


def main(fcf, out, jmax=165, cache=None):
    cf = json.load(open(fcf)); M0 = np.array(cf["M0"]); uC = np.array(cf["uC"]); uH = np.diag([0.0, -1.0, 1.0])/math.sqrt(2); t0 = time.time(); res = {"jmax": jmax, "h": HSTEP, "s": SGRID.tolist(), "beta": BETA}
    mod = ssc.Model(ssc.lie_su2(), T, 1.0, S0); Hs = 4*np.asarray(mod.hessV(M0/2)).reshape(9, 9); Hu = 4*np.asarray(ssc.Model(ssc.lie_su2(), T, 1.0, 1.0).hessV(M0/2)).reshape(9, 9); Bf, _ = fb.magnetic(M0, T); c = np.array([2*math.sqrt(T), 2/math.sqrt(T), 2/math.sqrt(T)])
    if cache: os.makedirs(cache, exist_ok=True)
    print("beta = %.6f; h = %g; sectors j = 1..%d; grid s = %.4g .. %.4g (%d points)" % (BETA, HSTEP, jmax, SGRID[0], SGRID[-1], len(SGRID))); ok1 = ok2 = True
    for name, u in (("Helike", uH), ("breathing", uC)):
        Om2 = float(u.reshape(9) @ Hs @ u.reshape(9)); Sig = -4*float(np.sum(mod.src*np.sum(u*u, axis=1))); K = Om2 - Sig; Kun = float(u.reshape(9) @ Hu @ u.reshape(9))
        dB = -c[:, None]*u + np.einsum("ijk,abc,ja,kb->ic", E3, E3, M0, u); KB = float((dB*dB).sum() + (Bf*np.einsum("ijk,abc,ja,kb->ic", E3, E3, u, u)).sum()); g = {}; gc = {}
        for x in STEPS:
            g[x], gc[x] = field(M0 + x*HSTEP*u, u, jmax, os.path.join(cache, "static_%s_%+d.npz" % (name, x)) if cache else None); print("    %s, x = %+d h done  (%.0f s)" % (name, x, time.time() - t0), flush=True)
        D1 = (g[1] - g[-1])/(2*HSTEP); D2 = (g[2] - g[-2])/(4*HSTEP); R = (4*D1 - D2)/3; Rc = (4*(gc[1] - gc[-1])/(2*HSTEP) - (gc[2] - gc[-2])/(4*HSTEP))/3; fits = slc.intercepts(R, SGRID); prim = fits["sqrt(s) degree 5, whole grid"]; step = float(np.max(np.abs(D1 - D2)/np.abs(D1)))
        va = np.array([v for q, v in fits.items() if q.startswith("sqrt")])/(BETA*K); vb = np.array([v for q, v in fits.items() if q.startswith("s degree")])/(BETA*K); p1 = abs(prim/(BETA*K) - 1) < 2e-3; p2 = step < 1e-4; ok1 = ok1 and p1; ok2 = ok2 and p2
        print("%s: Omega^2 = %.6f, Sigma = %+.6f, K = %.6f (unsourced model Hessian %.6f; from the magnetic field %.6f); beta K = %.6f" % (name, Om2, Sig, K, Kun, KB, BETA*K))
        print("  PhiH at s = %.3g, %.3g, %.3g: %.6f %.6f %.6f | limit %.6f = %.5f x beta K  (gate 1 %s) | nine sqrt(s) fits: %.5f to %.5f; six fits in integer powers only: %.5f to %.5f" % (SGRID[0], SGRID[6], SGRID[12], R[0], R[6], R[12], prim, prim/(BETA*K), "PASS" if p1 else "FAIL", va.min(), va.max(), vb.min(), vb.max()))
        print("  step check: largest |D_h - D_2h| / |D_h| on the grid %.1e  (gate 2 %s, bound 1e-4) | truncation at s = %.3g: sectors above %d change PhiH by %.1e relative | oddness, largest |g(+h) + g(-h)| / |g(+h)|: %.1e" % (step, "PASS" if p2 else "FAIL", SGRID[0], jmax - 10, abs(R[0] - Rc[0])/abs(R[0]), float(np.max(np.abs(g[1] + g[-1])/np.abs(g[1])))))
        res[name] = {"Omega2": Om2, "Sigma": Sig, "K": K, "K_unsourced_model": Kun, "K_magnetic": KB, "g": {str(x): g[x].tolist() for x in STEPS}, "D_h": D1.tolist(), "D_2h": D2.tolist(), "PhiH": R.tolist(), "fits": fits, "limit": prim, "ratio": prim/(BETA*K), "step": step, "truncation": abs(R[0] - Rc[0])/abs(R[0])}
    res["gate1"] = bool(ok1); res["gate2"] = bool(ok2); print("gate 1, both limits within 0.2 percent of beta K: %s;  gate 2, step check: %s" % ("PASS" if ok1 else "FAIL", "PASS" if ok2 else "FAIL"))
    with open(out, "w") as f: json.dump(res, f, indent=1)
    print("written to %s  (%.0f s)" % (out, time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 165, sys.argv[4] if len(sys.argv) > 4 else None)
