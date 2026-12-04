#!/usr/bin/env python3
"""pair_terms_pole.py

Part 1.  Squared near-null Gauss charge of each retained pair (t = 3), with the conventions and formulas of pair_gauss_check.py:
  one quantum N:   D_N = sum_g [ (tau^+ tau)_NN + (kappa kappa^+)_NN ]
  pair Psi:        D_P = sum_g [ || tau Psi + Psi tau^T ||^2 + 2 tr(Psi^+ kappa kappa^+ Psi) ],        energy shift (gamma / 2 nu) D
  H2 = pair of the j = 2 cluster that the Helike direction couples to;  C2, C4 = pairs of the j = 2 and j = 4 clusters that the breathing direction couples to;
  Psi_MN ~ <v_M| K'_u |conj v_N> on the cluster, all multiplicity labels.  The charge is applied in the whole space and squared; nothing is projected first.
State set: all slice modes of sectors 0, 2, 4, 6 (a sector-2 generator takes the j = 4 cluster into 2, 4, 6).  Slow sector: the sourced Hessian on the
complement of the homogeneous gauge directions (the same six modes as before at a sourced centre).
Fields: M = s M_MC with the source at s (scan), and the two rebuilt M* of the displaced-block receipt with the source at s = 1.15.

Part 2.  Pole equation of pole_evaluation.py with each retained pair's own term:
  z^2 Z_u = Omega_u^2 + gamma H_u + gamma [ chi_0 - chi(z) ] - gamma z^4 T_u(z),       chi(z) = sum_P 2 Delta'_P S_P / (Delta'_P^2 - z^2)
  Delta'_P = Delta_P + gamma D_P / (2 nu),  D_P and nu at each M*;  S_P unchanged.
  primary: chi_0 = sum_P 2 S_P / Delta_P   (rebuilt levels: the tree and first-order curvature is held)
  control: chi_0 = sum_P 2 S_P / Delta'_P  (the static curvature is held)
First order in the pair's Coulomb term: no mixing of the pair with other two-quantum states.  T_u, Delta k, Delta H and the allocations are those of
pole_evaluation.py (T is read from its receipt).  Roots are in the units of that script; the gap is (lowest neutral root - lowest Helike root)/2.

Gates, declared before the run
  1. the rule is exact: orthonormality of basis functions (sectors 0 to 6); all triple products (6, 2, 4) against a finer rule; bound 1e-12
  2. Leibniz rule D_A[lam, mu] = [D_A lam, mu] + [lam, D_A mu] across sectors 2 x 4 -> 2, 4, 6; bound 1e-12
  3. conjugation closure, slow modes orthonormal and orthogonal to the gauge directions, Helike doublet, pair symmetry and support, cluster degeneracy; bound 1e-10
  4. regression: every row of pair_gauss_check.json (nu and the six squared charges, eight values of s); bound 1e-9
  5. Parseval on the cluster columns: the norm of [lam_g, v_N] equals the sum over sectors 0 to 6, and its slice part equals sum_M |t_MN|^2; bound 1e-10
  6. C4: one-body part = 2 D(lone j = 4 quantum) (one mode, five labels); bound 1e-10
  7. limit s -> 1 from above, linear extrapolation from s = 1.001 and 1.0002, tolerance 1e-4:  D(lone j = 4 quantum) -> 2,  D(C2) -> 0,  D(C4) -> 1.
     Premise for C4: at the flat connection the lowest j = 4 mode is the J = 2 part of (L = 1) x (colour S = 1); a J = 0 pair of two such quanta has
     (L, S) = (0,0), (1,1), (2,2) with weights 5 (2L+1) {1 1 2; 1 1 L}^2 = 5/9, 5/12, 1/36, and D = sum_S w_S S(S+1) = 1.
  8. at the two M*: slow frequencies, pair levels 2 sqrt(mu) and strengths S against the rebuilt receipt; bound 1e-8
  9. with the pair terms off, every registered gap of pole_evaluation.json; bound 1e-9.  Schur root against the direct pencil; bound 1e-10
Added after the first run; the gate text above is unchanged and gate 7 stands as declared (two of its three targets were missed).
  The first run printed a gauge share taken as the largest ratio over single columns and generators, which is dominated by columns whose image is almost zero.
  It is replaced by sums over the three generators, averaged over the cluster: the norm of [lam_g, v_N], its part inside the cluster, its slice part by sector,
  and its part along gauge directions.  These are reported, not gated.
usage: python pair_terms_pole.py pair_gauss_check.json pole_evaluation.json OUT.json
"""
import hashlib, json, math, sys, time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
import fast_blocks as fb, six_shapes_check as ssc, pair_gauss_check as pgc, pole_evaluation as pev

