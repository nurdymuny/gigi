#!/usr/bin/env python3
"""pole_evaluation.py

One-loop pole equation for Helike and breathing with the remaining pair response evaluated at the pole (t = 3, s = 1.15).
  z^2 Z_u = Omega_u^2 + gamma H_u + gamma [chi_cl(0) - chi_cl(z)] - gamma z^4 T_u(z)
  Z_u = 1 - gamma C_cl,u + gamma k_rem,u,          chi_cl(z) = sum over retained pairs of 2 Delta S / (Delta^2 - z^2)
  T_u(z) = sum_j (j+1) sum'_nm |K'_nm|^2 / (4 w_n w_m D^3 (D^2 - z^2)),  D = w_n + w_m,   sum' = all pairs except both modes in a retained cluster
(chi(0) - chi(z) = -z^2 P - z^4 T, and P is already in k, so only z^4 T is added.)  T needs no cutoff.
Retained-block inputs: the rebuilt modes of the displaced-block receipt at the two fields M* (copied below).
Remainder inputs: Delta k_rem = k_breathing - k_Helike = +9.311449 (registered at the centre), Delta H = H_breathing - H_Helike = +1.45.
Only differences are fixed.  k_rem = kbar +- Delta k/2 and H = +- Delta H/2 (plus for breathing); declared before the run:
  primary kbar = 0;  varied kbar = -Delta k/2 (all on Helike) and +Delta k/2 (all on breathing).
Each case is solved with Z on the left as written, and linearized (gamma k_rem Omega_u^2 moved to the right).
Roots are labelled by order within a channel; the gap is (lowest neutral root - lowest Helike root)/2.  Weights: the shares of
d[left - right]/d(z^2) at the root: slow coordinate (Z), each retained pair, and the remaining pairs.
T is computed at the centre and at each M*; the M* value is used.  The raw sector remainder of Delta k at each M* (plus the registered
+0.111 and the j^-3 tail) is printed as a sensitivity row only.  Slow directions: Helike is fixed by symmetry; breathing is the eigenvector of the sourced slow Hessian at each field.
usage: python pole_evaluation.py centre_force.json OUT.json [jmax]
"""
import json, math, sys, time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
import six_shapes_check as ssc, sourced_log_check as slc

T, S0 = 3.0, 1.15; RETAINED = {2: 2, 4: 1}; DK_REG = 9.311449; DH = 1.45; OFFSET = 0.111; Z2 = np.linspace(2.8, 6.0, 65)
REBUILT = {  # displaced-block receipt, rebuilt_modes: slow frequency, cluster contact, retained pairs (Delta, S), lowest direct root
 0.002: {"M": [1.3278057525570346, 2.2973463979931914], "H": (2.182817231054394, 0.6319637307086502, [(2.2757528847200414, 0.09898775041820089)], 2.18992403156075),
         "C": (2.2078784821798654, 0.277370159147947, [(2.2757528847200414, 0.0010277460990575844), (2.274968207035395, 3.449329185211719)], 2.1319053106995045)},
 0.004: {"M": [1.3277058859779303, 2.294692795986383], "H": (2.1854140870283727, 0.6310841283911772, [(2.2777996698981355, 0.09769808508319941)], 2.199095445268203),
         "C": (2.2024372301924333, 0.2779591277072834, [(2.2777996698981355, 0.0008761742646887805), (2.283291886480773, 3.4232370579782416)], 2.0935811666724238)}}


