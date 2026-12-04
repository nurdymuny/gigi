#!/usr/bin/env python3
"""finite_dk.py

Finite kinetic difference Delta k = k_breathing - k_Helike at the sourced centre (t = 3, s = 1.15), k = P - C, remainder beyond the low block.
Sectors j = 1..jmax (165).  One proper-time cutoff eps on the 24-point grid of sourced_log_check.py:
  P_u(eps) = sum_j (j+1) sum_nm |K'_nm|^2 g_eps(mu_n, mu_m),   C_u(eps) = (3/2) sum_j (j+1) sum_n Q_nn erfc(sqrt(eps mu_n)) / w_n
  g_eps(a, b) = (1/(4 sqrt pi)) int_0^1 da' a'(1-a') m^(-5/2) Gamma(5/2, eps m),  m = a' a + (1-a') b
              = [ (a-b)(u_a + u_b) - (h_a - h_b) ] / (4 (a-b)^3),   u = erfc(sqrt(eps x))/sqrt x,   h = 4 sqrt x erfc(sqrt(eps x)) - 4 exp(-eps x)/sqrt(pi eps)
  (closed form for |a-b| >= 0.02 min(a,b); a series in (a-b)/min(a,b) with upper incomplete gamma functions otherwise).
Removed, with the same cutoff: the pair terms with both modes inside a retained cluster (the two lowest j = 2 modes, the lowest j = 4 mode)
and the contact terms of those modes.  Pairs with one retained mode and one mode outside are kept.

Declared before the run
  primary     intercept at eps = 0 of a degree-5 polynomial in sqrt(eps), no logarithm, sectors to jmax;
  control     the same fit with the sqrt(eps) coefficient fixed at -23.2663;            gate: |primary - control| <= 0.02
  cross-check raw sector remainder (no cutoff, sectors to jmax) plus +0.111;            gate: |primary - (raw + 0.111)| <= 0.02
  cutoff      the primary intercept with sectors to jmax - 10 against jmax (reported).
A missed comparison is reported as missed; neither the fit nor the +0.111 is adjusted.
usage: python finite_dk.py centre_force.json OUT.json [jmax]
"""
import json, math, sys, time
import numpy as np
from scipy import integrate, special
import fast_blocks as fb, six_shapes_check as ssc, sourced_log_check as slc

T, S0 = 3.0, 1.15; SGRID = slc.SGRID; SQRT_FIXED = -23.2663; OFFSET = 0.111; TOL = 0.02; RETAINED = {2: 2, 4: 1}
CLUSTER = (0.580115, -0.356068, -0.45612)      # Delta P, Delta C of the retained clusters and their sqrt(eps) coefficient in Delta k, as registered


def pair_reg(mu, K2, grid):
    """sum_ab K2_ab g_eps(mu_a, mu_b) on the grid"""
    om = np.sqrt(mu); D = np.subtract.outer(mu, mu); lo = np.minimum.outer(mu, mu); near = np.abs(D) < 0.02*lo
    with np.errstate(divide="ignore", invalid="ignore"): Wm = np.where(near, 0.0, K2/(4*D**3))
    r0 = Wm.sum(1); r1 = (Wm*D).sum(1); ia, ib = np.nonzero(np.triu(near)); wt = K2[ia, ib]*np.where(ia == ib, 1.0, 2.0); b = lo[ia, ib]; y = np.abs(D[ia, ib])/b; out = np.zeros(len(grid))
    for i, e in enumerate(grid):
        E = special.erfc(np.sqrt(e*mu)); u = E/om; h = 4*om*E - 4*np.exp(-e*mu)/math.sqrt(math.pi*e); far = 2*float(u @ r1 - h @ r0)
        x = e*b; ex = np.exp(-x); G = 1.5*(0.5*math.sqrt(math.pi)*special.erfc(np.sqrt(x)) + np.sqrt(x)*ex) + x**1.5*ex; ser = np.zeros_like(x); coef = np.ones_like(x)
        for k in range(12): ser += coef*G/((k + 2)*(k + 3)); G = (k + 2.5)*G + x**(k + 2.5)*ex; coef = -coef*y/(k + 1)
        out[i] = far + float(np.sum(wt*b**-2.5*ser))/(4*math.sqrt(math.pi))
    return out


def pair_direct(mu, K2, e):
    """the same sum pair by pair: closed form for separated pairs, Gauss-Legendre in the Feynman parameter for close ones"""
    om = np.sqrt(mu); A, B = np.meshgrid(mu, mu, indexing="ij"); D = A - B; near = np.abs(D) < 0.02*np.minimum(A, B); E = special.erfc(np.sqrt(e*mu)); u = E/om; h = 4*om*E - 4*np.exp(-e*mu)/math.sqrt(math.pi*e)
    with np.errstate(divide="ignore", invalid="ignore"): g = np.where(near, 0.0, (D*np.add.outer(u, u) - np.subtract.outer(h, h))/(4*D**3))
    t, w = np.polynomial.legendre.leggauss(24); t = 0.5*(t + 1); w = 0.5*w; ia, ib = np.nonzero(near); m = np.outer(mu[ia], t) + np.outer(mu[ib], 1 - t)
    g[ia, ib] = ((t*(1 - t)*w)*m**-2.5*special.gammaincc(2.5, e*m)*math.gamma(2.5)).sum(1)/(4*math.sqrt(math.pi)); return float(np.sum(K2*g))


