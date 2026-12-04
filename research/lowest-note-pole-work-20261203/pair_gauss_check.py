#!/usr/bin/env python3
"""pair_gauss_check.py

Does the retained charge-two pair of the j = 2 cluster carry a 1/nu Coulomb term?  (t = 3, along M = s M_MC; the centre is s = 1.15.)
Fixed field, all slice modes as oscillators (slow sector included).  With g the three near-null modes of Gamma^T Gamma (sector j = 2):
  H_C(nu) = (gamma / 2 nu) sum_g rho_g^+ rho_g,     rho_g = <lambda_g, rho[a, pi]>,   (t_g)_MN = <v_M | [lambda_g, . ] | v_N>
  rho_g = sum a+_M tau_MN a_N + pair creation + pair annihilation
  tau_MN = -(i/2) (w_M + w_N)/sqrt(w_M w_N) t_MN,     (kappa kappa^+)_AB = (1/4) sum_M (w_M - w_A)(w_M - w_B)/(sqrt(w_A w_B) w_M) t_AM conj(t_BM)
Vacuum-subtracted squared charge, summed over g:
  one quantum N:   D_N = sum_g [ (tau^+ tau)_NN + (kappa kappa^+)_NN ]
  pair Psi:        D_P = sum_g [ || tau Psi + Psi tau^T ||^2 + 2 tr(Psi^+ kappa kappa^+ Psi) ]      (the pair-annihilation term vanishes: the cluster is degenerate)
The charge is applied in the whole space (sectors 0, 2, 4) and squared; nothing is projected first.  The energy shift is (gamma / 2 nu) D.
The pair is the state the Helike direction couples to: Psi_MN ~ <v_M| K'_H |conj v_N> on the cluster, all multiplicity labels.

Functions: a sector-j field with multiplicity label p and coefficient vector F is f(g) = sum_q F_q sqrt(j+1) D_pq(g), D = exp(-2i a J3) exp(-2i b J2) exp(-2i c J3),
so the frame fields act on F as -2i J_k, as in fast_blocks.py.  Pointwise products are integrated with an exact rule on the group.

Gates
  1. spin matrices obey [J_a, J_b] = i eps J_c; the rule integrates products of basis functions exactly;
  2. Leibniz rule D_A[lam, mu] = [D_A lam, mu] + [lam, D_A mu] across sectors 2 x 2 -> 0, 2, 4, with fast_blocks' own operators;
  3. the mode set is closed under complex conjugation; slow modes are orthonormal, orthogonal to the gauge directions, with the Helike doublet
     identified by its eigenvalue; the pair is symmetric and supported on the cluster;
  4. for the Helike quantum, Omega_H D_H equals the value obtained from fast_blocks' homogeneous operators alone;
  5. in the limit s -> 1 from above: D -> 2 for the Helike quantum and for a lone cluster quantum, D -> 0 for the pair.
     (At s = 1 itself the rank of Gamma drops in the sector j = 2, the slice gains a direction, and the routine is not run there.)
usage: python pair_gauss_check.py OUT.json
"""
import json, math, sys
import numpy as np
import fast_blocks as fb, six_shapes_check as ssc

T = 3.0; E3 = fb.EPS; MC = 2*np.diag([1/math.sqrt(T), 1.0, 1.0]); UH = np.diag([0.0, -1.0, 1.0])/math.sqrt(2); SECT = (0, 2, 4)


def rule(na=16, nb=10):
    al = math.pi*np.arange(na)/na; x, wx = np.polynomial.legendre.leggauss(nb); be = 0.5*np.arccos(x); A, B, C = np.meshgrid(al, be, al, indexing="ij"); Wt = np.broadcast_to((wx/2)[None, :, None]/na**2, A.shape)
    return A.ravel(), B.ravel(), C.ravel(), Wt.ravel().copy()


def basis(j, A, B, C):
    J = fb.spin(j); d = j + 1
    def ex(Jk, th):
        ev, U = np.linalg.eigh(Jk); return np.einsum("pm,nm,qm->npq", U, np.exp(-2j*np.outer(th, ev)), U.conj())
    return math.sqrt(d)*np.einsum("npr,nrs,nsq->npq", ex(J[2], A), ex(J[1], B), ex(J[2], C))


