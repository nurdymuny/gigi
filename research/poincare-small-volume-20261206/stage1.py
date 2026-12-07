"""Stage 1: the tower's one-loop effective potential V_1 on the instanton plane, with the registered controls.

Registration: docs/research/poincare-small-volume-prereg-2026-12-06.md (frozen before this script ran).
V_1(M) = (1/2) sum_{j>=12} m_0(j) [tr sqrt(H+GG^*)_j - tr sqrt(G^*G)_j], zeta-regularised at mu = 1/R = 1, reported
relative to theta. With z the zeta variable, eps = z + 1/2, g0 = 1/Gamma(-1/2) and g1 = (1/Gamma)'(-1/2):
  V_1(M) - V_1(theta) = (1/2) [ g0 (I_T + c2 log T + c3 T + c4 T^2/2 - J_T) + g1 c2 ],
  I_T = sum over tower modes (vector minus ghost, M minus theta) of sqrt(l) Gamma(-1/2, T l),
  J_T = the same over the j = 0 modes of the regularised int_0^T s^{-3/2} e^{-s l} ds,
  c2 = vol (4 pi)^{-3/2} Delta A_2 (Gilkey), c3 and c4 fitted to the spectral heat trace on [T, 4T].
Nonidentity deck terms below T are dropped (their size is reported). usage: python stage1.py [controls|plane]
"""
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.special import erfcx, digamma, gamma

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stage1_ops as OPS  # noqa: E402

T = 5e-4
G0 = 1 / gamma(-0.5)
G1 = -digamma(-0.5) / gamma(-0.5)
SIGNS = None
CLASSES = ((1, (2, 0)), (1, (-2, 0)), (30, (0, 0)), (20, (1, 0)), (20, (-1, 0)),
           (12, (0, 1)), (12, (1, -1)), (12, (-1, 1)), (12, (0, -1)))


def _mul(p, q):
    a, b = p
    c, d = q
    return a * c + b * d, a * d + b * c + b * d


