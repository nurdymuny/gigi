#!/usr/bin/env python3
"""extractor_calibration.py

Two ways of extracting a zeta finite part (mu R = 1) from a spectrum, run on a spectrum whose answer is known in closed form.

Spectrum: mu = k^2 + lam and k^2 - lam, each with multiplicity 3 (k^2 - 1), k = 2, 3, ...   (reference: lam = lam0)
  Z(s; lam) = 6 sum_{n even} binom(-s, n) lam^n [zeta(2s + 2n - 2) - zeta(2s + 2n)]
  E(lam) = 1/2 FP_{s = -1/2} Z = const - (3/8) lam^2 (gamma_E - zeta(3)) + 3 sum_{n = 4, 6, ...} binom(1/2, n) lam^n [zeta(2n - 3) - zeta(2n - 1)]
  1/2 sum sqrt(mu) exp(-eps mu) = ... + A + B log(eps) + ...,   B = (3/16) lam^2,   E = A - gamma_E B
The heat-trace difference starts at tau^(1/2), as for a change of gauge background (no tau^(-3/2), no tau^(-1/2)).
Target: the centred difference [E(lam0 + h) - E(lam0 - h)] / (2h), exact, so the step plays no part.
Each case is run twice: with the whole tower (k >= 2), and with the shells k = 2..5 removed from spectrum and answer alike,
the analogue of dropping the slow set j = 0 from the saved spectra (a finite set whose heat trace has integer powers).

Extractor 1 (heat fit): fit the heat-regulated sum of sqrt(mu) with A + B log(eps) + sum_n eps^n (c_n + d_n log(eps)); three windows, orders 3 and 4,
            log coefficient free or held at its exact value.  This is the fit of centre_force.py.
Extractor 2 (heat integral): zeta_diff of the archived helike_m3_zeta.py, called unchanged, with its default settings and with other windows and tau0.
With ARCHIVE_DIR the same two extractors are also run on the saved spectra (competitor +-0.05, sectors j >= 1).
To test another extractor on the known cases: point(lam, kmin) gives the spectrum in the archive's sector format, exact_quotient(lam0, h, kmin) the answer.
usage: python extractor_calibration.py PATH/helike_m3_zeta.py OUT.json [ARCHIVE_DIR]
"""
import glob, gzip, importlib.util, json, math, os, sys
import numpy as np
import mpmath as mp

GE = 0.5772156649015329
WINS = ((0.003, 0.02), (0.004, 0.03), (0.003, 0.03))
EPS = np.geomspace(0.003, 0.03, 60)
KMAX = 160


def exact_E(lam):
    mp.mp.dps = 30; lam = mp.mpf(lam); tot = -mp.mpf(3)/8*lam**2*(mp.euler - mp.zeta(3))
    for n in range(4, 260, 2): tot += 3*mp.binomial(mp.mpf(1)/2, n)*lam**n*(mp.zeta(2*n - 3) - mp.zeta(2*n - 1))
    return tot


def direct_tail(lam):
    """sum_k 3 (k^2 - 1) [sqrt(k^2 + lam) + sqrt(k^2 - lam) - 2k + lam^2 / (4 k^3)], summed directly: the n >= 4 part of exact_E, times 2."""
    mp.mp.dps = 30; lam = mp.mpf(lam)
    return mp.nsum(lambda k: 3*(k*k - 1)*(mp.sqrt(k*k + lam) + mp.sqrt(k*k - lam) - 2*k + lam**2/(4*k**3)), [2, mp.inf])


def exact_quotient(lam0, h, kmin=2):
    low = lambda l: sum(0.5*3*(k*k - 1)*(mp.sqrt(k*k + mp.mpf(l)) + mp.sqrt(k*k - mp.mpf(l))) for k in range(2, kmin))
    return float((exact_E(lam0 + h) - low(lam0 + h) - exact_E(lam0 - h) + low(lam0 - h))/(2*h))