T = 3.0; E3 = fb.EPS; MC = pgc.MC; UH = pgc.UH; S0 = 1.15; SCAN = (1.15, 1.08, 1.04, 1.02, 1.01, 1.005, 1.001, 1.0002); PAIRS = {"H2": 2, "C2": 2, "C4": 4}


def build(M, src, R, Phi):
    """slice modes of sectors 0, 2, 4, 6 at the field M, their values on the rule, the charge matrices t_g, and the Parseval sums for the cluster columns"""
    A, B, C, Wt = R; nn = len(Wt); info = {}; Hs = 4*np.asarray(ssc.Model(ssc.lie_su2(), T, 1.0, src).hessV(M/2)).reshape(9, 9); G0 = np.asarray(fb.gauge(M, T, 0)); assert np.abs(G0.imag).max() < 1e-13
    G0 = G0.real; Q, _ = np.linalg.qr(G0, mode="complete"); N0 = Q[:, G0.shape[1]:]; K0 = N0.T @ Hs @ N0; es, V0 = np.linalg.eigh(0.5*(K0 + K0.T)); Us = N0 @ V0; assert Us.shape[1] == 6 and es.min() > 1e-6, es
    lamH = float(UH.reshape(9) @ Hs @ UH.reshape(9)); dbl = np.nonzero(np.abs(es - lamH) < 1e-7)[0]; assert len(dbl) == 2, (es, lamH)
    Pd = Us[:, dbl].copy(); h = Pd @ (Pd.T @ UH.reshape(9)); h /= np.linalg.norm(h); o = Pd[:, 0] - h*(h @ Pd[:, 0])
    if np.linalg.norm(o) < 1e-6: o = Pd[:, 1] - h*(h @ Pd[:, 1])
    Us[:, dbl[0]] = h; Us[:, dbl[1]] = o/np.linalg.norm(o); iH = int(dbl[0]); iC = int([i for i in range(6) if np.sum(np.abs(es - es[i]) < 1e-8) == 1][0]); uC = Us[:, iC].reshape(3, 3)
    info.update(iH=iH, iC=iC, slow_defect=float(max(abs(es[dbl[0]] - es[dbl[1]]), np.linalg.norm(h - UH.reshape(9)), np.abs(G0.T @ Us).max(), np.abs(Us.T @ Us - np.eye(6)).max())))
    sec = [0]*6; mode = list(range(6)); pl = [0]*6; w = np.sqrt(es).tolist(); vals = [pgc.values(Us.T.reshape(6, 9, 1).astype(complex), Phi[0]).reshape(6, nn, 9)]; Ns = {0: N0.astype(complex)}; Kp = {}
    for j in (2, 4, 6):
        mu, Wf, Gam, H, Lc, N, V = pgc.sector_modes(M, j); d = j + 1; vals.append(pgc.values(Wf.T.reshape(-1, 9, d), Phi[j]).reshape(-1, nn, 9)); Ns[j] = N; info["mu%d" % j] = [float(x) for x in mu[:4]]
        for m in range(len(mu)): sec += [j]*d; mode += [m]*d; pl += list(range(d)); w += [math.sqrt(mu[m])]*d
        if j == 2:
            nu, Gv = np.linalg.eigh(Gam.conj().T @ Gam); info["nu"] = float(nu[0]); lam = pgc.values(Gv[:, :1].T.reshape(1, 3, d), Phi[2])[0]
            Kp["H2"] = pgc.kprime(M, 2, UH, Gam, H, Lc, N, V)[:2, :2]; Kp["C2"] = pgc.kprime(M, 2, uC, Gam, H, Lc, N, V)[:2, :2]
        if j == 4: Kp["C4"] = pgc.kprime(M, 4, uC, Gam, H, Lc, N, V)[:1, :1]; info["KH4"] = float(abs(pgc.kprime(M, 4, UH, Gam, H, Lc, N, V)[0, 0]))
    vals = np.concatenate(vals, 0); w = np.array(w); sec = np.array(sec); mode = np.array(mode); pl = np.array(pl); ns = len(w); vw = (vals.conj()*Wt[None, :, None]).reshape(ns, -1); Cbar = vw @ vals.conj().reshape(ns, -1).T
    info["conj_closure"] = float(np.abs(Cbar.conj().T @ Cbar - np.eye(ns)).max()); info["cluster_split"] = float(abs(info["mu2"][1] - info["mu2"][0]))
    v4 = vals.reshape(ns, nn, 3, 3); tg = []; par = [0.0, 0.0]; img = {2: np.zeros(6), 4: np.zeros(6)}; cols = np.nonzero(((sec == 2) & (mode < 2)) | ((sec == 4) & (mode < 1)))[0]
    for pg in range(3):
        tv = (v4 @ np.einsum("abc,nc->nab", E3, lam[pg])[None]).reshape(ns, nn, 9); t = vw @ tv.reshape(ns, -1).T; tg.append(t)
        for c in cols:
            f = tv[c]; tot = float(np.sum(Wt*np.sum(np.abs(f)**2, 1))); acc = 0.0
            for q in (0, 2, 4, 6):
                cf = np.einsum("npq,n,nr->prq", Phi[q].conj(), Wt, f).reshape(q + 1, -1); acc += float(np.sum(np.abs(cf)**2)); par[1] = max(par[1], abs(float(np.sum(np.abs(cf @ Ns[q].conj())**2)) - float(np.sum(np.abs(t[sec == q, c])**2))))
            par[0] = max(par[0], abs(acc - tot)); sc = int(sec[c]); same = (sec == sc) & (mode < (2 if sc == 2 else 1)); nc = float(np.sum(sec[cols] == sc))
            img[sc] += np.array([tot, float(np.sum(np.abs(t[same, c])**2))] + [float(np.sum(np.abs(t[sec == q, c])**2)) for q in (0, 2, 4, 6)])/nc
        del tv
    return {"w": w, "sector": sec, "mode": mode, "p": pl, "t": tg, "Cbar": Cbar, "info": info, "Kp": Kp, "parseval": par, "image": {k: v.tolist() for k, v in img.items()}}


