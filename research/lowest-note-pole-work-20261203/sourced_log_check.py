#!/usr/bin/env python3
"""sourced_log_check.py

Logarithmic slopes of the proper-time-cut kinetic sums at the sourced centre (t = 3, s = 1.15), for Helike and breathing separately.
With one proper-time cutoff eps,
  P_u(eps) = sum_j (j+1) sum_nm |K'_nm|^2 (1/(4 sqrt pi)) int_eps^inf ds s^(3/2) int_0^1 da a(1-a) exp(-s [a mu_n + (1-a) mu_m])
  C_u(eps) = (3/2) sum_j (j+1) sum_n Q_nn erfc(sqrt(eps mu_n)) / w_n
so the slopes are exact sums at proper time s = eps, with no fit of a logarithm:
  -dP_u/dlog(eps) = PhiP_u(s) = s^(5/2)/(4 sqrt pi) sum_j (j+1) sum_nm |K'_nm|^2 exp(-s min(mu_n, mu_m)) phi(s |mu_n - mu_m|)
  -dC_u/dlog(eps) = PhiC_u(s) = (3/2) sqrt(s/pi) sum_j (j+1) sum_n Q_nn exp(-s mu_n)
  phi(y) = int_0^1 a(1-a) exp(-a y) da = [(y - 2) + (y + 2) exp(-y)] / y^3
Expected limits as s -> 0 for a unit direction: PhiP -> (2/3) Vol/(16 pi^2) = 0.144338,  PhiC -> 8 Vol/(16 pi^2) = 1.732051.
This script computes the slopes only.  It does not compute P, C, their finite parts or any difference between directions.

Gates
  A. the sector routine reproduces the receipt strengths and contacts of the j = 2 and j = 4 clusters;
  B. for single sectors, int_0^inf PhiP ds/s and int_0^inf PhiC ds/s return the uncut sector sums;
  C. truncation: sectors above jmax - 10 change no slope by more than 1e-6 at the smallest s;
  D. each of the four limits within 0.2 percent of its expected value.  Declared before the run: the limit is the intercept of a
     least-squares polynomial of degree 5 in sqrt(s) on the whole grid, sectors j >= 1.  Other fits are printed as sensitivity:
     degrees 4 to 6 in sqrt(s) on three ranges, the same with the sector j = 0 added, and fits in integer powers of s only.
usage: python sourced_log_check.py centre_force.json OUT.json [jmax]
"""
import json, math, sys, time
import numpy as np
from scipy import integrate
import fast_blocks as fb, six_shapes_check as ssc

T, S0 = 3.0, 1.15; E3 = fb.EPS; VOL = 2*math.pi**2*math.sqrt(T); EXP_P = (2/3)*VOL/(16*math.pi**2); EXP_C = 8*VOL/(16*math.pi**2)
SGRID = np.geomspace(0.002, 0.04, 24)
RECEIPT = {(2, "H"): (0.10029090044791072, 0.4692284913423634), (2, "C"): (0.0011911438226813484, 0.27355766329104103),
           (4, "H"): (0.0, 0.16362635979510315), (4, "C"): (3.4758244807000893, 0.0032289322691401072)}


def sector(M, j, dirs):
    """slice eigenvalues; for each direction |K'_nm|^2 in the eigenbasis (transported frame) and the diagonal of Q"""
    d = j + 1; Gam = fb.gauge(M, T, j); r = Gam.shape[1]; Q, _ = np.linalg.qr(Gam, mode="complete"); N = Q[:, r:]; del Q
    L = fb.curl(M, T, j); Bf, _ = fb.magnetic(M, T); G9 = np.einsum("ic,ijk,abc->jakb", Bf, E3, E3).reshape(9, 9); N3 = N.reshape(9, d, -1)
    X = L @ N; HN = L.conj().T @ X + np.einsum("pq,qdn->pdn", G9, N3).reshape(9*d, -1); K = N.conj().T @ HN; mu, V = np.linalg.eigh(0.5*(K + K.conj().T))
    GtG = Gam.conj().T @ Gam; Tm = np.linalg.solve(GtG, Gam.conj().T @ HN); c = np.array([2*math.sqrt(T), 2/math.sqrt(T), 2/math.sqrt(T)]); out = []
    for u in dirs:
        D9 = np.einsum("kb,ikl,abc->ialc", u, E3, E3).reshape(9, 9); g9 = np.einsum("kb,abc->kac", u, E3).reshape(9, 3)
        dB = -c[:, None]*u + np.einsum("ijk,abc,ja,kb->ic", E3, E3, M, u); dG9 = np.einsum("ic,ijk,abc->jakb", dB, E3, E3).reshape(9, 9)
        XY = X.conj().T @ np.einsum("pq,qdn->pdn", D9, N3).reshape(9*d, -1); dGN = np.einsum("cp,pdn->cdn", g9.conj().T, N3).reshape(3*d, -1); Bm = dGN.conj().T @ Tm
        Kp = XY + XY.conj().T + N.conj().T @ np.einsum("pq,qdn->pdn", dG9, N3).reshape(9*d, -1) - Bm - Bm.conj().T; Kp = V.conj().T @ Kp @ V
        rho = dGN @ V; out.append((np.abs(Kp)**2, np.real(np.sum(rho.conj()*np.linalg.solve(GtG, rho), axis=0))))
    return mu, out


