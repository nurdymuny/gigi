"""The dressing check (docs/research/dressing-check-registration-2026-11-29.md): can the one-loop fast zero-point energy
at the winding-one well be absorbed into a renormalized Chern--Simons superpotential (three parameters)?

f(p) = 1/2 E0_fast(2p) (units of scripts/helike_m3_background.py). Seven data at p_MC = diag(u,1,1), t = 3:
the gradient along e1, e2 and the Hessian entries (e1e1, e1e2, e2e2, n1n1, n2n2). The model is
delta V = sum_b c_b grad W1 . grad b, with b in {1/2|p1|^2, 1/2(|p2|^2+|p3|^2), -det p}, fitted by weighted least squares.
The verdict rule, uncertainty and known-answer gates G1-G4 are fixed in the registration.
usage: python scripts/check_dressing_absorbable.py OUT.json [--jmax 200]"""
import argparse
import copy
import json
import math
from pathlib import Path

import numpy as np
import sympy as sp

import helike_m3_zero_point as zp
import helike_m3_zeta as z

T = 3.0
U = 1 / math.sqrt(T)
HS = (0.05, 0.1, 0.2)   # amendment A2: centre-free second derivatives
TAUS = (0.01, 0.02, 0.03)


def unit(m):
    m = np.array(m, dtype=float); return m / np.linalg.norm(m)


E = lambda i, j: np.eye(3)[:, [i]] @ np.eye(3)[[j], :]
DIRS = {
    "e1": unit(E(0, 0)),
    "e2": unit(E(1, 1) + E(2, 2)),
    "ep": unit(unit(E(0, 0)) + unit(E(1, 1) + E(2, 2))),
    "n1": unit(E(0, 1) + U * E(1, 0)),
    "n2": unit(E(1, 1) - E(2, 2)),
    "gauge": unit(E(1, 2) - E(2, 1)),
}


def model_matrix():
    """7x3 matrix: the seven directional derivatives (p-coordinates) of phi_b = grad W1 . grad b at p_MC."""
    P = sp.Matrix(3, 3, sp.symbols("p0:9", real=True))
    t = sp.Integer(3); u = 1 / sp.sqrt(t); om = [sp.sqrt(t), u, u]
    rows = [P.row(k) for k in range(3)]
    W1 = sum(om[k] * (rows[k] * rows[k].T)[0] for k in range(3)) / 2 - P.det()
    bs = [(rows[0] * rows[0].T)[0] / 2, ((rows[1] * rows[1].T)[0] + (rows[2] * rows[2].T)[0]) / 2, -P.det()]
    xs = list(P)
    grad = lambda f: sp.Matrix([sp.diff(f, x) for x in xs])
    gW = grad(W1)
    at = {P[i, j]: (u if (i, j) == (0, 0) else (1 if i == j else 0)) for i in range(3) for j in range(3)}
    cols = []
    for b in bs:
        phi = (gW.T * grad(b))[0]
        g = grad(phi).subs(at); H = sp.hessian(phi, xs).subs(at)
        g = np.array(g, dtype=float).ravel(); H = np.array(H, dtype=float)
        d = {k: v.ravel() for k, v in DIRS.items()}
        cols.append([d["e1"] @ g, d["e2"] @ g, d["e1"] @ H @ d["e1"], d["e1"] @ H @ d["e2"], d["e2"] @ H @ d["e2"],
                     d["n1"] @ H @ d["n1"], d["n2"] @ H @ d["n2"]])
    return np.array(cols).T


