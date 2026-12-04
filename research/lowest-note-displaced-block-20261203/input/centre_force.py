#!/usr/bin/env python3
"""centre_force.py

Finite fast force at the sourced centre (t = 3, s = 1.15) in the two neutral directions, without stencils.
For a unit neutral direction u the heat-regulated force is
  F_u(eps) = (1/2) sum_j (j+1) sum_n (K'_u)_nn (1/(2 w_n) - eps w_n) exp(-eps mu_n),
with K'_u the derivative of the slice-compressed Hessian in a frame transported parallel at the centre:
  K'_u = N^T (d_u H) N - B - B^T,   B = N^T (d_u Gamma) (Gamma^T Gamma)^-1 Gamma^T H N   (^T = conjugate transpose).
The zeta value at mu R = 1 is A - gamma_E B from the fit F = A + B log(eps) + integer powers with logarithms.
usage: python centre_force.py ARCHIVE_DIR OUT.json [jmax]
"""
import glob, gzip, json, math, os, sys, time
import numpy as np
import fast_blocks as fb

GE = 0.5772156649015329; EPS3 = fb.EPS; T = 3.0; VOL = 2*math.pi**2*math.sqrt(T); B0 = 22/3


def sector(M0, j, dirs):
    d = j + 1; Gam = fb.gauge(M0, T, j); r = Gam.shape[1]; Q, _ = np.linalg.qr(Gam, mode="complete"); N = Q[:, r:]; del Q
    L = fb.curl(M0, T, j); Bf, _ = fb.magnetic(M0, T); G9 = np.einsum("ic,ijk,abc->jakb", Bf, EPS3, EPS3).reshape(9, 9)
    N3 = N.reshape(9, d, -1); X = L @ N; HN = L.conj().T @ X + np.einsum("pq,qdn->pdn", G9, N3).reshape(9*d, -1)
    K = N.conj().T @ HN; mu, V = np.linalg.eigh(0.5*(K + K.conj().T)); Tm = np.linalg.solve(Gam.conj().T @ Gam, Gam.conj().T @ HN)
    c = np.array([2*math.sqrt(T), 2/math.sqrt(T), 2/math.sqrt(T)]); out = []
    for u in dirs:
        D9 = np.einsum("kb,ikl,abc->ialc", u, EPS3, EPS3).reshape(9, 9); g9 = np.einsum("kb,abc->kac", u, EPS3).reshape(9, 3)
        dB = -c[:, None]*u + np.einsum("ijk,abc,ja,kb->ic", EPS3, EPS3, M0, u); dG9 = np.einsum("ic,ijk,abc->jakb", dB, EPS3, EPS3).reshape(9, 9)
        Y = np.einsum("pq,qdn->pdn", D9, N3).reshape(9*d, -1); XY = X.conj().T @ Y
        dGN = np.einsum("cp,pdn->cdn", g9.conj().T, N3).reshape(3*d, -1); Bm = dGN.conj().T @ Tm
        Kp = XY + XY.conj().T + N.conj().T @ np.einsum("pq,qdn->pdn", dG9, N3).reshape(9*d, -1) - Bm - Bm.conj().T
        out.append(np.real(np.sum(V.conj()*(Kp @ V), axis=0)))
    return mu, out


def fit(dv, eps, order):
    x = eps/eps.max(); Lg = np.log(eps); cols = [np.ones_like(x), Lg]
    for n in range(1, order + 1): cols += [x**n, x**n*Lg]
    c = np.linalg.lstsq(np.stack(cols, 1), dv, rcond=None)[0]; return float(c[0]), float(c[1])