def field_sums(M, dirs, jmax):
    """T_u on the grid (sectors to 60 and to jmax, and with mixed pairs dropped), raw sector k difference, cluster parts, identity check"""
    n = len(Z2); Tf = np.zeros((2, 2, n)); Tnm = np.zeros((2, n)); raw = np.zeros(2); cl = {"P": np.zeros(2), "C": np.zeros(2), "S": {}, "contact": {}}; sect = []; idn = np.zeros((2, 3)); zt = 2.2
    for j in range(1, jmax + 1):
        mu, parts = slc.sector(M, j, dirs); om = np.sqrt(mu); Ws = np.add.outer(om, om); D2 = Ws**2; pref = 4*np.outer(om, om); row = []
        for k, (K2, Qd) in enumerate(parts):
            A = K2/(pref*Ws**3); p0 = (j + 1)*float(A.sum()); c0 = 1.5*(j + 1)*float(np.sum(Qd/om)); row.append(p0 - c0); raw[k] += p0 - c0; Ar = A.copy(); An = A.copy()
            if j in RETAINED:
                nc = RETAINED[j]; cl["P"][k] += (j + 1)*float(A[:nc, :nc].sum()); cl["C"][k] += 1.5*(j + 1)*float(np.sum(Qd[:nc]/om[:nc])); cl["S"][(j, k)] = (j + 1)/(8*mu[0])*float(K2[:nc, :nc].sum()); cl["contact"][(j, k)] = 1.5*(j + 1)*float(np.sum(Qd[:nc]/om[:nc]))
                Ar[:nc, :nc] = 0; An[:nc, :] = 0; An[:, :nc] = 0
            t = np.array([(j + 1)*float(np.sum(Ar/(D2 - x))) for x in Z2]); Tf[1, k] += t; Tnm[k] += np.array([(j + 1)*float(np.sum(An/(D2 - x))) for x in Z2])
            if j <= 60: Tf[0, k] += t
            if j <= 12:
                K2r = K2.copy()
                if j in RETAINED: K2r[:RETAINED[j], :RETAINED[j]] = 0
                idn[k, 0] += (j + 1)*float(np.sum(K2r*Ws/pref*(1/D2 - 1/(D2 - zt**2)))); idn[k, 1] += (j + 1)*float(Ar.sum()); idn[k, 2] += (j + 1)*float(np.sum(Ar/(D2 - zt**2)))
        sect.append(row[1] - row[0])
    return {"T60": Tf[0], "T": Tf[1], "Tnomix": Tnm, "raw": float(raw[1] - raw[0]), "cluster": cl, "tail_c": float((jmax + 1)**3*sect[-1]), "identity": idn, "zt": zt}


def solve(om, contact, pairs, krem, H, Tfun, gam, linear=False):
    Om2 = om*om; Z = 1 - gam*contact + (0.0 if linear else gam*krem); rhs0 = Om2 + gam*H - (gam*krem*Om2 if linear else 0.0); chi0 = sum(2*s/d for d, s in pairs)
    chi = lambda z: sum(2*d*s/(d*d - z*z) for d, s in pairs); f = lambda z: z*z*Z - (rhs0 + gam*(chi0 - chi(z)) - gam*z**4*float(Tfun(z*z))); dmin = min(d for d, s in pairs)
    z = brentq(f, math.sqrt(Z2[0]) + 1e-6, dmin - 1e-10, xtol=1e-14, rtol=1e-15); x = z*z; dT = float(Tfun(x, 1)); wp = [gam*2*d*s/(d*d - x)**2 for d, s in pairs]; wr = gam*(2*x*float(Tfun(x)) + x*x*dT); tot = Z + sum(wp) + wr
    n = len(pairs) + 1; K = np.zeros((n, n)); K[0, 0] = rhs0 + gam*chi0 - gam*x*x*float(Tfun(x)); zd = np.ones(n); zd[0] = Z
    for i, (d, s) in enumerate(pairs, 1): K[i, i] = d*d; K[0, i] = K[i, 0] = math.sqrt(gam*2*d*s)
    par = abs(math.sqrt(np.linalg.eigvalsh(K/np.sqrt(np.outer(zd, zd)))[0]) - z)
    return {"root": z, "Z": Z, "level": math.sqrt(max(rhs0/Z, 0.0)), "slow": Z/tot, "pairs": [w/tot for w in wp], "rest": wr/tot, "parity": par}