def point(lam, kmin=2):
    return {"sectors": [{"j": k, "mult": 3*(k*k - 1), "slice": [k*k + lam, k*k - lam]} for k in range(kmin, KMAX + 1)]}


def heat_sqrt(pt, eps, jmin=1):
    E = np.zeros(len(eps))
    for s in pt["sectors"]:
        if s["j"] >= jmin: mu = np.array(s["slice"], dtype=float); E += 0.5*s["mult"]*(np.exp(-np.outer(eps, mu)) @ np.sqrt(mu))
    return E


def fit_free(F, eps, order, half=False):
    x = eps/eps.max(); Lg = np.log(eps); cols = [np.ones_like(x), Lg]
    for n in range(1, order + 1): cols += [x**n, x**n*Lg]
    if half: cols.append(np.sqrt(x))
    c = np.linalg.lstsq(np.stack(cols, 1), F, rcond=None)[0]; return float(c[0] - GE*c[1]), float(c[1]), (float(c[-1]) if half else None)


def fit_fixed(F, eps, order, B):
    x = eps/eps.max(); Lg = np.log(eps); cols = [np.ones_like(x)]
    for n in range(1, order + 1): cols += [x**n, x**n*Lg]
    return float(np.linalg.lstsq(np.stack(cols, 1), F - B*Lg, rcond=None)[0][0]) - GE*B


def heat_fit_table(F, B_exact=None):
    rows = {}
    for win in WINS:
        m = (EPS >= win[0]*0.9999) & (EPS <= win[1]*1.0001)
        for order in (3, 4):
            z, B, _ = fit_free(F[m], EPS[m], order); key = "%g-%g/order%d" % (win[0], win[1], order); rows[key] = {"free": z, "B": B}
            if B_exact is not None: rows[key]["fixed"] = fit_fixed(F[m], EPS[m], order, B_exact)
    return rows


def integral_table(hz, ref, plus, minus, h, jmin=1):
    rows = {}; keep = hz.TAU_FIT
    for lo, hi in ((0.003, 0.03), (0.004, 0.03), (0.003, 0.02), (0.002, 0.03)):
        for tau0 in (0.01, 0.02, 0.03):
            if tau0 > hi: continue
            hz.TAU_FIT = np.geomspace(lo, hi, 48); a = hz.zeta_diff(ref, plus, jmin=jmin, tau0=tau0); b = hz.zeta_diff(ref, minus, jmin=jmin, tau0=tau0)
            rows["fit %g-%g/tau0 %g" % (lo, hi, tau0)] = {"force": (a["dE0"] - b["dE0"])/(2*h), "dC": (a["dC"] - b["dC"])/(2*h), "c_m32": (a["c"][-1.5] - b["c"][-1.5])/(2*h), "c_m12": (a["c"][-0.5] - b["c"][-0.5])/(2*h), "c_0": (a["c"][0.0] - b["c"][0.0])/(2*h)}
    hz.TAU_FIT = keep; return rows


def show(title, rows, cols, exact=None):
    print(title)
    for key, r in rows.items(): print("  %-26s " % key + "  ".join("%s %+.6f" % (c, r[c]) for c in cols) + ("" if exact is None else "   error %+.5f (%+.2f%%)" % (r[cols[0]] - exact, 100*(r[cols[0]] - exact)/abs(exact))))