def pair_state(S, j, K):
    sec, mode, pl = S["sector"], S["mode"], S["p"]; ns = len(sec); cl = np.nonzero((sec == j) & (mode < K.shape[0]))[0]; F = np.zeros((ns, ns), complex)
    for a in cl:
        for b in cl:
            if pl[a] == pl[b]: F[a, b] = K[mode[a], mode[b]]
    Psi = F @ S["Cbar"]; n2 = float(np.linalg.norm(Psi)**2); out = abs(n2 - float(np.linalg.norm(Psi[np.ix_(cl, cl)])**2))/n2; asym = float(np.linalg.norm(Psi - Psi.T))/math.sqrt(n2); Psi = 0.5*(Psi + Psi.T)
    return Psi/np.linalg.norm(Psi), max(out, asym)


def charges(S):
    w, sec, mode, info = S["w"], S["sector"], S["mode"], S["info"]; sw = np.sqrt(w); one = {"helike": info["iH"], "breathing": info["iC"], "quantum j=2": int(np.nonzero((sec == 2) & (mode == 0))[0][0]), "quantum j=4": int(np.nonzero((sec == 4) & (mode == 0))[0][0])}
    P = {k: pair_state(S, j, S["Kp"][k]) for k, j in PAIRS.items()}; D = {k: 0.0 for k in list(one) + list(P) + [k + x for k in P for x in (" one-body", " two-body")]}
    for t in S["t"]:
        X = t*(w[None, :] - w[:, None])/sw[:, None]/sw[None, :]; tau = -0.5j*np.add.outer(w, w)/np.outer(sw, sw)*t; kk = 0.25*(X @ X.conj().T); tt = tau.conj().T @ tau
        for k, i in one.items(): D[k] += float(np.real(tt[i, i] + kk[i, i]))
        for k, (Psi, _) in P.items():
            tp = tau @ Psi; pt = Psi @ tau.T; D[k + " one-body"] += float(np.real(2*np.trace(Psi.conj().T @ (tt + kk) @ Psi))); D[k + " two-body"] += float(np.real(2*np.sum(tp.conj()*pt))); D[k] += float(np.linalg.norm(tp + pt)**2 + np.real(2*np.trace(Psi.conj().T @ kk @ Psi)))
    D["defect"] = max(v[1] for v in P.values()); return D


