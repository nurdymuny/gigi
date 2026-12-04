#!/usr/bin/env python3
"""kinetic_log_test.py

One-loop kinetic logarithm at the vacuum of the Berger sphere, from the sector blocks in fast_blocks.py (same folder).

For a unit slow direction u at M = 0 it evaluates, with a heat regulator exp(-eps mu),
  pair sum     2m/g^2 = (1/4 Vol) sum_j (j+1) sum_{n,m} |<v_n, (d_u H) v_m>|^2 exp(-eps (mu_n + mu_m)/2) / (w_n w_m (w_n + w_m)^3)
  Coulomb term 2c/g^2 = (3/2 Vol) sum_j (j+1) sum_n <rho_u[v_n], (D* D)^-1 rho_u[v_n]> exp(-eps mu_n) / w_n,   rho_u[v] = (d_u Gamma)^dagger v
and fits the coefficient of log(eps). Prediction for SU(2): -(2/3)/(16 pi^2) and -8/(16 pi^2); Coulomb minus pair = -(22/3)/(16 pi^2).

usage: python kinetic_log_test.py [OUT.json]
"""
import json, math, sys, time
import numpy as np
import fast_blocks as fb


def kinetic_sums(t, u, jmax, eps):
    Vol = 2*math.pi**2*math.sqrt(t); M0 = np.zeros((3, 3)); Sm = np.zeros(len(eps)); Sc = np.zeros(len(eps))
    for j in range(1, jmax + 1):
        mu, V = fb.slice_modes(M0, t, j); om = np.sqrt(mu)
        dH = 0.5*(fb.hessian(u, t, j) - fb.hessian(-u, t, j))                  # exact: the Hessian is quadratic in M
        X = V.conj().T @ dH @ V; Wm = np.abs(X)**2/(np.outer(om, om)*np.add.outer(om, om)**3)
        Gam = fb.gauge(M0, t, j); R = (fb.gauge(u, t, j) - Gam).conj().T @ V
        cn = np.real(np.einsum("an,an->n", R.conj(), np.linalg.solve(Gam.conj().T @ Gam, R)))/om
        for i, e in enumerate(eps):
            ex = np.exp(-0.5*e*mu); Sm[i] += (j + 1)*float(np.real(ex @ Wm @ ex)); Sc[i] += (j + 1)*float((cn*ex*ex).sum())
    return Sm/(4*Vol), 3*Sc/(2*Vol)


def logcoef(d, eps, order):
    x = eps/eps.max(); L = np.log(eps); cols = [np.ones_like(x), L]
    for n in range(1, order + 1): cols += [x**n, x**n*L]
    return float(np.linalg.lstsq(np.stack(cols, 1), d, rcond=None)[0][1])


def main(out):
    rng = np.random.default_rng(28); uH = np.zeros((3, 3)); uH[1, 1], uH[2, 2] = 1/math.sqrt(2), -1/math.sqrt(2); uR = rng.normal(size=(3, 3)); uR /= np.linalg.norm(uR)
    pm, pc = -(2/3)/(16*math.pi**2), -8/(16*math.pi**2); res = {"predicted": {"pair": pm, "coulomb": pc, "total": pc - pm}, "numpy": np.__version__, "runs": []}
    print("predicted: pair %.9f  Coulomb %.9f  Coulomb - pair %.9f" % (pm, pc, pc - pm))
    for t, wide in ((1.0, (0.008, 0.06)), (3.0, (0.025, 0.12))):
        eps = np.geomspace(wide[0], wide[1], 60); inner = (eps >= 1.25*wide[0]) & (eps <= wide[1]/1.2)
        for name, u in (("Helike", uH), ("random", uR)):
            for jmax in (50, 60):
                t0 = time.time(); m2, c2 = kinetic_sums(t, u, jmax, eps); fits = {}
                for wname, mask in (("wide", np.ones(len(eps), bool)), ("inner", inner)):
                    for order in (2, 3, 4):
                        a, b = logcoef(m2[mask], eps[mask], order), logcoef(c2[mask], eps[mask], order); fits["%s/order%d" % (wname, order)] = {"pair": a, "coulomb": b, "total_over_predicted": (b - a)/(pc - pm)}
                res["runs"].append({"t": t, "direction": name, "u": u.tolist(), "jmax": jmax, "eps": eps.tolist(), "pair_sum": m2.tolist(), "coulomb": c2.tolist(), "fits": fits, "seconds": round(time.time() - t0, 1)})
                f3 = fits["wide/order3"]; sp = [fits[k]["total_over_predicted"] for k in fits if not k.endswith("order2")]
                print("t = %.0f  %-6s  jmax %d   order 3, wide window: pair %.9f  Coulomb %.9f  total/predicted %.6f   | orders 3-4, both windows: %.6f to %.6f" % (t, name, jmax, f3["pair"], f3["coulomb"], f3["total_over_predicted"], min(sp), max(sp)))
    with open(out, "w") as f: json.dump(res, f, indent=1)
    print("written to %s" % out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "kinetic_log_test.json")