def phi(y):
    out = np.empty_like(y); small = y < 0.3; ys = y[small]; acc = np.zeros_like(ys); term = np.ones_like(ys)
    for k in range(14): acc += term/((k + 2)*(k + 3)); term = -term*ys/(k + 1)
    out[small] = acc; yl = y[~small]; out[~small] = ((yl - 2) + (yl + 2)*np.exp(-yl))/yl**3; return out


def slopes(mu, parts, j, sgrid):
    """PhiP and PhiC of one sector, per direction, on the grid"""
    lo = np.minimum.outer(mu, mu); dl = np.abs(np.subtract.outer(mu, mu)); P = np.zeros((len(parts), len(sgrid))); C = np.zeros_like(P)
    for i, s in enumerate(sgrid):
        ker = np.exp(-s*lo)*phi(s*dl); e = np.exp(-s*mu)
        for k, (K2, Qd) in enumerate(parts): P[k, i] = (j + 1)*s**2.5/(4*math.sqrt(math.pi))*float(np.sum(K2*ker)); C[k, i] = 1.5*(j + 1)*math.sqrt(s/math.pi)*float(Qd @ e)
    return P, C


def intercepts(F, sgrid):
    rows = {}; x = np.sqrt(sgrid/sgrid.max())
    for name, m in (("whole grid", sgrid > 0), ("s <= 0.02", sgrid <= 0.0201), ("s >= 0.004", sgrid >= 0.00399)):
        for deg in (4, 5, 6): rows["sqrt(s) degree %d, %s" % (deg, name)] = float(np.polynomial.polynomial.polyfit(x[m], F[m], deg)[0])
        for deg in (2, 3): rows["s degree %d, %s" % (deg, name)] = float(np.polynomial.polynomial.polyfit(x[m]**2, F[m], deg)[0])
    return rows


