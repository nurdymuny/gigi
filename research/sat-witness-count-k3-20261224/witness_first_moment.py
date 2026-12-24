"""Witness first moments for random 3-SAT at density 4.2 (k = 3). Exploratory, unregistered, double precision.

Planted law: x = all true, Poisson clause processes. Per n: t1 (forcing) clauses lam = 3a/7 (lam per variable),
t2 clauses 3a/7, t3 clauses a/7. A forced variable is the unique x-true variable of a t1 clause.

All exponents are asymptotic upper bounds (Chernoff over the clause counts, exact occupancy rate for coverage):
  (1/n) ln E[count] <= entropy + inf over tilts of the log-moment terms.
Coverage of m bins by Y uniform slots uses the Legendre dual G(z) = -ln(e^z - 1) + e^z ln(1 - e^-z) of the
surjection rate g(c) = c ln c - c + ln(e^w - 1) - c ln w, with c = w e^w / (e^w - 1).

Counts:
  SB   pairs (S,B): S forced flipped, B unforced flipped, every S-vertex covered by an in-edge from S or exempt
       (refined exceptional set: S-variables of t2 clauses with both x-true variables in S u B and x-false in S).
  SRu  pairs (S,R), R = flipped unforced variables lying in a clause forcing an S-vertex or x-true in an exempting
       clause (the device of Wang, Yin, Yu and Zhang); every R-vertex is used.
  SRn  pairs (S,R), R = flipped unforced variables NEEDED: in a forcing clause of S with no S-member, or x-true in an
       exempting clause.
  Horn fully supported flip sets K = S u R (no exemptions): every vertex lies in a clause forcing another K-vertex,
       or is the x-false variable of a t2 clause whose two x-true variables are in K.
"""
import re
import numpy as np
import mpmath as mp
from scipy.optimize import minimize
import warnings
warnings.filterwarnings("ignore")

ALPHA = 4.2
LAM = 3 * ALPHA / 7
T2P, T3P = 3 * ALPHA / 7, ALPHA / 7
P0 = np.exp(-LAM)


def G(z):
    return -np.log(np.expm1(z)) + np.exp(z) * np.log(-np.expm1(-z))


def ent(*fr):
    return -sum(f * np.log(f) for f in fr if f > 0)


def poisson_profile(lam, K=40):
    k = np.arange(K)
    from scipy.special import gammaln
    return np.exp(-lam + k * np.log(lam) - gammaln(k + 1))


def LS(p, w):
    k = np.arange(len(p))
    return np.log(np.sum(p[1:] * w ** k[1:]))


# ---------------------------------------------------------------- the four inner objectives
def inner(params, kind, s, b, theta, p, T2, T3, cover=True):
    z, om, eta = params
    o = 1 - s - b
    sp = s + b
    ez, eo, ee = np.exp(z), np.exp(om), np.exp(-eta)
    if not cover:
        ez = eo = 1.0
    if kind == "SB":   # b = flipped unforced (all of B); o = unflipped
        w = s * s * ez * ez + 2 * s * (1 - s) * ez + b * b + 2 * b * o + o * o * ee
        LX = T2 * s * (ez * (s * ez + b) ** 2 - sp * sp)
        L2 = T2 * sp * sp * o * (ee - 1)
        cov = s * G(z) if cover else 0.0
        return cov + eta * theta + s * LS(p, w) + LX + L2 + T3 * sp ** 3 * (ee - 1)
    if kind in ("SRu", "SRn"):
        if kind == "SRu":
            w = s * s * ez * ez + 2 * s * b * ez * eo + 2 * s * o * ez + b * b * eo * eo + 2 * b * o * eo + o * o * ee
        else:
            w = s * s * ez * ez + 2 * s * b * ez + 2 * s * o * ez + b * b * eo * eo + 2 * b * o * eo + o * o * ee
        LX = T2 * s * (ez * (s * ez + b * eo) ** 2 - sp * sp)
        L2 = o * np.log(p[0] + (1 - p[0]) * np.exp(T2 * sp * sp * (ee - 1)))
        return (s * G(z) + (b * G(om) if b > 0 else 0.0) + eta * theta + s * LS(p, w) + LX + L2
                + T3 * sp ** 3 * (ee - 1))
    if kind == "Horn":
        w = s * s * ez * ez + 2 * s * b * ez * eo + 2 * s * o * ez + b * b * eo * eo + 2 * b * o * eo + o * o * ee
        LH = T2 * sp * sp * (s * ez + b * eo + o * ee - 1)
        return (s * G(z) + (b * G(om) if b > 0 else 0.0) + eta * theta + s * LS(p, w) + LH
                + T3 * sp ** 3 * (ee - 1))
    raise ValueError(kind)