def values(Wc, Phi):
    """Wc: (modes, 9 or 3, d) coefficients with rows (k a) or (c); returns values [mode, p, node, row]"""
    return np.einsum("mrq,npq->mpnr", Wc, Phi)


def sector_modes(M, j):
    d = j + 1; Gam = fb.gauge(M, T, j); r = Gam.shape[1]; Q, _ = np.linalg.qr(Gam, mode="complete"); N = Q[:, r:]; L = fb.curl(M, T, j); Bf, _ = fb.magnetic(M, T); G9 = np.einsum("ic,ijk,abc->jakb", Bf, E3, E3).reshape(9, 9)
    H = L.conj().T @ L + np.kron(G9, np.eye(d)); K = N.conj().T @ H @ N; mu, V = np.linalg.eigh(0.5*(K + K.conj().T)); return mu, N @ V, Gam, H, L, N, V


def kprime(M, j, u, Gam, H, L, N, V):
    d = j + 1; c = np.array([2*math.sqrt(T), 2/math.sqrt(T), 2/math.sqrt(T)]); D9 = np.einsum("kb,ikl,abc->ialc", u, E3, E3).reshape(9, 9); g9 = np.einsum("kb,abc->kac", u, E3).reshape(9, 3)
    dB = -c[:, None]*u + np.einsum("ijk,abc,ja,kb->ic", E3, E3, M, u); dG9 = np.einsum("ic,ijk,abc->jakb", dB, E3, E3).reshape(9, 9); dL = np.kron(D9, np.eye(d)); dH = dL.conj().T @ L + L.conj().T @ dL + np.kron(dG9, np.eye(d))
    Bm = N.conj().T @ np.kron(g9, np.eye(d)) @ np.linalg.inv(Gam.conj().T @ Gam) @ Gam.conj().T @ H @ N; return V.conj().T @ (N.conj().T @ dH @ N - Bm - Bm.conj().T) @ V


def build(s, R, Phi, exact_null=False):
    A, B, C, Wt = R; M = s*MC; mod = ssc.Model(ssc.lie_su2(), T, 1.0, s); ew, Uw = np.linalg.eigh(4*np.asarray(mod.hessV(M/2)).reshape(9, 9)); keep = ew > 1e-6
    states = {"sector": [], "mode": [], "p": [], "w": []}; vals = []; info = {}
    Us = Uw[:, keep].copy(); es = ew[keep]; Hsl = 4*np.asarray(mod.hessV(M/2)).reshape(9, 9); lamH = float(UH.reshape(9) @ Hsl @ UH.reshape(9)); dbl = np.nonzero(np.abs(es - lamH) < 1e-7)[0]; assert len(dbl) == 2, (s, es, lamH)
    Pd = Us[:, dbl]; h = Pd @ (Pd.T @ UH.reshape(9)); h /= np.linalg.norm(h); o = Pd[:, 0] - h*(h @ Pd[:, 0])
    if np.linalg.norm(o) < 1e-6: o = Pd[:, 1] - h*(h @ Pd[:, 1])
    Us[:, dbl[0]] = h; Us[:, dbl[1]] = o/np.linalg.norm(o); iH = int(dbl[0]); slow = Us.T.reshape(-1, 9, 1); info["doublet_split"] = float(abs(es[dbl[0]] - es[dbl[1]])); info["helike_defect"] = float(np.linalg.norm(h - UH.reshape(9)))
    v0 = values(slow.astype(complex), Phi[0]); vals.append(v0.reshape(-1, len(Wt), 9)); nslow = slow.shape[0]; wslow = np.sqrt(es); single = [i for i in range(nslow) if np.sum(np.abs(es - es[i]) < 1e-8) == 1]; info["iC"] = int(single[0])
    states["sector"] += [0]*nslow; states["mode"] += list(range(nslow)); states["p"] += [0]*nslow; states["w"] += wslow.tolist(); info["iH"] = iH; info["gauge_overlap"] = float(np.abs(fb.gauge(M, T, 0).conj().T @ slow.reshape(-1, 9).T).max())
    for j in (2, 4):
        mu, Wf, Gam, H, L, N, V = sector_modes(M, j); d = j + 1; v = values(Wf.T.reshape(-1, 9, d), Phi[j]); vals.append(v.reshape(-1, len(Wt), 9))
        for m in range(len(mu)):
            for p in range(d): states["sector"].append(j); states["mode"].append(m); states["p"].append(p); states["w"].append(math.sqrt(mu[m]))
        if j == 2:
            nu, Gv = np.linalg.eigh(Gam.conj().T @ Gam); info["nu"] = float(nu[0]); info["mu2"] = mu.copy(); lam = values(Gv[:, :1].T.reshape(1, 3, d), Phi[2])[0]                 # [p_g, node, c]
            info["Kp"] = kprime(M, 2, UH, Gam, H, L, N, V)[:2, :2]; info["sec2"] = (Gam, N @ V, mu, Gv[:, 0])
    vals = np.concatenate(vals, 0); w = np.array(states["w"]); sec = np.array(states["sector"]); mode = np.array(states["mode"]); pl = np.array(states["p"]); ns = len(w); vw = vals.conj()*Wt[None, :, None]
    Cbar = vw.reshape(ns, -1) @ vals.conj().reshape(ns, -1).T; info["conj_closure"] = float(np.abs(Cbar.conj().T @ Cbar - np.eye(ns)).max())
    tg = []
    for pg in range(3):
        tv = np.einsum("abc,nc,Nnra->Nnrb", E3, lam[pg], vals.reshape(ns, len(Wt), 3, 3)); tg.append(vw.reshape(ns, -1) @ tv.reshape(ns, -1).T)
    return {"w": w, "sector": sec, "mode": mode, "p": pl, "t": tg, "Cbar": Cbar, "info": info, "M": M}