def main(arch, out, jmax):
    P = json.load(gzip.open(glob.glob(os.path.join(arch, "zp_t3.0_j200_*.json.gz"))[0]))["results"]["points"]; meta = json.load(open(os.path.join(arch, "deep_meta.json")))["meta"]
    idx = {(m[0], m[2]): i for i, m in enumerate(meta)}; M0 = np.array(P[0]["field"]); raw = (np.array(P[idx[("competitor", 0.05)]]["field"]) - np.array(P[idx[("competitor", -0.05)]]["field"]))/0.1
    a = np.array([raw[0, 0], 0.5*(raw[1, 1] + raw[2, 2])]); uC = np.diag([a[0], a[1], a[1]]); removed = float(np.linalg.norm(raw - uC)); uC /= np.linalg.norm(uC)
    e = np.array([uC[0, 0], math.sqrt(2)*uC[1, 1]]); p = np.array([-e[1], e[0]]); p = p if p[0] > 0 else -p; uP = np.diag([p[0], p[1]/math.sqrt(2), p[1]/math.sqrt(2)]); dirs = [uC, uP]
    print("breathing direction (M11, sqrt2 M22): %s; orthogonal neutral direction: %s; non-neutral part removed %.2e" % (np.round(e, 6).tolist(), np.round(p, 6).tolist(), removed))
    res = {"M0": M0.tolist(), "uC": uC.tolist(), "uP": uP.tolist(), "jmax": jmax, "checks": {}}
    # checks of the derivative: trace against centred differences at j = 3, the lowest j = 4 eigenvalue, the raw slope for j <= 12
    mu3, d3 = sector(M0, 3, dirs); h = 1e-4
    for k, u in enumerate(dirs):
        fd = (fb.slice_modes(M0 + h*u, T, 3)[0].sum() - fb.slice_modes(M0 - h*u, T, 3)[0].sum())/(2*h); res["checks"]["trace_j3_dir%d" % k] = [float(d3[k].sum()), float(fd)]
    mu4, d4 = sector(M0, 4, dirs); res["checks"]["j4_lowest_mu_and_slopes"] = [float(mu4[0]), float(d4[0][0]), float(d4[1][0])]
    mu2, d2 = sector(M0, 2, dirs); res["checks"]["j2_lowest_mu_and_mean_slopes"] = [float(mu2[0]), float(d2[0][:2].mean()), float(d2[1][:2].mean())]
    print("checks:", json.dumps(res["checks"]))
    eps = np.geomspace(0.003, 0.03, 60); F = np.zeros((2, len(eps))); raw12 = np.zeros(2); t0 = time.time()
    for j in range(1, jmax + 1):
        mu, dd = sector(M0, j, dirs); om = np.sqrt(mu); E = np.exp(-np.outer(eps, mu)); wgt = (1/(2*om))[None, :] - np.outer(eps, om)
        for k in range(2):
            F[k] += 0.5*(j + 1)*((wgt*E) @ dd[k])
            if j <= 12: raw12[k] += 0.5*(j + 1)*float((dd[k]/(2*om)).sum())
        if j % 25 == 0: print("  j = %d  (%.0f s)" % (j, time.time() - t0), flush=True)
    res["raw_slope_j_le_12"] = raw12.tolist(); res["eps"] = eps.tolist(); res["F"] = F.tolist(); res["fits"] = {}
    print("raw unsubtracted slope, j = 1..12: breathing %.6f, orthogonal %.6f" % tuple(raw12))
    Bf, _ = fb.magnetic(M0, T); c = np.array([2*math.sqrt(T), 2/math.sqrt(T), 2/math.sqrt(T)])
    for k, name in enumerate(("breathing", "orthogonal")):
        u = dirs[k]; ddens = float((Bf*(-c[:, None]*u + np.einsum("ijk,abc,ja,kb->ic", EPS3, EPS3, M0, u))).sum()); pred = B0/(16*math.pi**2)*VOL*ddens; rows = {}
        for win in ((0.003, 0.02), (0.004, 0.03), (0.003, 0.03)):
            m = (eps >= win[0]*0.9999) & (eps <= win[1]*1.0001)
            for order in (3, 4):
                A, Bc = fit(F[k][m], eps[m], order); rows["%g-%g/order%d" % (win[0], win[1], order)] = {"A": A, "B": Bc, "zeta": A - GE*Bc, "B_over_predicted": Bc/pred}
        res["fits"][name] = {"d_density": ddens, "B_predicted": pred, "rows": rows}; z = [r["zeta"] for r in rows.values()]; bb = [r["B_over_predicted"] for r in rows.values()]
        print("%s: zeta force %.5f to %.5f (median %.5f) | log coefficient / predicted %.5f to %.5f" % (name, min(z), max(z), float(np.median(z)), min(bb), max(bb)))
    with open(out, "w") as f: json.dump(res, f, indent=1)
    print("written to %s  (%.0f s)" % (out, time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 200)