def phi(kind, s, b, theta, p, T2, T3, cover=True, eta_inf=False, fixed=None):
    """fixed=None: Poissonized clause counts (rates as given). fixed='planted': exactly m = alpha n clauses, via the
    tilt bound P_fixed(E) <= P_Pois(beta)(E) / P_Pois(beta)(M = m) (all three classes scale with beta).
    fixed='profile': t2 and t3 counts fixed at their measured values (separate tilts b2, b3); forcing counts i.i.d."""
    o = 1 - s - b
    H = ent(s, b, o)
    def obj(v):
        z, om, eta = v[:3]
        if fixed == "planted":
            beta = v[3]
            lam = 3 * beta / 7
            pp = poisson_profile(lam)
            corr = beta - ALPHA + ALPHA * np.log(ALPHA / beta)
            return b * np.log(pp[0]) + inner([z, om, eta], kind, s, b, theta, pp, 3 * beta / 7, beta / 7, cover) + corr
        if fixed == "profile":
            b2, b3 = v[3], v[4]
            corr = b2 - T2 + T2 * np.log(T2 / b2) + b3 - T3 + T3 * np.log(T3 / b3)
            return b * np.log(p[0]) + inner([z, om, eta], kind, s, b, theta, p, b2, b3, cover) + corr
        return b * np.log(p[0]) + inner([z, om, eta], kind, s, b, theta, p, T2, T3, cover)
    bnds = [(1e-6, 30), (1e-6, 30), (60, 60) if eta_inf else (0, 60)]
    x0e = 60.0 if eta_inf else 1.0
    extra, xe = [], []
    if fixed == "planted":
        extra, xe = [(0.5 * ALPHA, 2 * ALPHA)], [ALPHA]
    if fixed == "profile":
        extra, xe = [(0.3 * T2, 3 * T2), (0.3 * T3, 3 * T3)], [T2, T3]
    best = min((minimize(obj, x0=[z0, o0, x0e] + xe, method="L-BFGS-B", bounds=bnds + extra)
                for z0 in (0.3, 1.0, 2.5) for o0 in (0.3, 1.5)), key=lambda r: r.fun)
    return H + best.fun


def level(kind, s, theta, p, T2, T3, fixed=None):
    if kind == "SB":
        bs = np.concatenate([np.geomspace(1e-5, 0.02, 30), np.linspace(0.02, 0.3, 57)])
    else:
        bs = np.concatenate([[0.0], np.geomspace(1e-5, 0.02, 25), np.linspace(0.025, 0.16, 28)])
    return max((phi(kind, s, b, theta, p, T2, T3, fixed=fixed), b) for b in bs if s + b < 0.999)


def load_profile(fam, path="profiles.log"):
    P, T2, T3 = [], [], []
    for line in open(path):
        if not line.startswith(fam + " "):
            continue
        if "histogram" in line:
            P.append([float(v) for v in line.split(":")[-1].split()])
        if "classes" in line:
            T2.append(float(re.search(r"t2=([\d.]+)", line).group(1)))
            T3.append(float(re.search(r"t3=([\d.]+)", line).group(1)))
    pm = np.mean(P, axis=0)
    return pm / pm.sum(), float(np.mean(T2)), float(np.mean(T3)), len(P)


def and_or(p, tol=1e-9, maxit=100000):
    """Least fixed point of q = E[(1-(1-a)^2)^N ; N>=1]/P(N>=1), a = p0 + (1-p0) q (repairable variables)."""
    k = np.arange(len(p))
    q, it = 0.0, 0
    while it < maxit:
        a = p[0] + (1 - p[0]) * q
        t = 1 - (1 - a) ** 2
        qn = np.sum(p[1:] * t ** k[1:]) / (1 - p[0])
        it += 1
        if abs(qn - q) < tol:
            q = qn
            break
        q = qn
    return q, it