def main(fjson, out, jmax=120):
    R = json.load(open(fjson)); M0 = np.array(R["M0"]); uC = np.array(R["uC"]); ev, U = np.linalg.eigh(4*np.asarray(ssc.Model(ssc.lie_su2(), T, 1.0, S0).hessV(M0/2)).reshape(9, 9)); dirs = [U[:, 3].reshape(3, 3), uC]; t0 = time.time(); res = {"jmax": jmax, "z2": Z2.tolist()}
    fields = {"centre": M0}; fields.update({"%g" % g2: np.diag([v["M"][0], v["M"][1], v["M"][1]]) for g2, v in REBUILT.items()}); F = {}; mod = ssc.Model(ssc.lie_su2(), T, 1.0, S0); slow_err = 0.0
    for name, M in fields.items():
        Hs = 4*np.asarray(mod.hessV(M/2)).reshape(9, 9); ew, Uw = np.linalg.eigh(Hs); i = int(np.argmax(np.abs(Uw.T @ uC.reshape(9)))); uCf = Uw[:, i]*np.sign(Uw[:, i] @ uC.reshape(9)); uH = dirs[0]; oH = math.sqrt(float(uH.reshape(9) @ Hs @ uH.reshape(9))); oC = math.sqrt(float(ew[i]))
        if name != "centre": slow_err = max(slow_err, abs(oH - REBUILT[float(name)]["H"][0]), abs(oC - REBUILT[float(name)]["C"][0]))
        F[name] = field_sums(M, [uH, uCf.reshape(3, 3)], jmax); F[name]["turn"] = float(math.acos(min(1.0, abs(float(uCf @ uC.reshape(9))))))
        print("  field %s done: slow frequencies %.9f (Helike), %.9f (breathing); breathing direction turned by %.2e rad  (%.0f s)" % (name, oH, oC, F[name]["turn"], time.time() - t0), flush=True)
    print("gate 0, slow frequencies at the two M* against the rebuilt receipt: largest difference %.1e  (%s, bound 1e-9)" % (slow_err, "PASS" if slow_err < 1e-9 else "FAIL")); res["gate_slow"] = slow_err
    c = F["centre"]; idn = c["identity"]; zt = c["zt"]; e1 = max(abs(idn[k, 0] - (-zt**2*idn[k, 1] - zt**4*idn[k, 2])) for k in range(2)); e2 = min(abs(idn[k, 0] - (-2*zt**2*idn[k, 1] - zt**4*idn[k, 2])) for k in range(2))
    print("gate 1, chi(0) - chi(z) = -z^2 P - z^4 T on the pairs of j <= 12 at z = %.1f: residual %.1e (PASS if < 1e-10: %s); with z^2 P counted twice the residual is %.3f (must fail: %s)" % (zt, e1, "PASS" if e1 < 1e-10 else "FAIL", e2, "fails" if e2 > 1e-3 else "DOES NOT FAIL")); res["gate_identity"] = [e1, e2]
    worst = 0.0
    for g2, v in REBUILT.items():
        cl = F["%g" % g2]["cluster"]; worst = max(worst, abs(cl["S"][(2, 0)] - v["H"][2][0][1]), abs(cl["S"][(2, 1)] - v["C"][2][0][1]), abs(cl["S"][(4, 1)] - v["C"][2][1][1]), abs(cl["contact"][(2, 0)] + cl["contact"][(4, 0)] - v["H"][1]), abs(cl["contact"][(2, 1)] + cl["contact"][(4, 1)] - v["C"][1]))
    print("gate 2, cluster strengths and contacts at the two M* against the rebuilt receipt: largest difference %.1e  (%s, bound 1e-8)" % (worst, "PASS" if worst < 1e-8 else "FAIL")); res["gate_cluster"] = worst
    conv = max(float(np.max(np.abs(F[n]["T60"]/F[n]["T"] - 1))) for n in F); half = max(float(np.max(np.abs(CubicSpline(Z2[::2], F[n]["T"][k][::2])(Z2[1::2])/F[n]["T"][k][1::2] - 1))) for n in F for k in range(2)); mix = [float(F["centre"]["Tnomix"][k][np.argmin(np.abs(Z2 - 4.84))]/F["centre"]["T"][k][np.argmin(np.abs(Z2 - 4.84))]) for k in range(2)]
    print("gate 3, T: sectors to 60 against %d differ by at most %.1e; spline on half the grid misses the other half by at most %.1e (%s, bound 1e-6); with mixed pairs dropped T falls to %.3f (Helike) and %.3f (breathing) of its value at z = 2.2" % (jmax, conv, half, "PASS" if half < 1e-6 else "FAIL", mix[0], mix[1])); res["gate_T"] = [conv, half, mix]
    for n in F:
        tail = F[n]["tail_c"]*0.5/(jmax + 1.5)**2; dkc = F[n]["cluster"]["P"][1] - F[n]["cluster"]["C"][1] - F[n]["cluster"]["P"][0] + F[n]["cluster"]["C"][0]; F[n]["dk_rem"] = F[n]["raw"] - dkc + tail + OFFSET
        i = int(np.argmin(np.abs(Z2 - 4.84))); print("field %-7s T_Helike(2.2) = %.6f, T_breathing(2.2) = %.6f | raw remainder of Delta k + tail + 0.111 = %+.6f (clusters %+.6f)" % (n, F[n]["T"][0][i], F[n]["T"][1][i], F[n]["dk_rem"], dkc))
    ok = abs(F["centre"]["dk_rem"] - DK_REG) < 2e-3; print("gate 4, the centre value by this route against the registered %+.6f: difference %+.1e  (%s, bound 2e-3)" % (DK_REG, F["centre"]["dk_rem"] - DK_REG, "PASS" if ok else "FAIL")); res["dk_rem_by_field"] = {n: F[n]["dk_rem"] for n in F}
    zero = lambda x, nu=0: 0.0; res["cases"] = {}; pw = 0.0
    for g2, v in REBUILT.items():
        gam = 8*g2; Fm = F["%g" % g2]; TH = CubicSpline(Z2, Fm["T"][0]); TC = CubicSpline(Z2, Fm["T"][1]); b = [solve(*v["H"][:3], 0.0, 0.0, zero, gam), solve(*v["C"][:3], 0.0, 0.0, zero, gam)]
        e = max(abs(b[0]["root"] - v["H"][3]), abs(b[1]["root"] - v["C"][3])); print("\ng^2 = %g: rebuilt block reproduced to %.1e  (%s, bound 1e-10)" % (g2, e, "PASS" if e < 1e-10 else "FAIL")); rows = {}
        def case(label, kH, kC, hH, hC, tH, tC, lin=False):
            a = solve(*v["H"][:3], kH, hH, tH, gam, lin); c2 = solve(*v["C"][:3], kC, hC, tC, gam, lin); rows[label] = {"gap": 0.5*(c2["root"] - a["root"]), "helike": a, "neutral": c2}
            print("  %-46s gap %+.6f | Helike %.6f (slow %.3f, level %.4f) | neutral %.6f (slow %.3f, j=4 pair %.3f, rest %.3f)" % (label, rows[label]["gap"], a["root"], a["slow"], a["level"], c2["root"], c2["slow"], c2["pairs"][-1], c2["rest"])); return max(a["parity"], c2["parity"])
        pw = max(pw, case("rebuilt block", 0, 0, 0, 0, zero, zero), case("+ remaining pair response", 0, 0, 0, 0, TH, TC), case("+ Delta H", 0, 0, -DH/2, DH/2, TH, TC))
        for dk, tag in ((DK_REG, ""), (Fm["dk_rem"], ", Delta k at M*")):
            for kb, nm in ((0.0, "kbar = 0"), (-dk/2, "all on Helike"), (dk/2, "all on breathing")):
                if tag and kb != 0.0: continue
                pw = max(pw, case("+ Delta k, %s%s" % (nm, tag), kb - dk/2, kb + dk/2, -DH/2, DH/2, TH, TC)); pw = max(pw, case("+ Delta k, %s%s, linearized" % (nm, tag), kb - dk/2, kb + dk/2, -DH/2, DH/2, TH, TC, True))
        res["cases"]["%g" % g2] = rows
    print("\ngate 5, Schur root against the direct pencil with T frozen at the root, all cases: %.1e  (%s, bound 1e-10)" % (pw, "PASS" if pw < 1e-10 else "FAIL")); res["gate_parity"] = pw
    res["T"] = {n: F[n]["T"].tolist() for n in F}
    with open(out, "w") as f: json.dump(res, f, indent=1)
    print("written to %s  (%.0f s)" % (out, time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 120)
