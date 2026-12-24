"""Tilted structure of the dominant Horn-core witnesses (planted law, fixed clause counts, theta = 0).
Supports per vertex at the saddle: c = w e^z with w = -ln(1 - e^-z) (the occupancy saddle)."""
import os, sys, numpy as np, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.optimize import minimize
warnings.filterwarnings("ignore")
from witness_first_moment import ALPHA, poisson_profile, inner, ent, level
for s in (0.005, 0.02, 0.05):
    v, rho = level("Horn", s, 0.0, poisson_profile(3 * ALPHA / 7), 3 * ALPHA / 7, ALPHA / 7, fixed="planted")
    o = 1 - s - rho
    def obj(x):
        z, om, eta, beta = x; lam = 3 * beta / 7; pp = poisson_profile(lam)
        return (rho * np.log(pp[0]) + inner([z, om, eta], "Horn", s, rho, 0.0, pp, 3 * beta / 7, beta / 7)
                + beta - ALPHA + ALPHA * np.log(ALPHA / beta))
    r = min((minimize(obj, x0=[z0, o0, 1.0, ALPHA], method="L-BFGS-B",
                      bounds=[(1e-6, 30), (1e-6, 30), (0, 60), (0.5 * ALPHA, 2 * ALPHA)]) for z0 in (0.3, 1, 2.5) for o0 in (0.3, 1.5)),
            key=lambda q: q.fun)
    z, om, eta, beta = r.x
    cS = -np.log(-np.expm1(-z)) * np.exp(z); cR = -np.log(-np.expm1(-om)) * np.exp(om)
    lam = 3 * beta / 7; pp = poisson_profile(lam); ez, eo, ee = np.exp(z), np.exp(om), np.exp(-eta)
    w = s*s*ez*ez + 2*s*rho*ez*eo + 2*s*o*ez + rho*rho*eo*eo + 2*rho*o*eo + o*o*ee
    k = np.arange(len(pp)); tw = pp[1:] * w ** k[1:]
    print(f"s={s} rho={rho:.5f} exponent={ent(s, rho, o) + r.fun:+.5f}  supports per S-vertex={cS:.3f} per R-vertex={cR:.3f} "
          f"forcing clauses per S-vertex (tilted)={np.sum(k[1:] * tw) / np.sum(tw):.3f} clause density beta={beta:.4f}")

print("\n(S,R) with needed R, planted, fixed clause counts, theta = 0: where S-coverage comes from at the optimum")
for s in (0.005, 0.02, 0.05):
    v, rho = level("SRn", s, 0.0, poisson_profile(3 * ALPHA / 7), 3 * ALPHA / 7, ALPHA / 7, fixed="planted")
    o = 1 - s - rho
    def obj(x):
        z, om, eta, beta = x; lam = 3 * beta / 7; pp = poisson_profile(lam)
        return (rho * np.log(pp[0]) + inner([z, om, eta], "SRn", s, rho, 0.0, pp, 3 * beta / 7, beta / 7)
                + beta - ALPHA + ALPHA * np.log(ALPHA / beta))
    r = min((minimize(obj, x0=[z0, o0, 1.0, ALPHA], method="L-BFGS-B",
                      bounds=[(1e-6, 30), (1e-6, 30), (0, 60), (0.5 * ALPHA, 2 * ALPHA)]) for z0 in (0.3, 1, 2.5) for o0 in (0.3, 1.5)),
            key=lambda q: q.fun)
    z, om, eta, beta = r.x; lam = 3 * beta / 7; pp = poisson_profile(lam); T2 = 3 * beta / 7
    def sLS(zz):
        ez, eo, ee = np.exp(zz), np.exp(om), np.exp(-eta)
        w = s*s*ez*ez + 2*s*rho*ez + 2*s*o*ez + rho*rho*eo*eo + 2*rho*o*eo + o*o*ee
        k = np.arange(len(pp)); return s * np.log(np.sum(pp[1:] * w ** k[1:]))
    def LX(zz):
        ez, eo = np.exp(zz), np.exp(om); return T2 * s * (ez * (s * ez + rho * eo) ** 2 - (s + rho) ** 2)
    h = 1e-6
    inedge = (sLS(z + h) - sLS(z - h)) / (2 * h); exempt = (LX(z + h) - LX(z - h)) / (2 * h)
    both_R = (rho * np.exp(om)) ** 2 / (s * np.exp(z) + rho * np.exp(om)) ** 2
    print(f"s={s} rho={rho:.5f} exponent={ent(s, rho, o) + r.fun:+.5f}  S-coverage from exemptions={exempt/(exempt+inedge):.3f} "
          f"from in-edges={inedge/(exempt+inedge):.3f}; exempting clauses with both true variables in R={both_R:.3f}")