def squared_charges(S):
    w, tg, sec, mode, pl, info = S["w"], S["t"], S["sector"], S["mode"], S["p"], S["info"]; ns = len(w); cl = np.nonzero((sec == 2) & (mode < 2))[0]; iH = info["iH"]
    Kp = np.zeros((ns, ns), complex)
    for a in cl:
        for b in cl:
            if pl[a] == pl[b]: Kp[a, b] = info["Kp"][mode[a], mode[b]]
    Psi = Kp @ S["Cbar"]; out_of_cluster = float(np.linalg.norm(Psi) ** 2 - np.linalg.norm(Psi[np.ix_(cl, cl)]) ** 2); asym = float(np.linalg.norm(Psi - Psi.T)/np.linalg.norm(Psi)); Psi = 0.5*(Psi + Psi.T); Psi /= np.linalg.norm(Psi)
    D = {"helike": 0.0, "breathing": 0.0, "cluster quantum": 0.0, "pair": 0.0, "pair one-body": 0.0, "pair two-body": 0.0}; lev = 0.0; sw = np.sqrt(w); iC = info["iC"]
    for t in tg:
        tau = -0.5j*np.add.outer(w, w)/np.outer(sw, sw)*t; kk = 0.25*np.einsum("am,bm->ab", t*(w[None, :] - w[:, None])/sw[:, None]/sw[None, :], (t*(w[None, :] - w[:, None])/sw[:, None]/sw[None, :]).conj()); tt = tau.conj().T @ tau
        D["helike"] += float(np.real(tt[iH, iH] + kk[iH, iH])); D["breathing"] += float(np.real(tt[iC, iC] + kk[iC, iC])); D["cluster quantum"] += float(np.real(tt[cl[0], cl[0]] + kk[cl[0], cl[0]]))
        ob = float(np.real(2*np.trace(Psi.conj().T @ (tt + kk) @ Psi))); tb = float(np.real(2*np.sum((tau @ Psi).conj()*(Psi @ tau.T)))); full = float(np.linalg.norm(tau @ Psi + Psi @ tau.T)**2 + np.real(2*np.trace(Psi.conj().T @ kk @ Psi)))
        D["pair"] += full; D["pair one-body"] += ob; D["pair two-body"] += tb; lev = max(lev, float(np.abs(t*np.subtract.outer(w, w)).max()))
    D["sum_t2_helike"] = float(sum(np.sum(np.abs(t[:, iH])**2) for t in tg)); D["commutator"] = lev; D["psi_asymmetry"] = asym; D["psi_outside_cluster"] = out_of_cluster; return D


