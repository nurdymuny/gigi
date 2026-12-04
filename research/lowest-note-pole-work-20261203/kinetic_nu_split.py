#!/usr/bin/env python3
"""kinetic_nu_split.py

Split of the kinetic coefficient k_u = P_u - C_u by the near-null eigenvalue nu of Gamma^T Gamma in the sector j = 2 (t = 3).
  (Gamma^T Gamma)^-1 = lam lam^+ / nu + R   for each of the 3 labels;        X^nu := X - X[(Gamma^T Gamma)^-1 -> R]
  c_n = v_n^+ N^+ (d_u Gamma) lam,      h_n = v_n^+ N^+ H Gamma lam / sqrt(nu)
  Q^nu_nn = |c_n|^2 / nu,     B^nu_nm = c_n conj(h_m) / sqrt(nu),     K'_R = K' + B^nu + B^nu^+
  C^nu_u = (9 / 2 nu) sum_n |c_n|^2 / w_n,     P^nu_u = 3 sum_nm (|K'_nm|^2 - |K'_R,nm|^2) / (4 w_n w_m (w_n + w_m)^3),     k^nu_u = P^nu_u - C^nu_u
Finite sums over the 18 slice modes; no cutoff.  P^nu is evaluated as 3 sum (|B^nu + B^nu^+|^2 - 2 Re conj(K'_R) (B^nu + B^nu^+)) / (...), which is the same number.
"remainder" = the same sums without the retained cluster (contact of the modes n < 2, pairs with n, m < 2), the index sets of Delta k_rem.

Allocation in the pole equation of pole_evaluation.py:
  Delta k_R = Delta k_rem - (k^nu_C - k^nu_H),     k_rem,H = k^nu_H + kbar_R - Delta k_R / 2,     k_rem,C = k^nu_C + kbar_R + Delta k_R / 2
The old parameter is kbar = kbar_R + (k^nu_H + k^nu_C)/2: the same one-parameter family with the reference point moved.  kbar_R is not fixed by this.
Declared before the run: primary kbar_R = 0; varied kbar_R = -Delta k_R/2 and +Delta k_R/2; for these rows k^nu at the centre (remainder index sets) and
Delta k_rem = +9.311449; k^nu and the raw-route Delta k at each M* as a sensitivity row.  Delta H = +1.45 as registered, split -+ Delta H/2; the nu-part of
H_u is not separated.  Roots are in the units of pole_evaluation.py; the gap is (lowest neutral root - lowest Helike root)/2.
A column with each retained pair's own term switched on (the shifts of pair_terms_pole.json) is printed beside the declared rows; it was not in the declaration.

Gates, declared before the run
  1. X^nu + X_R = X in the sector j = 2 for C and P; bound 1e-12.  Evaluated at the centre and the two M* as a relative residual, with X from the registered
     routine (sourced_log_check.sector, LAPACK solve), X^nu from the closed forms and X_R from the substitution.  Along the ray the same residual is printed
     and not gated: the solve in the registered routine loses digits as nu -> 0.
  2. C_H(j=2) = 9.884, C^nu_H = 9.178, C_C(j=2) = 0.530 as registered (coulomb_j2_split); tolerance 5e-4
  3. along M = s M_MC with the centre directions held: (s - 1)^2 (k^nu_C - k^nu_H) -> +0.20705 (whole sector); linear extrapolation from s = 1.001, 1.0002; tolerance 1e-4
  4. pole roots at kbar_R equal the roots of the old parametrization at kbar = kbar_R + (k^nu_H + k^nu_C)/2; bound 1e-12
usage: python kinetic_nu_split.py centre_force.json pole_evaluation.json pair_terms_pole.json OUT.json
"""
import hashlib, json, math, sys
import numpy as np
from scipy.interpolate import CubicSpline
import fast_blocks as fb, six_shapes_check as ssc, sourced_log_check as slc, pair_gauss_check as pgc, pole_evaluation as pev, pair_terms_pole as ptp

T = 3.0; E3 = fb.EPS; MC = pgc.MC; UH = pgc.UH; S0 = 1.15; SCAN = ptp.SCAN; J = 2; D = 3; NCL = 2