def main(fjson, out, jmax=165):
    R = json.load(open(fjson)); M0 = np.array(R["M0"]); uC = np.array(R["uC"]); ev, U = np.linalg.eigh(4*np.asarray(ssc.Model(ssc.lie_su2(), T, 1.0, S0).hessV(M0/2)).reshape(9, 9)); uH = U[:, 3].reshape(3, 3)
    dirs = [uH, uC]; names = ("Helike", "breathing"); res = {"expected": {"P": EXP_P, "C": EXP_C}, "jmax": jmax, "s": SGRID.tolist()}; t0 = time.time()
    print("expected limits: PhiP %.6f, PhiC %.6f; directions Helike = (M22 - M33)/sqrt 2 component %.4f, breathing (M11, sqrt2 M22) = (%.6f, %.6f)" % (EXP_P, EXP_C, uH[1, 1], uC[0, 0], math.sqrt(2)*uC[1, 1]))
    worst = 0.0
    for j, ncl in ((2, 2), (4, 1)):
        mu, parts = sector(M0, j, dirs)
        for k, nm in enumerate("HC"):
            st = (j + 1)/(8*mu[0])*float(parts[k][0][:ncl, :ncl].sum()); ct = 1.5*(j + 1)*float(np.sum(parts[k][1][:ncl]/np.sqrt(mu[:ncl]))); worst = max(worst, abs(st - RECEIPT[(j, nm)][0]), abs(ct - RECEIPT[(j, nm)][1]))
    res["gate_A"] = worst; print("gate A, cluster strengths and contacts against the receipt: largest difference %.1e  (%s, bound 1e-9)" % (worst, "PASS" if worst < 1e-9 else "FAIL"))
    worst = 0.0
    for j in (1, 4, 9):
        mu, parts = sector(M0, j, dirs); om = np.sqrt(mu); lg = np.linspace(math.log(1e-18), math.log(60/mu.min()), 12001); sg = np.exp(lg); Pq, Cq = slopes(mu, parts, j, sg)
        for k in range(2):
            Pu = (j + 1)*float(np.sum(parts[k][0]/(4*np.outer(om, om)*np.add.outer(om, om)**3))); Cu = 1.5*(j + 1)*float(np.sum(parts[k][1]/om)); worst = max(worst, abs(integrate.simpson(Pq[k], x=lg)/Pu - 1), abs(integrate.simpson(Cq[k], x=lg)/Cu - 1))
    res["gate_B"] = worst; print("gate B, slopes integrate back to the uncut sector sums (j = 1, 4, 9): largest relative difference %.1e  (%s, bound 1e-6)" % (worst, "PASS" if worst < 1e-6 else "FAIL"))
    P1 = np.zeros((2, len(SGRID))); C1 = np.zeros_like(P1); P0 = np.zeros_like(P1); C0 = np.zeros_like(P1); Pcut = np.zeros_like(P1); Ccut = np.zeros_like(P1)
    for j in range(0, jmax + 1):
        mu, parts = sector(M0, j, dirs); P, C = slopes(mu, parts, j, SGRID)
        if j == 0: P0, C0 = P, C
        else:
            P1 += P; C1 += C
            if j <= jmax - 10: Pcut += P; Ccut += C
        if j % 25 == 0: print("  j = %d  (%.0f s)" % (j, time.time() - t0), flush=True)
    tr = max(float(np.max(np.abs(P1[:, 0] - Pcut[:, 0])/np.abs(P1[:, 0]))), float(np.max(np.abs(C1[:, 0] - Ccut[:, 0])/np.abs(C1[:, 0]))))
    res["gate_C"] = tr; print("gate C, truncation: sectors above j = %d change the slopes at s = %.3g by at most %.1e  (%s, bound 1e-6)" % (jmax - 10, SGRID[0], tr, "PASS" if tr < 1e-6 else "FAIL"))
    res["PhiP_j_ge_1"] = P1.tolist(); res["PhiC_j_ge_1"] = C1.tolist(); res["PhiP_j0"] = P0.tolist(); res["PhiC_j0"] = C0.tolist(); res["fits"] = {}; ok = True
    for k, nm in enumerate(names):
        for q, F1, F0, ex in (("P", P1[k], P0[k], EXP_P), ("C", C1[k], C0[k], EXP_C)):
            a = intercepts(F1, SGRID); b = intercepts(F1 + F0, SGRID); prim = a["sqrt(s) degree 5, whole grid"]; ok = ok and abs(prim/ex - 1) < 2e-3; va = np.array([v for q2, v in a.items() if q2.startswith("sqrt")])/ex; vb = np.array([v for q2, v in a.items() if q2.startswith("s degree")])/ex; vc = np.array([v for q2, v in b.items() if q2.startswith("sqrt")])/ex
            print("%-9s Phi%s: at s = %.3g, %.3g, %.3g: %.6f %.6f %.6f | limit %.6f = %.5f x expected  (%s) | nine sqrt(s) fits: %.5f to %.5f; same with j = 0 added: %.5f to %.5f; six fits in integer powers only: %.5f to %.5f" % (nm, q, SGRID[0], SGRID[6], SGRID[12], F1[0], F1[6], F1[12], prim, prim/ex, "PASS" if abs(prim/ex - 1) < 2e-3 else "FAIL", va.min(), va.max(), vc.min(), vc.max(), vb.min(), vb.max()))
            res["fits"]["%s %s" % (nm, q)] = {"primary": prim, "ratio": prim/ex, "j_ge_1": a, "j_ge_0": b}
    res["gate_D"] = bool(ok); print("gate D, four limits within 0.2 percent: %s" % ("PASS" if ok else "FAIL"))
    with open(out, "w") as f: json.dump(res, f, indent=1)
    print("written to %s  (%.0f s)" % (out, time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 165)