def leibniz24(R, Phi, M, seed=7):
    A, B, C, Wt = R; rng = np.random.default_rng(seed); worst = 0.0; G = {j: fb.gauge(M, T, j) for j in (2, 4, 6)}
    for p1, p2 in ((0, 0), (1, 3), (2, 4), (0, 2)):
        l1 = rng.normal(size=(3, 3)) + 1j*rng.normal(size=(3, 3)); l2 = rng.normal(size=(3, 5)) + 1j*rng.normal(size=(3, 5)); f1 = np.einsum("cq,nq->nc", l1, Phi[2][:, p1, :]); f2 = np.einsum("cq,nq->nc", l2, Phi[4][:, p2, :])
        d1 = np.einsum("rq,nq->nr", (G[2] @ l1.reshape(9)).reshape(9, 3), Phi[2][:, p1, :]).reshape(-1, 3, 3); d2 = np.einsum("rq,nq->nr", (G[4] @ l2.reshape(15)).reshape(9, 5), Phi[4][:, p2, :]).reshape(-1, 3, 3)
        rhs = np.einsum("abc,nkb,nc->nka", E3, d1, f2) + np.einsum("abc,nb,nkc->nka", E3, f1, d2); br = np.einsum("abc,nb,nc->na", E3, f1, f2); lhs = np.zeros_like(rhs)
        for q in (2, 4, 6):
            cf = np.einsum("npq,n,na->paq", Phi[q].conj(), Wt, br)
            for P in range(q + 1): lhs += np.einsum("rq,nq->nr", (G[q] @ cf[P].reshape(-1)).reshape(9, q + 1), Phi[q][:, P, :]).reshape(-1, 3, 3)
        worst = max(worst, float(np.abs(lhs - rhs).max()/np.abs(rhs).max()))
    return worst


def solve(om, contact, old, new, krem, H, Tfun, gam, static=False, linear=False):
    Z2 = pev.Z2; Om2 = om*om; Z = 1 - gam*contact + (0.0 if linear else gam*krem); rhs0 = Om2 + gam*H - (gam*krem*Om2 if linear else 0.0); chi0 = sum(2*s/d for d, s in (new if static else old))
    chi = lambda z: sum(2*d*s/(d*d - z*z) for d, s in new); f = lambda z: z*z*Z - (rhs0 + gam*(chi0 - chi(z)) - gam*z**4*float(Tfun(z*z))); dmin = min(d for d, s in new)
    z = brentq(f, math.sqrt(Z2[0]) + 1e-6, dmin - 1e-10, xtol=1e-14, rtol=1e-15); x = z*z; wp = [gam*2*d*s/(d*d - x)**2 for d, s in new]; wr = gam*(2*x*float(Tfun(x)) + x*x*float(Tfun(x, 1))); tot = Z + sum(wp) + wr
    n = len(new) + 1; K = np.zeros((n, n)); K[0, 0] = rhs0 + gam*chi0 - gam*x*x*float(Tfun(x)); zd = np.ones(n); zd[0] = Z
    for i, (d, s) in enumerate(new, 1): K[i, i] = d*d; K[0, i] = K[i, 0] = math.sqrt(gam*2*d*s)
    return {"root": z, "slow": Z/tot, "pairs": [v/tot for v in wp], "rest": wr/tot, "parity": abs(math.sqrt(np.linalg.eigvalsh(K/np.sqrt(np.outer(zd, zd)))[0]) - z)}