def split(M, dirs):
    mu, Wf, Gam, H, Lc, N, V = pgc.sector_modes(M, J); om = np.sqrt(mu); nus, Gv = np.linalg.eigh(Gam.conj().T @ Gam); nu = float(nus[0]); lam = Gv[:, 0]; R = (Gv[:, 1:]/nus[1:]) @ Gv[:, 1:].conj().T; NV = N @ V
    h = NV.conj().T @ (H @ (Gam @ lam))/math.sqrt(nu); w3 = 4*np.outer(om, om)*np.add.outer(om, om)**3; cc = np.array([2*math.sqrt(T), 2/math.sqrt(T), 2/math.sqrt(T)]); cl = np.arange(len(mu)) < NCL; pm = ~np.outer(cl, cl); out = []
    for u in dirs:
        D9 = np.einsum("kb,ikl,abc->ialc", u, E3, E3).reshape(9, 9); g9 = np.einsum("kb,abc->kac", u, E3).reshape(9, 3); dB = -cc[:, None]*u + np.einsum("ijk,abc,ja,kb->ic", E3, E3, M, u); dG9 = np.einsum("ic,ijk,abc->jakb", dB, E3, E3).reshape(9, 9)
        dL = np.kron(D9, np.eye(D)); dH = dL.conj().T @ Lc + Lc.conj().T @ dL + np.kron(dG9, np.eye(D)); X = NV.conj().T @ np.kron(g9, np.eye(D)); BR = X @ R @ Gam.conj().T @ H @ NV; KR = NV.conj().T @ dH @ NV - BR - BR.conj().T
        c = X @ lam; Bn = np.outer(c, h.conj())/math.sqrt(nu); Bs = Bn + Bn.conj().T; QR = np.real(np.sum((X @ R)*X.conj(), axis=1)); Qn = np.abs(c)**2/nu; dP = (np.abs(Bs)**2 - 2*np.real(KR.conj()*Bs))/w3; sq = np.abs(Bs)**2/w3
        r = {"C_nu": 1.5*D*float(np.sum(Qn/om)), "C_R": 1.5*D*float(np.sum(QR/om)), "P_nu": D*float(dP.sum()), "P_R": D*float(np.sum(np.abs(KR)**2/w3)), "P_square": D*float(sq.sum()), "C_nu_rem": 1.5*D*float(np.sum((Qn/om)[~cl])), "P_nu_rem": D*float(dP[pm].sum()),
             "C_nu_by_mode": (1.5*D*Qn/om).tolist(), "c": np.abs(c).tolist()}
        r.update(C=r["C_nu"] + r["C_R"], P=r["P_nu"] + r["P_R"], k_nu=r["P_nu"] - r["C_nu"], k_nu_rem=r["P_nu_rem"] - r["C_nu_rem"]); out.append(r)
    return nu, mu, np.abs(h), out


def breathing(M, uC0):
    ew, Uw = np.linalg.eigh(4*np.asarray(ssc.Model(ssc.lie_su2(), T, 1.0, S0).hessV(M/2)).reshape(9, 9)); i = int(np.argmax(np.abs(Uw.T @ uC0.reshape(9)))); return (Uw[:, i]*np.sign(Uw[:, i] @ uC0.reshape(9))).reshape(3, 3)


def residual(M, dirs, parts):
    mus, ps = slc.sector(M, J, dirs); oms = np.sqrt(mus); w3 = 4*np.outer(oms, oms)*np.add.outer(oms, oms)**3; worst = 0.0
    for p, (K2, Qd) in zip(parts, ps):
        Cs = 1.5*D*float(np.sum(Qd/oms)); Ps = D*float(np.sum(K2/w3)); worst = max(worst, abs(p["C"] - Cs)/abs(Cs), abs(p["P"] - Ps)/abs(Ps))
    return worst