def brute(mu, K2, e):
    tot = 0.0
    for a in range(len(mu)):
        for b in range(len(mu)):
            if K2[a, b] > 1e-300: tot += K2[a, b]*integrate.quad(lambda t: t*(1 - t)*(t*mu[a] + (1 - t)*mu[b])**-2.5*special.gammaincc(2.5, e*(t*mu[a] + (1 - t)*mu[b]))*math.gamma(2.5), 0, 1, epsabs=0, epsrel=1e-12)[0]/(4*math.sqrt(math.pi))
    return tot


def fits(y, grid):
    x = np.sqrt(grid/grid.max()); out = {}
    for deg in (4, 5, 6): c = np.polynomial.polynomial.polyfit(x, y, deg); out["free degree %d" % deg] = [float(c[0]), float(c[1]/math.sqrt(grid.max()))]
    A = np.stack([np.ones_like(x)] + [x**n for n in range(2, 6)], 1); out["fixed degree 5"] = [float(np.linalg.lstsq(A, y - SQRT_FIXED*np.sqrt(grid), rcond=None)[0][0]), SQRT_FIXED]; return out


def main(fjson, out, jmax=165):
    R = json.load(open(fjson)); M0 = np.array(R["M0"]); uC = np.array(R["uC"]); ev, U = np.linalg.eigh(4*np.asarray(ssc.Model(ssc.lie_su2(), T, 1.0, S0).hessV(M0/2)).reshape(9, 9)); dirs = [U[:, 3].reshape(3, 3), uC]; t0 = time.time(); res = {"jmax": jmax, "eps": SGRID.tolist()}
    mu, parts = slc.sector(M0, 3, dirs); worst = 0.0
    for e in (0.002, 0.04):
        for k in range(2): worst = max(worst, abs(pair_reg(mu, parts[k][0], np.array([e]))[0]/brute(mu, parts[k][0], e) - 1))
    om = np.sqrt(mu); worst0 = max(abs(pair_reg(mu, parts[k][0], np.array([1e-8]))[0]/float(np.sum(parts[k][0]/(4*np.outer(om, om)*np.add.outer(om, om)**3))) - 1) for k in range(2))
    mu, parts = slc.sector(M0, 40, dirs); worst1 = max(abs(pair_reg(mu, parts[k][0], np.array([e]))[0]/pair_direct(mu, parts[k][0], e) - 1) for k in range(2) for e in (0.002, 0.04))
    res["gate_kernel"] = [worst, worst0, worst1]; print("gate 1, cut pair kernel: against direct quadrature (j = 3, eps = 0.002 and 0.04) %.1e; against the uncut sum at eps = 1e-8 %.1e; row sums against pair-by-pair evaluation (j = 40) %.1e  (%s, bound 1e-9)" % (worst, worst0, worst1, "PASS" if max(worst, worst0, worst1) < 1e-9 else "FAIL"))
    nu = np.linalg.eigvalsh(fb.gauge(M0, T, 2).conj().T @ fb.gauge(M0, T, 2)); res["ghost_j2"] = nu[:6].tolist(); print("lowest eigenvalues of Gamma^T Gamma in the sector j = 2: %s" % np.round(nu[:6], 5).tolist())
    n = len(SGRID); Preg = np.zeros((2, 2, n)); Creg = np.zeros((2, 2, n)); Praw = np.zeros((2, 2)); Craw = np.zeros((2, 2)); Pcl = np.zeros((2, n)); Ccl = np.zeros((2, n)); Pcl0 = np.zeros(2); Ccl0 = np.zeros(2); sect = []; low = []
    for j in range(1, jmax + 1):
        mu, parts = slc.sector(M0, j, dirs); om = np.sqrt(mu); Er = special.erfc(np.sqrt(np.outer(SGRID, mu)))/om; row = []
        for k, (K2, Qd) in enumerate(parts):
            p = (j + 1)*pair_reg(mu, K2, SGRID); c = 1.5*(j + 1)*(Er @ Qd); p0 = (j + 1)*float(np.sum(K2/(4*np.outer(om, om)*np.add.outer(om, om)**3))); c0 = 1.5*(j + 1)*float(np.sum(Qd/om)); row.append(p0 - c0)
            for m, J in enumerate((jmax - 10, jmax)):
                if j <= J: Preg[m, k] += p; Creg[m, k] += c; Praw[m, k] += p0; Craw[m, k] += c0
            if j in RETAINED:
                nc = RETAINED[j]; a = mu[0]; s2 = float(K2[:nc, :nc].sum()); Pcl[k] += (j + 1)*s2*special.gammaincc(2.5, SGRID*a)/(32*a**2.5); Pcl0[k] += (j + 1)*s2/(32*a**2.5)
                Ccl[k] += 1.5*(j + 1)*float(Qd[:nc].sum())*special.erfc(np.sqrt(SGRID*a))/math.sqrt(a); Ccl0[k] += 1.5*(j + 1)*float(Qd[:nc].sum())/math.sqrt(a)
        sect.append(row[1] - row[0])
        if j <= 8:
            om = np.sqrt(mu); pp = [(j + 1)*float(np.sum(K2/(4*np.outer(om, om)*np.add.outer(om, om)**3))) for K2, Qd in parts]; cc = [1.5*(j + 1)*float(np.sum(Qd/om)) for K2, Qd in parts]; low.append([j, pp[0], pp[1], cc[0], cc[1]])
        if j % 25 == 0: print("  j = %d  (%.0f s)" % (j, time.time() - t0), flush=True)
    res["low_sectors"] = low; print("uncut sector sums, retained clusters included:  j | P Helike, P breathing | C Helike, C breathing | k breathing - k Helike")
    for j, a, b, c, d in low: print("   %d | %9.5f %9.5f | %9.5f %9.5f | %+9.5f" % (j, a, b, c, d, (b - d) - (a - c)))
    dPcl, dCcl = float(Pcl0[1] - Pcl0[0]), float(Ccl0[1] - Ccl0[0]); x = np.sqrt(SGRID)
    clk = (Pcl[1] - Pcl[0]) - (Ccl[1] - Ccl[0]); csq = float(np.polynomial.polynomial.polyfit(x, clk, 6)[1]); okc = abs(dPcl - CLUSTER[0]) < 5e-6 and abs(dCcl - CLUSTER[1]) < 5e-6 and abs(csq - CLUSTER[2]) < 5e-4
    res["cluster"] = {"dP": dPcl, "dC": dCcl, "dk": dPcl - dCcl, "sqrt_coefficient": csq}; print("gate 2, retained clusters: Delta P %+.6f (registered %+.6f), Delta C %+.6f (%+.6f), sqrt(eps) coefficient %+.5f (%+.5f)  (%s)" % (dPcl, CLUSTER[0], dCcl, CLUSTER[1], csq, CLUSTER[2], "PASS" if okc else "FAIL"))
    val = {}
    for m, J in enumerate((jmax - 10, jmax)):
        y = (Preg[m, 1] - Creg[m, 1]) - (Preg[m, 0] - Creg[m, 0]) - clk; f = fits(y, SGRID); raw = float((Praw[m, 1] - Craw[m, 1]) - (Praw[m, 0] - Craw[m, 0])) - (dPcl - dCcl); val[J] = {"dk_eps": y.tolist(), "fits": f, "raw": raw}
        print("sectors to j = %d: primary %+.6f (sqrt coefficient %+.4f) | control %+.6f | free degree 4: %+.6f, degree 6: %+.6f | raw sector remainder %+.6f" % (J, f["free degree 5"][0], f["free degree 5"][1], f["fixed degree 5"][0], f["free degree 4"][0], f["free degree 6"][0], raw))
    res["by_cutoff"] = {str(J): v for J, v in val.items()}; top = val[jmax]; prim = top["fits"]["free degree 5"][0]; ctrl = top["fits"]["fixed degree 5"][0]; raw = top["raw"]
    tail = [float((j + 1)**3*sect[j - 1]) for j in (max(1, jmax - 40), max(1, jmax - 20), jmax - 1, jmax)]; res["tail_j3"] = tail; print("raw sector terms: (j+1)^3 Delta k_j at j = %d, %d, %d, %d: %.3f %.3f %.3f %.3f" % (max(1, jmax - 40), max(1, jmax - 20), jmax - 1, jmax, *tail))
    d1 = prim - ctrl; d2 = prim - (raw + OFFSET); d3 = prim - val[jmax - 10]["fits"]["free degree 5"][0]
    print("gate 3, primary - control = %+.5f  (%s, bound %.2f)" % (d1, "PASS" if abs(d1) <= TOL else "MISS", TOL)); print("gate 4, primary - (raw + %.3f) = %+.5f  (%s, bound %.2f)" % (OFFSET, d2, "PASS" if abs(d2) <= TOL else "MISS", TOL))
    print("cutoff: primary at j = %d minus primary at j = %d: %+.2e; raw sector remainder changes by %+.2e" % (jmax, jmax - 10, d3, raw - val[jmax - 10]["raw"]))
    print("remainder Delta k: primary %+.6f, control %+.6f, raw + offset %+.6f" % (prim, ctrl, raw + OFFSET)); print("with the retained clusters (%+.6f): Delta k = %+.6f (primary), %+.6f (control)" % (dPcl - dCcl, prim + dPcl - dCcl, ctrl + dPcl - dCcl))
    res.update({"primary": prim, "control": ctrl, "raw": raw, "raw_plus_offset": raw + OFFSET, "gate_3": d1, "gate_4": d2, "cutoff_difference": d3, "full_primary": prim + dPcl - dCcl, "full_control": ctrl + dPcl - dCcl})
    with open(out, "w") as f: json.dump(res, f, indent=1)
    print("written to %s  (%.0f s)" % (out, time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 165)