def cap(p, jc):
    p = copy.deepcopy(p); p["sectors"] = [x for x in p["sectors"] if x["j"] <= jc]; return p


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--jmax", type=int, default=200)
    a = ap.parse_args()
    work = Path(a.out).parent; work.mkdir(parents=True, exist_ok=True)
    F0 = np.diag([2 * U, 2.0, 2.0])
    fields, keys = [F0.tolist()], [("centre", 0, 0)]
    for name, d in DIRS.items():
        for h in HS:
            for sg in (+1, -1):
                fields.append((F0 + sg * h * d).tolist()); keys.append((name, h, sg))
    pts = zp.spectra(T, a.jmax, (), fields=fields, work=work)
    centre = pts[0]

    def diff(pt, jc=None, tau0=0.02, key="dE0_fast"):
        r = z.zeta_fast(cap(centre, jc) if jc else centre, cap(pt, jc) if jc else pt, tau0=tau0)
        return r[key]

    def derivs(jc=None, tau0=0.02, key="dE0_fast"):
        """Directional first and second derivatives in F along each direction, per step, and Richardson."""
        out = {}
        for name in DIRS:
            dd = {h: (diff(pts[keys.index((name, h, +1))], jc, tau0, key), diff(pts[keys.index((name, h, -1))], jc, tau0, key))
                  for h in HS}
            first = {h: (dd[h][0] - dd[h][1]) / (2 * h) for h in HS}
            # amendment A2: the centre value jumps at the flat point (slice dimension), so never use it in 2nd derivatives
            second = {h: (dd[2 * h][0] - dd[h][0] + dd[2 * h][1] - dd[h][1]) / (3 * h * h) for h in HS if 2 * h in dd}
            r1 = (4 * first[0.05] - first[0.1]) / 3
            r2 = (4 * second[0.05] - second[0.1]) / 3
            out[name] = {"first": r1, "second": r2, "first_h": first[0.05], "second_h": second[0.05]}
        return out

    def data(dv, which="best"):
        g = lambda n: dv[n]["first" if which == "best" else "first_h"]
        s = lambda n: dv[n]["second" if which == "best" else "second_h"]
        mixed = s("ep") - 0.5 * (s("e1") + s("e2"))
        # p-derivatives: grad_p f . e = dE/dsigma ; e.Hess_p f.e' = 2 d2E/dsigma2
        return np.array([g("e1"), g("e2"), 2 * s("e1"), 2 * mixed, 2 * s("e2"), 2 * s("n1"), 2 * s("n2")])

    base = derivs()
    D = data(base)
    variants = {"step": data(base, "h"), "trunc": data(derivs(jc=a.jmax - 20))}
    for tau in TAUS:
        if tau != 0.02:
            variants[f"tau{tau}"] = data(derivs(tau0=tau))
    sigma = np.max(np.abs(np.stack([v - D for v in variants.values()])), axis=0)
    sigma = np.maximum(sigma, 1e-12)
    M = model_matrix()
    rank = int(np.linalg.matrix_rank(M, tol=1e-9))
    Wt = np.diag(1 / sigma)
    c, *_ = np.linalg.lstsq(Wt @ M, Wt @ D, rcond=None)
    r = M @ c - D
    nr, ns, nd = map(float, (np.linalg.norm(r), np.linalg.norm(sigma), np.linalg.norm(D)))
    if ns > 0.1 * nd:
        verdict = "INCONCLUSIVE (uncertainty too large: amendment A1)"
    elif nr <= max(3 * ns, 0.02 * nd):
        verdict = "PASS"
    elif nr > 3 * ns and nr > 0.10 * nd:
        verdict = "FAIL"
    else:
        verdict = "INCONCLUSIVE"
    # also the unweighted fit, for reference
    cu, *_ = np.linalg.lstsq(M, D, rcond=None); ru = M @ cu - D
    # G1: gauge direction gradient
    g1 = {"grad_gauge": base["gauge"]["first"], "sigma_scale": float(np.max(sigma[:2])),
          "pass": bool(abs(base["gauge"]["first"]) <= 3 * max(np.max(sigma[:2]), 1e-12) + 1e-9)}
    # G2: the scheme (log-coefficient) part must be absorbable: dC data fitted by the same model
    DC = data(derivs(key="dC"))
    cc, *_ = np.linalg.lstsq(M, DC, rcond=None); rc = M @ cc - DC
    g2 = {"rel_resid": float(np.linalg.norm(rc) / max(np.linalg.norm(DC), 1e-300)), "coeffs": cc.tolist(), "data": DC.tolist()}
    g2["pass"] = bool(g2["rel_resid"] <= 1e-3)
    labels = ["grad e1", "grad e2", "H e1e1", "H e1e2", "H e2e2", "H n1n1 (charge 1)", "H n2n2 (charge 2)"]
    rec = {
        "registration": "docs/research/dressing-check-registration-2026-11-29.md", "t": T, "jmax": a.jmax, "steps": HS,
        "labels": labels, "data": D.tolist(), "sigma": sigma.tolist(), "variants": {k: v.tolist() for k, v in variants.items()},
        "model_matrix": M.tolist(), "rank": rank,
        "fit": {"c": dict(zip(["d_omega1", "d_omega_perp", "d_g"], c.tolist())), "residual": r.tolist(),
                "norm_resid": nr, "norm_sigma": ns, "norm_data": nd, "rel_resid": nr / nd,
                "resid_over_sigma": (r / sigma).tolist()},
        "fit_unweighted": {"c": cu.tolist(), "residual": ru.tolist(), "rel_resid": float(np.linalg.norm(ru) / nd)},
        "gates": {"G1_gauge": g1, "G2_scheme": g2, "G3_rank": {"rank": rank, "pass": rank == 3}},
        "verdict": verdict,
    }
    Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({k: rec[k] for k in ("data", "sigma", "fit", "gates", "verdict")}, indent=1))


if __name__ == "__main__":
    main()
