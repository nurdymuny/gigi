#!/usr/bin/env python3
"""centre_shift.py

Leading displacement of the equilibrium at the sourced centre (t = 3, s = 1.15) under the finite fast force,
and the linear values of the slow and pair frequencies at the displaced point M*.
  delta_u = -gamma F_u / K_u,   gamma = 8 g^2,   K_u = eigenvalue of the slow sourced Hessian along the neutral direction u
  X(M*) = X(M0) + (dX/du_C) delta_C + (dX/du_P) delta_P     for X = Omega_H^2, Omega_C^2, 4 mu_4, 4 mu_2
F_u is the zeta value (mu R = 1) from centre_force.py.  Twelve fits are carried through as a range: three windows, orders 3 and 4,
log coefficient free and log coefficient fixed at (22/3)/(16 pi^2) Vol d_u(energy density).
At another normalization scale the force is F_u - B_u log(mu_R^2), with B_u that log coefficient.
The last section is a preview only: the registered low block with its couplings S and C frozen at their centre values
(numbers copied from the paper-coupling receipt) and the four squared frequencies moved to M*.
The slow model comes from six_shapes_check.py.  Frequencies are in Yang-Mills units unless marked reduced (half).
With ARCHIVE_DIR two checks of the force are run first:
  1. centred differences of the saved spectra along breathing at steps 0.05 and 0.1, same fits, extrapolated to zero step, against the centre derivative;
  2. the summed derivative against centred differences of the heat-regulated sum, sectors j <= 30, both directions.
usage: python centre_shift.py centre_force.json OUT.json [ARCHIVE_DIR]
"""
import glob, gzip, hashlib, json, os, sys
import numpy as np
import six_shapes_check as ssc

T, S, GE = 3.0, 1.15, 0.5772156649015329
WINS = ((0.003, 0.02), (0.004, 0.03), (0.003, 0.03))
REC = {"S_H2": 0.10029090043192905, "S_C2": 0.0011911438195264946, "S_C4": 3.475824480505004,          # pair couplings S_{u,j}
       "C_H": 0.4692284913423634 + 0.16362635979510315, "C_C": 0.27355766326537284 + 0.003228932266853601}  # kinetic coefficients C_u


def fixed_fit(F, eps, order, B):
    x = eps/eps.max(); Lg = np.log(eps); cols = [np.ones_like(x)]
    for n in range(1, order + 1): cols += [x**n, x**n*Lg]
    return float(np.linalg.lstsq(np.stack(cols, 1), F - B*Lg, rcond=None)[0][0]) - GE*B


def low_block(v, gam):
    """v: Omega_H^2, Omega_C^2, 4 mu_4, 4 mu_2.  Returns the Helike pole, the lower neutral pole and its j = 4 pair weight."""
    D2, D4 = np.sqrt(v["P2"]), np.sqrt(v["P4"])
    def poles(om2, C, pairs):
        n = len(pairs) + 1; K = np.zeros((n, n)); K[0, 0] = om2 + gam*sum(2*s/d for d, s in pairs)
        for i, (d, s) in enumerate(pairs, 1): K[i, i] = d*d; K[0, i] = K[i, 0] = np.sqrt(gam*2*d*s)
        z = np.ones(n); z[0] = 1 - gam*C; Kn = K/np.sqrt(np.outer(z, z)); w, U = np.linalg.eigh(Kn); return np.sqrt(w), U
    wH, _ = poles(v["H2"], REC["C_H"], [(D2, REC["S_H2"])]); wC, U = poles(v["C2"], REC["C_C"], [(D2, REC["S_C2"]), (D4, REC["S_C4"])])
    return float(wH[0]), float(wC[0]), float(U[2, 0]**2)