def main(zpath, out, arch=None):
    if not hasattr(np, "trapz"): np.trapz = np.trapezoid
    spec = importlib.util.spec_from_file_location("helike_m3_zeta", zpath); hz = importlib.util.module_from_spec(spec); spec.loader.exec_module(hz)
    res = {"known": {}}
    t = [float(abs(2*(exact_E(l) + mp.mpf(3)/8*mp.mpf(l)**2*(mp.euler - mp.zeta(3))) - direct_tail(l))) for l in (1, 2)]; res["series_check"] = t
    print("closed form against direct summation of its convergent part, lam = 1 and 2: %.1e, %.1e  (%s, bound 1e-15)" % (t[0], t[1], "PASS" if max(t) < 1e-15 else "FAIL"))
    for lam0, h, kmin in ((1.0, 0.05, 2), (2.0, 0.05, 2), (1.0, 0.05, 6), (2.0, 0.05, 6)):
        exact = exact_quotient(lam0, h, kmin); B = 3*lam0/8; ref, plus, minus = point(lam0, kmin), point(lam0 + h, kmin), point(lam0 - h, kmin)
        print("\nknown case lam0 = %g, h = %g, shells k >= %d: exact difference quotient %.9f, exact log coefficient B = %.6f (dC = %.6f)" % (lam0, h, kmin, exact, B, 2*B))
        F = (heat_sqrt(plus, EPS) - heat_sqrt(minus, EPS))/(2*h); r1 = heat_fit_table(F, B); r2 = integral_table(hz, ref, plus, minus, h)
        show(" heat fit, log coefficient free:", r1, ["free", "B"], exact); show(" heat fit, log coefficient fixed:", r1, ["fixed"], exact); show(" heat integral (archived zeta_diff):", r2, ["force", "dC", "c_m32", "c_m12", "c_0"], exact)
        e1 = [abs(r["free"] - exact) for r in r1.values()]; e1f = [abs(r["fixed"] - exact) for r in r1.values()]; e2 = [abs(r["force"] - exact) for r in r2.values()]; d2 = abs(r2["fit 0.003-0.03/tau0 0.02"]["force"] - exact)
        print(" largest |error|: heat fit free %.2e (%.3f%%), fixed %.2e (%.4f%%); heat integral %.2e (%.2f%%), at its default settings %.2e (%.2f%%)" % (max(e1), 100*max(e1)/abs(exact), max(e1f), 100*max(e1f)/abs(exact), max(e2), 100*max(e2)/abs(exact), d2, 100*d2/abs(exact)))
        b1 = [abs(r["B"]/B - 1) for r in r1.values()]; b2 = [abs(r["dC"]/(2*B) - 1) for r in r2.values()]; print(" largest log-coefficient error: heat fit %.4f%%, heat integral %.2f%%" % (100*max(b1), 100*max(b2)))
        res["known"]["lam0 %g, k >= %d" % (lam0, kmin)] = {"exact": exact, "B": B, "heat_fit": r1, "heat_integral": r2}
    if arch:
        P = json.load(gzip.open(glob.glob(os.path.join(arch, "zp_t3.0_j200_*.json.gz"))[0]))["results"]["points"]; meta = json.load(open(os.path.join(arch, "deep_meta.json")))["meta"]; idx = {(m[0], m[2]): i for i, m in enumerate(meta)}
        ref, plus, minus = P[0], P[idx[("competitor", 0.05)]], P[idx[("competitor", -0.05)]]; F = (heat_sqrt(plus, EPS) - heat_sqrt(minus, EPS))/0.1
        r1 = heat_fit_table(F); r2 = integral_table(hz, ref, plus, minus, 0.05); print("\nsaved spectra, breathing, step 0.05 (no step extrapolation):")
        show(" heat fit, log coefficient free:", r1, ["free", "B"]); show(" heat integral (archived zeta_diff):", r2, ["force", "dC", "c_m32", "c_m12", "c_0"]); res["saved"] = {"heat_fit": r1, "heat_integral": r2}
        zf = {}
        for tau0 in (0.01, 0.02, 0.03): a = hz.zeta_fast(ref, plus, tau0=tau0); b = hz.zeta_fast(ref, minus, tau0=tau0); zf["tau0 %g" % tau0] = {"force": (a["dE0_fast"] - b["dE0_fast"])/0.1, "dC": (a["dC"] - b["dC"])/0.1}
        show(" heat integral (archived zeta_fast, total fit minus the slow set):", zf, ["force", "dC"]); res["saved"]["zeta_fast"] = zf
    with open(out, "w") as f: json.dump(res, f, indent=1)
    print("\nwritten to %s" % out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