def m0_table(last):
    """m_0(j) = <chi_j, 1>_{2I}, exactly (Z[phi] arithmetic, as certify_brackets.py)."""
    num = [[0, 0] for _ in range(last + 1)]
    for size, x in CLASSES:
        prev, curr = (0, 0), (1, 0)
        for j in range(last + 1):
            num[j][0] += size * curr[0]
            num[j][1] += size * curr[1]
            u, v = _mul(x, curr)
            prev, curr = curr, (u - prev[0], v - prev[1])
    assert all(v == 0 and u % 120 == 0 for u, v in num)
    return [u // 120 for u, _ in num]


def jmax(t):
    """Sector cutoff: e^{-T j^2 / max(1,t)} <= e^{-40} beyond it (tower frequencies^2 >= j^2/max(1,t))."""
    return int(math.ceil(math.sqrt(40 * max(1.0, t) / T)))


def spectra_set(t, a, b, M0):
    vec, gh, wv, wg = [], [], [], []
    for j in range(12, jmax(t) + 1, 2):
        if M0[j] == 0:
            continue
        ev, eg = OPS.spectra(j, t, a, b, SIGNS)
        vec.append(ev)
        gh.append(eg)
        wv.append(np.full(ev.size, M0[j], float))
        wg.append(np.full(eg.size, M0[j], float))
    e0v, e0g = OPS.spectra(0, t, a, b, SIGNS)
    return dict(vec=np.concatenate(vec), gh=np.concatenate(gh), wv=np.concatenate(wv), wg=np.concatenate(wg),
                j0v=e0v, j0g=e0g)


def upper_part(lam, w):
    """sum w sqrt(l) Gamma(-1/2, T l) = sum w [2 e^{-Tl}/sqrt(T) - 2 sqrt(pi) sqrt(l) erfc(sqrt(Tl))]."""
    x = T * lam
    sx = np.sqrt(x)
    vals = np.exp(-x) * (2 / math.sqrt(T) - 2 * math.sqrt(math.pi) * np.sqrt(lam) * erfcx(sx))
    return math.fsum((w * vals).tolist())


def j0_part(lam):
    """sum over modes of the regularised int_0^T s^{-3/2} e^{-s l} ds = sum_k (-l)^k T^{k-1/2} / (k! (k-1/2))."""
    tot = 0.0
    for l in lam:
        s, term, k = 0.0, 1.0, 0
        while True:
            c = term * T ** (k - 0.5) / (k - 0.5)
            s += c
            k += 1
            term *= -l / k
            if abs(c) < 1e-18 and k > 3:
                break
        tot += s
    return tot


def heat(S, s):
    return (math.fsum((S["wv"] * np.exp(-s * S["vec"])).tolist()) - math.fsum((S["wg"] * np.exp(-s * S["gh"])).tolist()))


def heat_j0(S, s):
    return float(np.exp(-s * S["j0v"]).sum() - np.exp(-s * S["j0g"]).sum())


def F_matrices(t, a, b):
    """F_ij (gauge vectors, builder units, orthonormal frame) at diag(a,b,b)."""
    g = np.array([t, 1.0, 1.0])
    s = np.sqrt(g)
    c = OPS.C * s[None, None, :] / (s[:, None, None] * s[None, :, None])
    M = OPS.background(a, b, t)
    F = {}
    for i in range(3):
        for jj in range(3):
            F[(i, jj)] = OPS.adm(M[i]) @ M[jj] - sum(c[i, jj, k] * M[k] for k in range(3))
    return F


def c2_gilkey(t, a, b):
    """c2 = vol (4 pi)^{-3/2} Delta A_2, Delta A_2 = (1/360)[180 tr(E_F^2) + 30 (3 - 1) sum_ij tr(X_ij^2)] where
    X_ij = ad(F_ij) on colour and E_F = -2 ad(F) on frame x colour (vector Weitzenbock term). Also returns the
    classical energy (coefficient of 1/g^2): vol * (1/2) sum_{i<j} |F_ij|^2."""
    F = F_matrices(t, a, b)
    X = {k: OPS.adm(v) for k, v in F.items()}
    EF = np.zeros((9, 9))
    for i in range(3):
        for jj in range(3):
            EF[3 * i:3 * i + 3, 3 * jj:3 * jj + 3] = -2 * X[(i, jj)]
    trE2 = float(np.trace(EF @ EF))
    trX2 = sum(float(np.trace(X[k] @ X[k])) for k in X)
    dA2 = (180 * trE2 + 30 * 3 * trX2 - 30 * trX2) / 360
    vol = 2 * math.pi ** 2 * math.sqrt(t) / 120
    energy = vol * 0.5 * sum(float(F[(i, jj)] @ F[(i, jj)]) for i in range(3) for jj in range(i + 1, 3))
    return vol * (4 * math.pi) ** -1.5 * dA2, energy


def V_rel(S, S0, t, a, b, window=True):
    c2, energy = c2_gilkey(t, a, b)
    I_T = (upper_part(S["vec"], S["wv"]) - upper_part(S["gh"], S["wg"])) - (
        upper_part(S0["vec"], S0["wv"]) - upper_part(S0["gh"], S0["wg"]))
    J_T = (j0_part(S["j0v"]) - j0_part(S["j0g"])) - (j0_part(S0["j0v"]) - j0_part(S0["j0g"]))
    fit = dict(c3=0.0, c4=0.0, c2_fit=None, rms=None)
    if window and energy > 1e-14:
        ss = np.linspace(T, 4 * T, 25)
        y = np.array([heat(S, s) - heat(S0, s) + (heat_j0(S, s) - heat_j0(S0, s)) for s in ss])
        X3 = np.column_stack([ss ** 1.5, ss ** 2.5])
        coef, *_ = np.linalg.lstsq(X3, y - c2 * np.sqrt(ss), rcond=None)
        Xf = np.column_stack([np.sqrt(ss), ss ** 1.5, ss ** 2.5])
        cf, *_ = np.linalg.lstsq(Xf, y, rcond=None)
        resid = y - c2 * np.sqrt(ss) - X3 @ coef
        fit = dict(c3=float(coef[0]), c4=float(coef[1]), c2_fit=float(cf[0]), rms=float(np.sqrt(np.mean(resid ** 2))))
    V = 0.5 * (G0 * (I_T + c2 * math.log(T) + fit["c3"] * T + fit["c4"] * T * T / 2 - J_T) + G1 * c2)
    return dict(V1_rel=V, c2=c2, classical_energy=energy, logmu_coeff=G0 * c2,
                logmu_expected=-(22 / 3) / (8 * math.pi ** 2) * energy, **fit)


def E_alpha_paper(t):
    """The holonomy paper's E_alpha(t) in double precision (finite sum, T = 1/20000, J = 1800)."""
    from scipy.special import erfcx as ex
    import importlib.util
    spec = importlib.util.spec_from_file_location("cb", HERE.parents[1] / "docs/papers/berger-poincare/certify_brackets.py")
    cb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cb)
    wa, _ = cb.relative_weights(1800)
    TT = 1 / 20000
    r = math.sqrt(t)
    tot = 6 / math.sqrt(TT)

    def Gm(lam):
        x = TT * lam * lam
        return lam * np.exp(-x) * (2 / np.sqrt(x) - 2 * math.sqrt(math.pi) * ex(np.sqrt(x)))
    for j in range(0, 1801, 2):
        if wa[j] == 0:
            continue
        part = (1 if j == 0 else 2) * Gm(np.array([2 * r + j / r]))[0] + 2 * Gm(np.array([(j + 2) / r]))[0]
        m = np.arange(j // 2)
        mid = np.sqrt(t + j * (j + 2) + m * m * 4 * (1 / t - 1))
        term = Gm(mid - r) + Gm(mid + r)
        if term.size:
            part += term[0] + 2 * term[1:].sum()
        tot += wa[j] * part
    return tot / (2 * gamma(-0.5))


def _point(args):
    t, a, b = args
    M0 = m0_table(jmax(t) + 2)
    S0 = spectra_set(t, 0.0, 0.0, M0)
    S = spectra_set(t, a, b, M0)
    out = V_rel(S, S0, t, a, b)
    out.update(t=t, a=a, b=b)
    return out


def init():
    global SIGNS
    SIGNS = OPS.fit_signs()


def controls():
    init()
    out = {}
    # C1 at t = 1: alpha minus theta, -173/90
    r = _point((1.0, 1.0, 1.0))
    out["C1_t1"] = dict(value=r["V1_rel"], target=-173 / 90, deviation=r["V1_rel"] + 173 / 90)
    print("C1 t=1:", out["C1_t1"], flush=True)
    # C1 at the thirteen replay values
    rows = []
    csv = (HERE.parents[1] / "docs/papers/berger-poincare/figures/replay-points.csv").read_text().split("\n")[1:]
    for line in csv:
        if not line.strip():
            continue
        t = float(line.split(",")[0])
        ea = float(line.split(",")[1])
        rr = _point((t, 1.0, 1.0))
        target = ea - (math.sqrt(t + 8) - math.sqrt(t))
        rows.append(dict(t=t, value=rr["V1_rel"], target_from_replay=target, deviation=rr["V1_rel"] - target))
        print(rows[-1], flush=True)
    out["C1_replay"] = rows
    # C2: Gilkey's log-mu coefficient against -b0/(8 pi^2) * classical energy, and the spectral fit of c2
    c2rows = []
    for (t, a, b) in [(1.0, 0.5, 0.5), (0.4822, 0.7, 0.4), (2.1117, 0.3, 0.8), (3.0, 0.9, 0.2)]:
        rr = _point((t, a, b))
        rel = rr["logmu_coeff"] / rr["logmu_expected"] - 1
        c2rows.append(dict(t=t, a=a, b=b, logmu_coeff=rr["logmu_coeff"], expected=rr["logmu_expected"],
                           relative_deviation=rel, c2=rr["c2"], c2_spectral_fit=rr["c2_fit"],
                           c2_fit_relative=rr["c2_fit"] / rr["c2"] - 1, window_rms=rr["rms"], V1_rel=rr["V1_rel"]))
        print(c2rows[-1], flush=True)
    out["C2"] = c2rows
    return out


TS = [0.40, 0.4822, 0.60, 1.0, 1.5, 2.0, 2.1117, 2.5, 3.0]
_THETA = {}


def _plane_point(args):
    t, a, b, kind = args
    if SIGNS is None:
        init()
    M0 = m0_table(jmax(t) + 2)
    if t not in _THETA:
        _THETA[t] = spectra_set(t, 0.0, 0.0, M0)
    S = spectra_set(t, a, b, M0)
    out = V_rel(S, _THETA[t], t, a, b)
    out.update(t=t, a=a, b=b, kind=kind)
    return out


def path_points(t, n=9):
    """Points along the alpha -> theta instanton in diag(a,b,b), equally spaced in arclength."""
    from scipy.integrate import solve_ivp
    f = lambda tau, y: [-2 * math.sqrt(t) * (y[0] - y[1] ** 2), -(2 / math.sqrt(t)) * y[1] * (1 - y[0])]  # noqa: E731
    mu = -math.sqrt(t) + math.sqrt(t + 8)
    v = np.array([1.0, 2 / (math.sqrt(t) * mu)])
    v /= np.linalg.norm(v)
    ev = lambda tau, y: max(abs(y[0]), abs(y[1])) - 1e-6  # noqa: E731
    ev.terminal = True
    sol = solve_ivp(f, [0, 500], np.array([1.0, 1.0]) - 1e-6 * v, method="DOP853", rtol=1e-12, atol=1e-14,
                    dense_output=True, events=ev)
    tt = np.linspace(0, sol.t[-1], 4001)
    Y = sol.sol(tt)
    ds = np.r_[0, np.cumsum(np.hypot(*np.diff(Y, axis=1)))]
    return [tuple(map(float, sol.sol(np.interp(s, ds, tt)))) for s in np.linspace(0, ds[-1], n)[1:-1]]


def plane():
    jobs = []
    for t in TS:
        for a in np.arange(0, 1.0001, 0.125):
            for b in np.arange(0, 1.0001, 0.125):
                if a * a + 2 * b * b - 2 * a * b * b <= 1 + 1e-12 and not (a == 0 and b == 0):
                    jobs.append((t, float(a), float(b), "grid"))
        jobs += [(t, a, b, "path") for (a, b) in path_points(t)]
    jobs.sort(key=lambda x: -x[0])
    print(f"{len(jobs)} points", flush=True)
    with Pool(8, initializer=init) as pool:
        rows = []
        for r in pool.imap_unordered(_plane_point, jobs):
            rows.append(r)
            if len(rows) % 25 == 0:
                print(f"{len(rows)}/{len(jobs)}", flush=True)
    rows.sort(key=lambda r: (r["t"], r["kind"], r["a"], r["b"]))
    return rows


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "plane":
        t0 = time.time()
        rows = plane()
        (HERE / "stage1_plane.json").write_text(json.dumps(dict(T=T, jmax_rule="ceil(sqrt(40 max(1,t)/T))",
                                                                seconds=round(time.time() - t0), rows=rows),
                                                           indent=1, default=float) + "\n")
        sys.exit(0)
    mode = sys.argv[1] if len(sys.argv) > 1 else "controls"
    if mode == "controls":
        res = controls()
        (HERE / "stage1_controls.json").write_text(json.dumps(res, indent=1) + "\n")