if __name__ == "__main__":
    pP = poisson_profile(LAM)
    print(f"alpha={ALPHA} lam={LAM:.4f} planted unforced fraction e^-lam={P0:.5f}")

    print("\n[check 1] occupancy dual: inf_z [G(z) + mu(e^z - 1)] = ln(1 - e^-mu)")
    for mu in (0.3, 1.0, 2.5):
        r = minimize(lambda v: G(v[0]) + mu * np.expm1(v[0]), x0=[1.0], bounds=[(1e-8, 40)], method="L-BFGS-B")
        print(f"  mu={mu}: dual={r.fun:.8f}  exact={np.log(-np.expm1(-mu)):.8f}")

    print("\n[check 2] surjection rate g(c) vs exact (1/m) ln[surj(cm,m)/m^(cm)] (mpmath, m=400)")
    mp.mp.dps = 400
    for c in (1.2, 2.0, 3.0):
        m = 400
        Y = int(c * m)
        tot = mp.fsum((-1) ** j * mp.binomial(m, j) * mp.power(1 - mp.mpf(j) / m, Y) for j in range(m + 1))
        exact = float(mp.log(tot) / m)
        wv = float(mp.findroot(lambda w: w * mp.e ** w / (mp.e ** w - 1) - c, 1.0))
        g = c * np.log(c) - c + np.log(np.expm1(wv)) - c * np.log(wv)
        print(f"  c={c}: g={g:.6f} exact(m=400)={exact:.6f}")

    print("\n[check 3] coverage off, theta=0: SB bookkeeping vs planted solutions at distance d")
    for d in (0.05, 0.1, 0.2, 0.3):
        vals = [phi("SB", s, d - s, 0.0, pP, T2P, T3P, cover=False, eta_inf=True) for s in np.linspace(0.0005, d - 0.0005, 400)]
        valsF = [phi("SB", s, d - s, 0.0, pP, T2P, T3P, cover=False, eta_inf=True, fixed="planted") for s in np.linspace(0.0005, d - 0.0005, 400)]
        pois = ent(d, 1 - d) - ALPHA * (1 - (1 - d) ** 3) / 7
        exact = ent(d, 1 - d) + ALPHA * np.log(1 - (1 - (1 - d) ** 3) / 7)
        print(f"  d={d}: Poissonized split max={max(vals):.6f} (closed form {pois:.6f});  fixed-m split max={max(valsF):.6f} (exact {exact:.6f})")

    pR, T2R, T3R, cnt = load_profile("random")
    pPl, T2Pl, T3Pl, cntp = load_profile("planted")
    print(f"\n[profiles] planted measured ({cntp} solutions): p0={pPl[0]:.5f} mean k={np.dot(np.arange(len(pPl)), pPl):.4f} "
          f"T2={T2Pl:.4f} T3={T3Pl:.4f}")
    print(f"[profiles] random-formula solver solutions ({cnt}): p0={pR[0]:.5f} mean k={np.dot(np.arange(len(pR)), pR):.4f} "
          f"T2={T2R:.4f} T3={T3R:.4f}")

    print("\n[repairability] AND-OR least fixed point (1 = every forced variable has a finite repair tree)")
    for name, p in (("planted Poisson(1.8)", pP), ("solver profile", pR)):
        q, it = and_or(p)
        kmean = np.dot(np.arange(len(p)), p) / (1 - p[0])
        print(f"  {name}: q*={q:.9f} after {it} iterations; forcing-digraph edges to forced vertices per forced "
              f"vertex = 2*E[k|k>=1]*(1-p0) = {2 * kmean * (1 - p[0]):.4f}")

    levels = (0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4)
    runs = [("SB", "planted", pP, T2P, T3P, "planted"), ("SRu", "planted", pP, T2P, T3P, "planted"),
            ("SRn", "planted", pP, T2P, T3P, "planted"), ("Horn", "planted", pP, T2P, T3P, "planted"),
            ("Horn", "solver profile", pR, T2R, T3R, "profile")]
    for kind, lab, p, T2, T3, fx in runs:
        for theta in (0.0, 1e-3):
            print(f"\n[{kind} | {lab} | fixed clause counts | theta={theta}]  level s : max exponent (at b or rho)")
            for s in levels:
                v, b = level(kind, s, theta, p, T2, T3, fixed=fx)
                print(f"  s={s:<6} {v:+.5f} (at {b:.5f})")