def helike_from_fast_blocks(S):
    Gam, Wf, mu, g0 = S["info"]["sec2"]; om = np.sqrt(mu); g9 = np.einsum("kb,abc->kac", UH, E3).reshape(9, 3); amp = np.abs(g0.conj() @ (np.kron(g9, np.eye(3)).conj().T @ Wf))**2; Om = S["w"][S["info"]["iH"]]
    return 3*float(np.sum(amp*0.5*(om/Om + Om/om)))


def leibniz(R, Phi, s=1.15, seed=5):
    A, B, C, Wt = R; M = s*MC; rng = np.random.default_rng(seed); worst = 0.0
    for p1, p2 in ((0, 2), (1, 1), (2, 0)):
        l1 = rng.normal(size=(3, 3)) + 1j*rng.normal(size=(3, 3)); l2 = rng.normal(size=(3, 3)) + 1j*rng.normal(size=(3, 3)); G2 = fb.gauge(M, T, 2)
        f1 = np.einsum("cq,nq->nc", l1, Phi[2][:, p1, :]); f2 = np.einsum("cq,nq->nc", l2, Phi[2][:, p2, :]); d1 = np.einsum("rq,nq->nr", (G2 @ l1.reshape(9)).reshape(9, 3), Phi[2][:, p1, :]).reshape(-1, 3, 3); d2 = np.einsum("rq,nq->nr", (G2 @ l2.reshape(9)).reshape(9, 3), Phi[2][:, p2, :]).reshape(-1, 3, 3)
        rhs = np.einsum("abc,nkb,nc->nka", E3, d1, f2) + np.einsum("abc,nb,nkc->nka", E3, f1, d2); br = np.einsum("abc,nb,nc->na", E3, f1, f2); lhs = np.zeros_like(rhs)
        for L in SECT:
            cf = np.einsum("npq,n,na->paq", Phi[L].conj(), Wt, br); GL = fb.gauge(M, T, L)
            for P in range(L + 1): lhs += np.einsum("rq,nq->nr", (GL @ cf[P].reshape(-1)).reshape(9, L + 1), Phi[L][:, P, :]).reshape(-1, 3, 3)
        worst = max(worst, float(np.abs(lhs - rhs).max()/np.abs(rhs).max()))
    return worst