def checks(arch, R, M0, dirs):
    import fast_blocks as fb, centre_force as cf
    P = json.load(gzip.open(glob.glob(os.path.join(arch, "zp_t3.0_j200_*.json.gz"))[0]))["results"]["points"]; meta = json.load(open(os.path.join(arch, "deep_meta.json")))["meta"]
    idx = {(m[0], m[2]): i for i, m in enumerate(meta)}; eps = np.array(R["eps"]); out = {"stencil_rows": {}}
    def heat(pt):
        E = np.zeros(len(eps))
        for sec in pt["sectors"]:
            if sec["j"] >= 1: mu = np.array(sec["slice"]); E += 0.5*sec["mult"]*(np.exp(-np.outer(eps, mu)) @ np.sqrt(mu))
        return E
    st = {h: (heat(P[idx[("competitor", h)]]) - heat(P[idx[("competitor", -h)]]))/(2*h) for h in (0.05, 0.1)}; worst = 0.0
    print("check 1, breathing: fit | saved spectra, step 0.05 | step 0.1 | zero step | centre derivative")
    for win in WINS:
        m = (eps >= win[0]*0.9999) & (eps <= win[1]*1.0001)
        for order in (3, 4):
            key = "%g-%g/order%d" % (win[0], win[1], order); z = []
            for h in (0.05, 0.1): A, B = cf.fit(st[h][m], eps[m], order); z.append(A - GE*B)
            x = (4*z[0] - z[1])/3; c = R["fits"]["breathing"]["rows"][key]["zeta"]; worst = max(worst, abs(x - c)); out["stencil_rows"][key] = [z[0], z[1], x, c]
            print("  %-20s %+.5f  %+.5f  %+.5f  %+.5f" % (key, z[0], z[1], x, c))
    out["stencil_worst"] = worst; out["stencil_pass"] = bool(worst < 3e-3); print("  largest |zero step - centre derivative| = %.1e  (%s, bound 3e-3)" % (worst, "PASS" if worst < 3e-3 else "FAIL"))
    J = 30; e2 = np.array([0.01, 0.03]); Fs = np.zeros((2, 2))
    def EJ(M):
        E = np.zeros(2)
        for j in range(1, J + 1): mu = fb.slice_modes(M, T, j)[0]; E += 0.5*(j + 1)*(np.exp(-np.outer(e2, mu)) @ np.sqrt(mu))
        return E
    for j in range(1, J + 1):
        mu, dd = cf.sector(M0, j, dirs); om = np.sqrt(mu); Wt = ((1/(2*om))[None, :] - np.outer(e2, om))*np.exp(-np.outer(e2, mu))
        for k in range(2): Fs[k] += 0.5*(j + 1)*(Wt @ dd[k])
    worst = 0.0
    for k, n in enumerate(("breathing", "orthogonal")):
        f1 = (EJ(M0 + 2e-3*dirs[k]) - EJ(M0 - 2e-3*dirs[k]))/4e-3; f2 = (EJ(M0 + 1e-3*dirs[k]) - EJ(M0 - 1e-3*dirs[k]))/2e-3; fr = (4*f2 - f1)/3; rel = float(np.max(np.abs(Fs[k] - fr)/np.abs(fr))); worst = max(worst, rel)
        out["direct_" + n] = {"derivative": Fs[k].tolist(), "differences": fr.tolist(), "relative": rel}; print("check 2, %-10s j <= %d, eps = 0.01, 0.03: derivative %s | centred differences %s | relative %.1e" % (n, J, np.round(Fs[k], 9).tolist(), np.round(fr, 9).tolist(), rel))
    out["direct_pass"] = bool(worst < 1e-7); print("  largest relative difference %.1e  (%s, bound 1e-7)" % (worst, "PASS" if worst < 1e-7 else "FAIL")); return out


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main(inp, out, arch=None):
    R = json.load(open(inp)); M0 = np.array(R["M0"]); dirs = [np.array(R["uC"]), np.array(R["uP"])]; mod = ssc.Model(ssc.lie_su2(), T, 1.0, S)
    hess = lambda M: 4*np.asarray(mod.hessV(M/2)).reshape(9, 9); slow = lambda M: np.linalg.eigvalsh(hess(M))
    chk = checks(arch, R, M0, dirs) if arch else None
    H0 = hess(M0); ev0 = slow(M0); K = [float(u.reshape(9) @ H0 @ u.reshape(9)) for u in dirs]; resid = [float(np.linalg.norm(H0 @ u.reshape(9) - k*u.reshape(9))) for u, k in zip(dirs, K)]
    print("slow sourced Hessian: gradient %.1e; eigenvalues %s" % (float(np.linalg.norm(np.asarray(mod.gradV(M0/2)))), np.round(ev0[3:], 6).tolist()))
    print("neutral eigenvalues: breathing %.6f, orthogonal %.6f (eigenvector residuals %.1e, %.1e)" % (K[0], K[1], resid[0], resid[1]))
    h = 1e-4; sl = [(slow(M0 + h*u) - slow(M0 - h*u))/(2*h) for u in dirs]
    mu4, s4C, s4P = R["checks"]["j4_lowest_mu_and_slopes"]; mu2, s2C, s2P = R["checks"]["j2_lowest_mu_and_mean_slopes"]
    base = {"H2": float(ev0[3:5].mean()), "C2": float(ev0[5]), "P4": 4*mu4, "P2": 4*mu2}
    slope = {"H2": [float(s[3:5].mean()) for s in sl], "C2": [float(s[5]) for s in sl], "P4": [4*s4C, 4*s4P], "P2": [4*s2C, 4*s2P]}
    for q, nm in (("H2", "Omega_H^2"), ("C2", "Omega_C^2"), ("P4", "4 mu_4"), ("P2", "4 mu_2")): print("  %-10s centre %.6f   slope along breathing %+.6f   along orthogonal %+.6f" % (nm, base[q], slope[q][0], slope[q][1]))
    eps = np.array(R["eps"]); F = np.array(R["F"]); force = {}
    for k, n in enumerate(("breathing", "orthogonal")):
        rows = {key + "/free": r["zeta"] for key, r in R["fits"][n]["rows"].items()}; B = R["fits"][n]["B_predicted"]
        for win in WINS:
            m = (eps >= win[0]*0.9999) & (eps <= win[1]*1.0001)
            for order in (3, 4): rows["%g-%g/order%d/fixed" % (win[0], win[1], order)] = fixed_fit(F[k][m], eps[m], order, B)
        force[n] = rows; fr = [x for key, x in rows.items() if key.endswith("free")]; fx = [x for key, x in rows.items() if key.endswith("fixed")]
        print("force along %-10s log coefficient free %.5f to %.5f | fixed %.5f to %.5f | log coefficient B = %.6f" % (n, min(fr), max(fr), min(fx), max(fx), B))
    def derived(v, gam):
        d = {"neutral_detuning": v["P4"] - v["C2"], "helike_detuning": v["P2"] - v["H2"], "bare_order_reduced": 0.5*(np.sqrt(v["C2"]) - np.sqrt(v["H2"]))}
        if gam is not None: wH, wC, p4 = low_block(v, gam); d.update({"preview_helike_pole": wH, "preview_neutral_pole": wC, "preview_order_reduced": 0.5*(wC - wH), "preview_j4_weight": p4})
        return {a: float(b) for a, b in d.items()}
    here = os.path.dirname(os.path.abspath(__file__)); files = {n: sha(os.path.join(here, n)) for n in ("centre_force.py", "centre_shift.py", "fast_blocks.py", "six_shapes_check.py") if os.path.exists(os.path.join(here, n))}; files["input"] = sha(inp)
    res = {"sha256": files, "checks": chk, "K": K, "base": base, "slope": slope, "force": force, "centre": derived(base, None), "couplings": {}}
    print("centre: neutral detuning 4 mu_4 - Omega_C^2 = %.6f; Helike detuning 4 mu_2 - Omega_H^2 = %.6f; bare order (reduced) %+.6f" % tuple(res["centre"].values()))
    names = ("delta_breathing", "delta_orthogonal", "neutral_detuning", "helike_detuning", "bare_order_reduced", "preview_helike_pole", "preview_neutral_pole", "preview_order_reduced", "preview_j4_weight")
    for g2 in (0.002, 0.004):
        gam = 8*g2; rows = {}; at0 = derived(base, gam)
        for key in sorted(force["breathing"]):
            d = [-gam*force[n][key]/K[i] for i, n in enumerate(("breathing", "orthogonal"))]; v = {q: base[q] + slope[q][0]*d[0] + slope[q][1]*d[1] for q in base}
            rows[key] = {"delta_breathing": d[0], "delta_orthogonal": d[1], **v, **derived(v, gam)}
        print("g^2 = %g  (gamma = %g)" % (g2, gam)); print("  low block at the centre: Helike pole %.6f, lower neutral pole %.6f, order (reduced) %+.6f, j = 4 weight %.3f" % (at0["preview_helike_pole"], at0["preview_neutral_pole"], at0["preview_order_reduced"], at0["preview_j4_weight"]))
        for q in names:
            x = np.array([r[q] for r in rows.values()]); print("  %-22s %+.6f to %+.6f  (median %+.6f)" % (q, x.min(), x.max(), float(np.median(x))))
        d = [float(np.median([r[q] for r in rows.values()])) for q in ("delta_breathing", "delta_orthogonal")]; Ms = M0 + d[0]*dirs[0] + d[1]*dirs[1]
        res["couplings"]["%g" % g2] = {"centre_block": at0, "rows": rows, "Mstar_median": np.diag(Ms).tolist()}; print("  M* (median) = diag(%.6f, %.6f, %.6f)" % tuple(np.diag(Ms)))
    with open(out, "w") as f: json.dump(res, f, indent=1)
    print("written to %s" % out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