def main(fgauss, fpole, out):
    t0 = time.time(); reg = json.load(open(fgauss)); pj = json.load(open(fpole)); res = {"inputs": {f.replace("\\", "/").split("/")[-1]: hashlib.sha256(open(f, "rb").read()).hexdigest() for f in (fgauss, fpole)}}
    for k, v in res["inputs"].items(): print("input %s sha256 %s" % (k, v))
    R = pgc.rule(); A, B, C, Wt = R; Phi = {j: pgc.basis(j, A, B, C) for j in (0, 2, 4, 6)}; Rf = pgc.rule(24, 14); Pf = {j: pgc.basis(j, *Rf[:3]) for j in (2, 4, 6)}; orth = 0.0
    for j1 in (0, 2, 4, 6):
        for j2 in (0, 2, 4, 6):
            G = np.einsum("npq,n,nrs->pqrs", Phi[j1].conj(), Wt, Phi[j2]).reshape((j1 + 1)**2, (j2 + 1)**2); orth = max(orth, float(np.abs(G - (np.eye((j1 + 1)**2) if j1 == j2 else 0)).max()))
    tri = lambda P, Wq: np.einsum("n,nab,ncd,nef->abcdef", Wq, P[6].conj(), P[2], P[4]); ta = tri(Phi, Wt); trid = float(np.abs(ta - tri(Pf, Rf[3])).max()); ok = max(orth, trid) < 1e-12; res["gate1"] = [orth, trid]; del Pf
    print("gate 1: orthonormality under the rule (sectors 0 to 6) %.1e; all (6, 2, 4) triple products against a finer rule %.1e (largest product %.3f)  (%s, bound 1e-12)" % (orth, trid, float(np.abs(ta).max()), "PASS" if ok else "FAIL"))
    lb = leibniz24(R, Phi, S0*MC); print("gate 2: Leibniz rule across sectors 2 x 4 -> 2, 4, 6, relative residual %.1e  (%s, bound 1e-12)" % (lb, "PASS" if lb < 1e-12 else "FAIL"), flush=True); res["gate2"] = lb

    def one(M, src, tag):
        S = build(M, src, R, Phi); D = charges(S); i = S["info"]; Kp = S["Kp"]; st = {"H2": 3/(8*i["mu2"][0])*float(np.sum(np.abs(Kp["H2"])**2)), "C2": 3/(8*i["mu2"][0])*float(np.sum(np.abs(Kp["C2"])**2)), "C4": 5/(8*i["mu4"][0])*float(np.sum(np.abs(Kp["C4"])**2))}
        r = {"field": tag, "nu": i["nu"], **D, "Omega_H": float(S["w"][i["iH"]]), "Omega_C": float(S["w"][i["iC"]]), "Delta_2": 2*math.sqrt(i["mu2"][0]), "Delta_4": 2*math.sqrt(i["mu4"][0]), "next_4": 2*math.sqrt(i["mu4"][1]), "image_2": S["image"][2], "image_4": S["image"][4], "gauge_2": 1 - sum(S["image"][2][2:])/S["image"][2][0], "gauge_4": 1 - sum(S["image"][4][2:])/S["image"][4][0],
             "parseval": S["parseval"], "structure": max(i["slow_defect"], i["conj_closure"], i["cluster_split"], D["defect"]), "KH4": i["KH4"], "strength": st}
        print("    field %-7s done (%.0f s)" % (tag, time.time() - t0), flush=True); return r

    rows = [one(s*MC, s, "%.4f" % s) for s in SCAN]; star = {"%g" % g2: one(np.diag([v["M"][0], v["M"][1], v["M"][1]]), S0, "%g" % g2) for g2, v in pev.REBUILT.items()}; allr = rows + list(star.values())
    g3 = max(r["structure"] for r in allr); print("gate 3: closure, slow modes, pair symmetry and support, cluster degeneracy: largest defect %.1e  (%s, bound 1e-10)" % (g3, "PASS" if g3 < 1e-10 else "FAIL")); res["gate3"] = g3
    names = {"nu": "nu", "helike": "helike", "breathing": "breathing", "cluster quantum": "quantum j=2", "pair": "H2", "pair one-body": "H2 one-body", "pair two-body": "H2 two-body"}; g4 = max(abs(a[k] - b[n]) for a, b in zip(reg["rows"], rows) for k, n in names.items()); assert all(abs(a["s"] - s) < 1e-12 for a, s in zip(reg["rows"], SCAN))
    print("gate 4: regression against pair_gauss_check.json, 8 rows x 7 numbers: largest difference %.1e  (%s, bound 1e-9)" % (g4, "PASS" if g4 < 1e-9 else "FAIL")); res["gate4"] = g4
    g5 = [max(r["parseval"][k] for r in allr) for k in (0, 1)]; print("gate 5: Parseval on the cluster columns: sectors 0 to 6 against the pointwise norm %.1e; slice part against sum |t|^2 %.1e  (%s, bound 1e-10)" % (g5[0], g5[1], "PASS" if max(g5) < 1e-10 else "FAIL")); res["gate5"] = g5
    g6 = max(abs(r["C4 one-body"] - 2*r["quantum j=4"]) for r in allr); print("gate 6: C4 one-body part against 2 D(lone j = 4 quantum): %.1e  (%s, bound 1e-10)" % (g6, "PASS" if g6 < 1e-10 else "FAIL")); res["gate6"] = g6
    lim = {k: rows[-1][k] + (rows[-1][k] - rows[-2][k])*(SCAN[-1] - 1)/(SCAN[-2] - SCAN[-1]) for k in ("helike", "breathing", "quantum j=2", "quantum j=4", "H2", "C2", "C4", "C4 one-body", "C4 two-body", "gauge_2", "gauge_4")}; tgt = {"quantum j=4": 2.0, "C2": 0.0, "C4": 1.0}; g7 = {k: lim[k] - v for k, v in tgt.items()}
    print("gate 7: limit s -> 1 from above (linear extrapolation from s = %.4f, %.4f): D(lone j = 4 quantum) = %.6f (target 2), D(C2) = %.2e (target 0), D(C4) = %.6f (target 1)  (%s, tolerance 1e-4)" % (SCAN[-2], SCAN[-1], lim["quantum j=4"], lim["C2"], lim["C4"], "PASS" if max(abs(v) for v in g7.values()) < 1e-4 else "FAIL")); res["gate7"] = g7; res["limit"] = lim
    print("        reported with it: C4 one-body %.6f, two-body %+.6f" % (lim["C4 one-body"], lim["C4 two-body"])); ex = lambda a, b: [y + (y - x)*(SCAN[-1] - 1)/(SCAN[-2] - SCAN[-1]) for x, y in zip(a, b)]
    for j in (2, 4):
        v = ex(rows[-2]["image_%d" % j], rows[-1]["image_%d" % j]); res["limit"]["image_%d" % j] = v
        print("        image of a j = %d cluster quantum under the three generators, same limit: norm %.6f = inside the cluster %.6f + rest of the slice %.6f (sectors 0, 2, 4, 6: %.6f, %.6f, %.6f, %.6f, cluster included) + gauge directions %.6f" % (j, v[0], v[1], sum(v[2:]) - v[1], v[2], v[3], v[4], v[5], v[0] - sum(v[2:])))
    g8 = 0.0
    for g2, v in pev.REBUILT.items():
        r = star["%g" % g2]; g8 = max(g8, abs(r["Omega_H"] - v["H"][0]), abs(r["Omega_C"] - v["C"][0]), abs(r["Delta_2"] - v["H"][2][0][0]), abs(r["Delta_4"] - v["C"][2][1][0]), abs(r["strength"]["H2"] - v["H"][2][0][1]), abs(r["strength"]["C2"] - v["C"][2][0][1]), abs(r["strength"]["C4"] - v["C"][2][1][1]))
    print("gate 8: at the two M*, slow frequencies, pair levels and strengths against the rebuilt receipt: largest difference %.1e  (%s, bound 1e-8)" % (g8, "PASS" if g8 < 1e-8 else "FAIL")); res["gate8"] = g8

    print("\n   field      nu       | D quantum j=4 |  D C4     (one-body,  two-body) | D C4 / nu |  D C2      |  D H2      | gauge share of the image, j=4")
    for r in allr: print("  %-8s %.3e | %.6f      | %.6f  (%.6f, %+.6f) | %9.3f | %.3e  | %.3e  | %.2e" % (r["field"], r["nu"], r["quantum j=4"], r["C4"], r["C4 one-body"], r["C4 two-body"], r["C4"]/r["nu"], r["C2"], r["H2"], r["gauge_4"]))
    print("\npair terms at the two M*: shift of the pair level, gamma D / (2 nu)")
    for g2, v in pev.REBUILT.items():
        r = star["%g" % g2]; gam = 8*g2; print("  g^2 = %g: nu %.6f; D H2 %.6f, C2 %.6f, C4 %.6f; shifts H2 %+.6f, C2 %+.6f, C4 %+.6f; levels Delta_2 %.6f, Delta_4 %.6f (next j = 4 pair level %.4f); |K'_H| on the j = 4 mode %.1e" % (g2, r["nu"], r["H2"], r["C2"], r["C4"], gam*r["H2"]/(2*r["nu"]), gam*r["C2"]/(2*r["nu"]), gam*r["C4"]/(2*r["nu"]), r["Delta_2"], r["Delta_4"], r["next_4"], r["KH4"]))

    zero = lambda x, nu=0: 0.0; Z2 = np.array(pj["z2"]); assert np.abs(Z2 - pev.Z2).max() < 1e-14; dk = pev.DK_REG; DH = pev.DH; res["cases"] = {}; g9 = [0.0, 0.0]
    for g2, v in pev.REBUILT.items():
        gam = 8*g2; r = star["%g" % g2]; TH = CubicSpline(Z2, np.array(pj["T"]["%g" % g2][0])); TC = CubicSpline(Z2, np.array(pj["T"]["%g" % g2][1])); oldH = list(v["H"][2]); oldC = list(v["C"][2]); sh = {k: gam*r[k]/(2*r["nu"]) for k in PAIRS}
        newH = [(oldH[0][0] + sh["H2"], oldH[0][1])]; newC = [(oldC[0][0] + sh["C2"], oldC[0][1]), (oldC[1][0] + sh["C4"], oldC[1][1])]; cases = [("rebuilt block", 0, 0, 0, 0, zero, zero, False), ("+ remaining pair response", 0, 0, 0, 0, TH, TC, False), ("+ Delta H", 0, 0, -DH/2, DH/2, TH, TC, False)]
        for kb, nm in ((0.0, "kbar = 0"), (-dk/2, "all on Helike"), (dk/2, "all on breathing")):
            cases += [("+ Delta k, %s" % nm, kb - dk/2, kb + dk/2, -DH/2, DH/2, TH, TC, False), ("+ Delta k, %s, linearized" % nm, kb - dk/2, kb + dk/2, -DH/2, DH/2, TH, TC, True)]
        print("\ng^2 = %g:  gap with pair terms off -> on (control: static curvature held) | lowest Helike root, slow share | lowest neutral root, shares: slow, j = 2 pair, j = 4 pair, rest" % g2); out_rows = {}
        for label, kH, kC, hH, hC, tH, tC, lin in cases:
            a0 = solve(v["H"][0], v["H"][1], oldH, oldH, kH, hH, tH, gam, False, lin); c0 = solve(v["C"][0], v["C"][1], oldC, oldC, kC, hC, tC, gam, False, lin); a1 = solve(v["H"][0], v["H"][1], oldH, newH, kH, hH, tH, gam, False, lin); c1 = solve(v["C"][0], v["C"][1], oldC, newC, kC, hC, tC, gam, False, lin)
            a2 = solve(v["H"][0], v["H"][1], oldH, newH, kH, hH, tH, gam, True, lin); c2 = solve(v["C"][0], v["C"][1], oldC, newC, kC, hC, tC, gam, True, lin); gp = [0.5*(c["root"] - a["root"]) for a, c in ((a0, c0), (a1, c1), (a2, c2))]
            g9[0] = max(g9[0], abs(gp[0] - pj["cases"]["%g" % g2][label]["gap"])); g9[1] = max(g9[1], *(x["parity"] for x in (a0, c0, a1, c1, a2, c2))); out_rows[label] = {"gap_off": gp[0], "gap_on": gp[1], "gap_on_static_held": gp[2], "helike_off": a0, "neutral_off": c0, "helike_on": a1, "neutral_on": c1}
            print("  %-42s %+.6f -> %+.6f (%+.6f) | %.6f, %.3f | %.6f: %.3f, %.3f, %.3f, %.3f" % (label, gp[0], gp[1], gp[2], a1["root"], a1["slow"], c1["root"], c1["slow"], c1["pairs"][0], c1["pairs"][1], c1["rest"]))
        res["cases"]["%g" % g2] = out_rows; res.setdefault("shifts", {})["%g" % g2] = sh
    print("\ngate 9: pair terms off against the registered gaps of pole_evaluation.json: largest difference %.1e (%s, bound 1e-9); Schur root against the direct pencil, all solves: %.1e (%s, bound 1e-10)" % (g9[0], "PASS" if g9[0] < 1e-9 else "FAIL", g9[1], "PASS" if g9[1] < 1e-10 else "FAIL")); res["gate9"] = g9
    res["rows"] = rows; res["mstar"] = star
    with open(out, "w") as f: json.dump(res, f, indent=1)
    print("written to %s  (%.0f s)" % (out, time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