def main(out):
    R = rule(); A, B, C, Wt = R; Phi = {j: basis(j, A, B, C) for j in (0, 1, 2, 3, 4, 5, 6)}; res = {}
    cr = 0.0
    for j in (2, 4, 6):
        J = fb.spin(j); cr = max(cr, np.abs(J[0] @ J[1] - J[1] @ J[0] - 1j*J[2]).max(), np.abs(J[1] @ J[2] - J[2] @ J[1] - 1j*J[0]).max(), np.abs(J[2] @ J[0] - J[0] @ J[2] - 1j*J[1]).max())
    orth = 0.0
    for j1 in (0, 2, 4, 6):
        for j2 in (0, 2, 4, 6):
            G = np.einsum("npq,n,nrs->pqrs", Phi[j1].conj(), Wt, Phi[j2]).reshape((j1 + 1)**2, (j2 + 1)**2); orth = max(orth, float(np.abs(G - (np.eye((j1 + 1)**2) if j1 == j2 else 0)).max()))
    tri = float(np.abs(np.einsum("n,n,n,n->", Wt, Phi[4][:, 1, 2].conj(), Phi[2][:, 0, 1], Phi[2][:, 1, 1]) - np.einsum("n,n,n,n->", rule(24, 14)[3], basis(4, *rule(24, 14)[:3])[:, 1, 2].conj(), basis(2, *rule(24, 14)[:3])[:, 0, 1], basis(2, *rule(24, 14)[:3])[:, 1, 1])))
    print("gate 1: commutation relations %.1e; orthonormality of basis functions under the rule (sectors 0 to 6) %.1e; a triple product against a finer rule %.1e  (%s, bound 1e-12)" % (cr, orth, tri, "PASS" if max(cr, orth, tri) < 1e-12 else "FAIL")); res["gate1"] = [float(cr), orth, tri]
    lb = leibniz(R, Phi); print("gate 2: Leibniz rule across sectors, relative residual %.1e  (%s, bound 1e-12)" % (lb, "PASS" if lb < 1e-12 else "FAIL")); res["gate2"] = lb
    rows = []; g3 = 0.0; g4 = 0.0
    for s in (1.15, 1.08, 1.04, 1.02, 1.01, 1.005, 1.001, 1.0002):
        S = build(s, R, Phi); D = squared_charges(S); nu = S["info"]["nu"]; g3 = max(g3, S["info"]["conj_closure"], S["info"]["gauge_overlap"], S["info"]["helike_defect"], S["info"]["doublet_split"], D["psi_asymmetry"], D["psi_outside_cluster"]); ref = helike_from_fast_blocks(S); g4 = max(g4, abs(D["helike"] - ref)/ref)
        rows.append({"s": s, "nu": nu, **D, "helike_reference": ref, "Omega_H": float(S["w"][S["info"]["iH"]]), "Omega_C": float(S["w"][S["info"]["iC"]]), "Delta_2": float(2*math.sqrt(S["info"]["mu2"][0]))})
    print("gate 3: conjugation closure, slow-gauge overlap, pair symmetry and support: largest defect %.1e  (%s, bound 1e-10)" % (g3, "PASS" if g3 < 1e-10 else "FAIL")); res["gate3"] = g3
    print("gate 4: Helike squared charge against fast_blocks' homogeneous operators, largest relative difference over the scan %.1e  (%s, bound 1e-10)" % (g4, "PASS" if g4 < 1e-10 else "FAIL")); res["gate4"] = g4
    z = rows[-1]; rk = [int(np.linalg.matrix_rank(fb.gauge(x*MC, T, 2), tol=1e-9)) for x in (1.0002, 1.0)]; ok5 = abs(z["helike"] - 2) < 1e-6 and abs(z["cluster quantum"] - 2) < 1e-6 and abs(z["pair"]) < 1e-6
    print("gate 5: limit s -> 1 from above, at s = %.4f: D Helike %.8f, D cluster quantum %.8f, D pair %.1e  (%s, bound 1e-6 on each).  Rank of Gamma in j = 2: %d at s = 1.0002, %d at s = 1, so the slice gains a direction at s = 1 and this routine is not run there." % (z["s"], z["helike"], z["cluster quantum"], z["pair"], "PASS" if ok5 else "FAIL", rk[0], rk[1])); res["gate5"] = bool(ok5); res["rank"] = rk
    print("        reported, not gated: largest |t (w_M - w_N)| on the slice is %.2f at s = %.4f, so t_g does not commute with the frequencies there" % (z["commutator"], z["s"]))
    print("\n   s        nu        | D Helike   D breathing  D cluster quantum   D pair    (one-body,  two-body) | D pair / nu | |t (w_M - w_N)|")
    for r in rows:
        print("  %.4f  %.3e | %.6f   %.6f     %.6f       %.3e  (%.6f, %+.6f) | %9.5f | %.2e" % (r["s"], r["nu"], r["helike"], r["breathing"], r["cluster quantum"], r["pair"], r["pair one-body"], r["pair two-body"], r["pair"]/r["nu"], r["commutator"]))
    c = rows[0]; print("\nat the centre s = 1.15, shift of the squared frequency in units of gamma, (D/nu) x frequency: Helike quantum %.4f; breathing quantum %.4f; lone cluster quantum (2 w_2 scale) %.4f; charge-two pair threshold %.4f; ratio pair/Helike %.4f" % (c["Omega_H"]*c["helike"]/c["nu"], c["Omega_C"]*c["breathing"]/c["nu"], c["Delta_2"]*c["cluster quantum"]/c["nu"], c["Delta_2"]*c["pair"]/c["nu"], c["Delta_2"]*c["pair"]/(c["Omega_H"]*c["helike"])))
    res["rows"] = rows
    with open(out, "w") as f: json.dump(res, f, indent=1)
    print("written to %s" % out)


if __name__ == "__main__":
    main(sys.argv[1])