def main(fcf, fpole, fpair, out):
    cf = json.load(open(fcf)); pj = json.load(open(fpole)); pp = json.load(open(fpair)); res = {"inputs": {f.replace("\\", "/").split("/")[-1]: hashlib.sha256(open(f, "rb").read()).hexdigest() for f in (fcf, fpole, fpair)}}
    for k, v in res["inputs"].items(): print("input %s sha256 %s" % (k, v))
    M0 = np.array(cf["M0"]); uC0 = np.array(cf["uC"]); fields = {"centre": (M0, uC0)}
    for g2, v in pev.REBUILT.items(): M = np.diag([v["M"][0], v["M"][1], v["M"][1]]); fields["%g" % g2] = (M, breathing(M, uC0))
    F = {}; g1 = 0.0
    for name, (M, uC) in fields.items():
        nu, mu, h, parts = split(M, [UH, uC]); g1 = max(g1, residual(M, [UH, uC], parts)); F[name] = {"nu": nu, "mu": mu.tolist(), "h": h.tolist(), "H": parts[0], "C": parts[1]}
    print("gate 1: closed nu-parts + substituted R-parts against the registered routine, C and P, both directions, centre and two M*: largest relative residual %.1e  (%s, bound 1e-12)" % (g1, "PASS" if g1 < 1e-12 else "FAIL")); res["gate1"] = g1
    c = F["centre"]; g2v = [c["H"]["C"] - 9.884, c["H"]["C_nu"] - 9.178, c["C"]["C"] - 0.530]; print("gate 2: at the centre C_H(j=2) = %.5f (9.884), C^nu_H = %.5f (9.178), C_C(j=2) = %.5f (0.530)  (%s, tolerance 5e-4)" % (c["H"]["C"], c["H"]["C_nu"], c["C"]["C"], "PASS" if max(abs(x) for x in g2v) < 5e-4 else "FAIL")); res["gate2"] = g2v
    rows = []
    for s in SCAN:
        nu, mu, h, parts = split(s*MC, [UH, uC0]); rows.append({"s": s, "nu": nu, "H": parts[0], "C": parts[1], "residual": residual(s*MC, [UH, uC0], parts)})
    q = lambda r: (r["s"] - 1)**2*(r["C"]["k_nu"] - r["H"]["k_nu"]); lim = q(rows[-1]) + (q(rows[-1]) - q(rows[-2]))*(SCAN[-1] - 1)/(SCAN[-2] - SCAN[-1]); res["gate3"] = lim - 0.20705
    print("gate 3: (s - 1)^2 (k^nu_C - k^nu_H) -> %.6f against +0.20705 (linear extrapolation from s = %.4f, %.4f)  (%s, tolerance 1e-4)" % (lim, SCAN[-2], SCAN[-1], "PASS" if abs(lim - 0.20705) < 1e-4 else "FAIL"))

    print("\nsector j = 2, whole sector (and with the retained cluster removed):")
    for name in F:
        for u, tag in (("H", "Helike"), ("C", "breathing")):
            p = F[name][u]; print("  %-7s %-9s nu %.6f | C %.6f = C^nu %.6f + C_R %.6f | P %.6f = P^nu %+.6f (square %+.6f, cross %+.6f) + P_R %.6f | k^nu %+.6f (remainder sets: C^nu %.6f, P^nu %+.6f, k^nu %+.6f)" % (name, tag, F[name]["nu"], p["C"], p["C_nu"], p["C_R"], p["P"], p["P_nu"], p["P_square"], p["P_nu"] - p["P_square"], p["P_R"], p["k_nu"], p["C_nu_rem"], p["P_nu_rem"], p["k_nu_rem"]))
    print("  centre, C^nu by slice mode, Helike:    %s" % np.round(F["centre"]["H"]["C_nu_by_mode"], 4).tolist()); print("  centre, C^nu by slice mode, breathing: %s" % np.round(F["centre"]["C"]["C_nu_by_mode"], 4).tolist())
    print("\n   s        nu       |  k^nu Helike    k^nu breathing | (s-1)^2 (k^nu_C - k^nu_H) | nu C^nu_H | residual against the registered routine (not gated)")
    for r in rows: print("  %.4f  %.3e | %+14.4f  %+12.6f   | %+.6f                 | %.6f  | %.1e" % (r["s"], r["nu"], r["H"]["k_nu"], r["C"]["k_nu"], q(r), r["nu"]*r["H"]["C_nu"], r["residual"]))

    dk0 = pev.DK_REG; DH = pev.DH; Z2 = np.array(pj["z2"]); res["cases"] = {}; g4 = 0.0; kn = {n: (F[n]["H"]["k_nu_rem"], F[n]["C"]["k_nu_rem"]) for n in F}; dkR0 = dk0 - (kn["centre"][1] - kn["centre"][0])
    print("\nallocation at the centre: k^nu_H = %+.6f, k^nu_C = %+.6f, Delta k_R = %+.6f - (%+.6f) = %+.6f; kbar_R = 0 is the old kbar = %+.6f (old points: 0, %+.6f, %+.6f)" % (kn["centre"][0], kn["centre"][1], dk0, kn["centre"][1] - kn["centre"][0], dkR0, 0.5*(kn["centre"][0] + kn["centre"][1]), -dk0/2, dk0/2)); res["allocation"] = {"k_nu": kn, "Delta_k_R": dkR0}
    for g2, v in pev.REBUILT.items():
        g = "%g" % g2; gam = 8*g2; TH = CubicSpline(Z2, np.array(pj["T"][g][0])); TC = CubicSpline(Z2, np.array(pj["T"][g][1])); oldH = list(v["H"][2]); oldC = list(v["C"][2]); sh = pp["shifts"][g]
        newH = [(oldH[0][0] + sh["H2"], oldH[0][1])]; newC = [(oldC[0][0] + sh["C2"], oldC[0][1]), (oldC[1][0] + sh["C4"], oldC[1][1])]; dkM = pj["dk_rem_by_field"][g]; dkRM = dkM - (kn[g][1] - kn[g][0]); cases = []
        for kb, nm in ((0.0, "kbar_R = 0"), (-dkR0/2, "kbar_R = -Delta k_R/2"), (dkR0/2, "kbar_R = +Delta k_R/2")): cases += [(nm, kn["centre"], dk0, dkR0, kb, False), (nm + ", linearized", kn["centre"], dk0, dkR0, kb, True)]
        cases += [("kbar_R = 0, k^nu and Delta k at M*", kn[g], dkM, dkRM, 0.0, False)]; outr = {}; reg = pj["cases"][g]
        print("\ng^2 = %g  (registered: kbar = 0 %+.6f, all on Helike %+.6f, all on breathing %+.6f)\n  row: k_rem Helike, breathing | gap (with pair terms) | lowest Helike root, slow share, slow level | lowest neutral root, slow share" % (g2, reg["+ Delta k, kbar = 0"]["gap"], reg["+ Delta k, all on Helike"]["gap"], reg["+ Delta k, all on breathing"]["gap"]))
        for label, (kh, kc), dk, dkR, kb, lin in cases:
            kH = kh + kb - dkR/2; kC = kc + kb + dkR/2; a = ptp.solve(v["H"][0], v["H"][1], oldH, oldH, kH, -DH/2, TH, gam, False, lin); b = ptp.solve(v["C"][0], v["C"][1], oldC, oldC, kC, DH/2, TC, gam, False, lin)
            a1 = ptp.solve(v["H"][0], v["H"][1], oldH, newH, kH, -DH/2, TH, gam, False, lin); b1 = ptp.solve(v["C"][0], v["C"][1], oldC, newC, kC, DH/2, TC, gam, False, lin); ko = kb + 0.5*(kh + kc)
            ao = ptp.solve(v["H"][0], v["H"][1], oldH, oldH, ko - dk/2, -DH/2, TH, gam, False, lin); bo = ptp.solve(v["C"][0], v["C"][1], oldC, oldC, ko + dk/2, DH/2, TC, gam, False, lin); g4 = max(g4, abs(a["root"] - ao["root"]), abs(b["root"] - bo["root"]))
            ZH = 1 - gam*v["H"][1] + gam*kH; lev = math.sqrt((v["H"][0]**2 - gam*DH/2)/ZH) if not lin else math.sqrt((v["H"][0]**2 - gam*DH/2 - gam*kH*v["H"][0]**2)/(1 - gam*v["H"][1]))
            outr[label] = {"k_H": kH, "k_C": kC, "old_kbar": ko, "gap": 0.5*(b["root"] - a["root"]), "gap_pair_terms": 0.5*(b1["root"] - a1["root"]), "helike": a, "neutral": b, "helike_slow_level": lev}
            print("  %-36s %+9.4f, %+8.4f | %+.6f (%+.6f) | %.6f, %.3f, %.4f | %.6f, %.3f" % (label, kH, kC, outr[label]["gap"], outr[label]["gap_pair_terms"], a["root"], a["slow"], lev, b["root"], b["slow"]))
        res["cases"][g] = outr
    print("\ngate 4: roots against the old parametrization at kbar = kbar_R + (k^nu_H + k^nu_C)/2, all rows: largest difference %.1e  (%s, bound 1e-12)" % (g4, "PASS" if g4 < 1e-12 else "FAIL")); res["gate4"] = g4
    res["fields"] = F; res["ray"] = rows
    with open(out, "w") as f: json.dump(res, f, indent=1)
    print("written to %s" % out)


if __name__ == "__main__":
    main(*sys.argv[1:5])
