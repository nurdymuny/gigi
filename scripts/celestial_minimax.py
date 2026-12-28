"""Registered minimax study (registration c2cba6b2): certified brackets on C_{n,p}.

C_{n,p} is the best worst-case error for L_n(c) = int u^n c du over the class
int_{|u|>U} |c| <= U^-p, with radiative error ||delta f||_H <= 1.
Lower bound: an admissible packet c with ||c||_H <= 1 (two-point argument).
Upper bound: E(W) = int R(U) p U^(-p-1) dU + ||g_W||_H for a piecewise-linear window W.

Usage: python -I -B scripts/celestial_minimax.py gates OUT
       python -I -B scripts/celestial_minimax.py solve OUT
"""
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import scipy
from numpy.polynomial.legendre import leggauss
from scipy.optimize import minimize

GX, GW = leggauss(8)
P0 = (0.5, 1.0, 2.0, 3.0)
P1 = (1.5, 2.0, 3.0)
MESH = (12, 24)
WINDOW_END = 1e3
LOWER0 = {0.5: 0.890899, 1.0: 0.840896, 2.0: 0.793701, 3.0: 0.771105}
UPPER0 = {0.5: 2.00466, 1.0: 2.08185, 2.0: 1.87532, 3.0: 1.67871}
UPPER1 = {1.5: 3.15929, 2.0: 2.04835, 3.0: 1.38198}
MID0 = {0.5: 1.44778, 1.0: 1.46137, 2.0: 1.33451, 3.0: 1.22491}


# ---------- kernels on rectangles ----------

def _f(t, kind):
    """Second antiderivative of log|t| ('log') or of t^2 log|t| ('t2log'); zero at t = 0."""
    t = np.asarray(t, float)
    out = np.zeros_like(t)
    nz = t != 0
    a = np.abs(t[nz])
    if kind == "log":
        out[nz] = 0.5*a**2*np.log(a) - 0.75*a**2
    else:
        out[nz] = a**4*np.log(a)/12 - 7*a**4/144
    return out


def rect(a1, a2, b1, b2, kind):
    """int_{a1}^{a2} int_{b1}^{b2} k(x - y) dy dx, broadcast over arrays.
    Exact antiderivatives for near pairs; 8 x 8 Gauss-Legendre when the centres are at least
    four combined half-widths apart."""
    a1, a2, b1, b2 = np.broadcast_arrays(*(np.asarray(v, float) for v in (a1, a2, b1, b2)))
    out = _f(a2 - b1, kind) - _f(a2 - b2, kind) - _f(a1 - b1, kind) + _f(a1 - b2, kind)
    ca, cb, ha, hb = (a1 + a2)/2, (b1 + b2)/2, (a2 - a1)/2, (b2 - b1)/2
    sep = np.abs(ca - cb) >= 4*(ha + hb)
    if sep.any():
        x = ca[sep][:, None, None] + ha[sep][:, None, None]*GX[None, :, None]
        y = cb[sep][:, None, None] + hb[sep][:, None, None]*GX[None, None, :]
        d = np.abs(x - y)
        k = np.log(d) if kind == "log" else d**2*np.log(d)
        out[sep] = (k*GW[None, :, None]*GW[None, None, :]).sum((1, 2))*ha[sep]*hb[sep]
    return out


def slopes(nodes):
    """D with s = D a: the slope of the piecewise-linear function on each cell."""
    h = np.diff(nodes)
    n = len(nodes)
    D = np.zeros((n - 1, n))
    D[np.arange(n - 1), np.arange(n - 1)] = -1/h
    D[np.arange(n - 1), np.arange(1, n)] = 1/h
    return D


def cell_gram(nodes, kind, parity):
    """sum over cells and their mirror images of k(x - y), for a derivative of the given parity."""
    a1, a2 = nodes[:-1], nodes[1:]
    direct = rect(a1[:, None], a2[:, None], a1[None, :], a2[None, :], kind)
    mirror = rect(a1[:, None], a2[:, None], -a2[None, :], -a1[None, :], kind)
    G = direct + (mirror if parity == "even" else -mirror)
    return (G + G.T)/2


def packet_form(nodes, n):
    """||c||_H^2 = a^T P a for piecewise-linear c (even for n = 0, odd for n = 1)."""
    D = slopes(nodes)
    G = cell_gram(nodes, "log", "odd" if n == 0 else "even")  # parity of c'
    return -2*D.T @ G @ D


def window_form(nodes, n):
    """||g_W||_H^2 = W^T Q W for piecewise-linear W (even for n = 0, odd for n = 1)."""
    D = slopes(nodes)
    G = cell_gram(nodes, "t2log", "odd" if n == 0 else "even")
    return D.T @ G @ D/np.pi**2


# ---------- linear functionals of piecewise-linear packets ----------

def target_row(nodes, n):
    """L_n(c) = 2 int_0^inf u^n c du as a row acting on nodal values."""
    h, x0 = np.diff(nodes), nodes[:-1]
    row = np.zeros(len(nodes))
    if n == 0:
        row[:-1] += h
        row[1:] += h
    else:
        row[:-1] += 2*(x0*h/2 + h**2/6)
        row[1:] += 2*(x0*h/2 + h**2/3)
    return row


def tail_rows(nodes):
    """tau(u_i) = 2 int_{u_i}^inf c du for nonnegative c, one row per node i < last."""
    h = np.diff(nodes)
    cellmass = np.zeros((len(h), len(nodes)))
    cellmass[np.arange(len(h)), np.arange(len(h))] = h
    cellmass[np.arange(len(h)), np.arange(1, len(nodes))] = h
    return np.cumsum(cellmass[::-1], axis=0)[::-1]


def grid(m, umax):
    k = np.arange(0, int(np.floor(m*(np.log10(umax) + 3) + 1e-9)) + 1)
    u = 10.0**(-3 + k/m)
    if u[-1] < umax*(1 - 1e-12):
        u = np.append(u, umax)
    return np.r_[0.0, u]


def packet_end(n, p):
    if n == 0:
        return max(1e3, 10**(4/p))
    return max(1e3, (1e4*p/(p - 1))**(1/(p - 1)))


# ---------- the two bounds ----------

def window_error(nodes, W, n, p, Q=None):
    """Upper bound E(W): bias with the cellwise running maximum, plus the exact noise norm."""
    bias = exact_bias(nodes, W, n, p)
    if Q is None:
        Q = window_form(nodes, n)
    noise = float(np.sqrt(max(W @ Q @ W, 0.0)))
    return bias + noise, bias, noise


def exact_bias(nodes, W, n, p):
    """Exact int_0^inf R(U) p U^(-p-1) dU for piecewise-linear W, R the running maximum of |target - W|."""
    target = np.ones_like(nodes) if n == 0 else nodes.copy()
    e = target - W
    if abs(e[0]) > 1e-12 or abs(e[1]) > 1e-12:
        return np.inf
    def mass(a, b):          # int_a^b p u^(-p-1) du
        return a**-p - b**-p
    def lin(a, b, al, be):   # int_a^b (al + be u) p u^(-p-1) du
        if abs(1 - p) < 1e-12:
            return al*(a**-p - b**-p) + be*p*np.log(b/a)
        return al*(a**-p - b**-p) + be*p*(b**(1 - p) - a**(1 - p))/(1 - p)
    R = 0.0
    total = 0.0
    for i in range(1, len(nodes) - 1):
        a, b = nodes[i], nodes[i + 1]
        be = (e[i + 1] - e[i])/(b - a)
        al = e[i] - be*a
        R = max(R, abs(e[i]))
        # R(u) = max(R, |al + be u|) on [a, b]; split where |al + be u| crosses R
        cuts = [a, b]
        if be != 0:
            for level in (R, -R):
                u0 = (level - al)/be
                if a < u0 < b:
                    cuts.append(u0)
        cuts = sorted(cuts)
        for x0, x1 in zip(cuts[:-1], cuts[1:]):
            mid = (x0 + x1)/2
            val = al + be*mid
            if abs(val) > R:
                sg = 1.0 if val > 0 else -1.0
                total += sg*lin(x0, x1, al, be)
            else:
                total += R*mass(x0, x1)
        R = max(R, abs(e[i + 1]))
    end = nodes[-1]
    if n == 0:
        total += max(R, 1.0)*end**-p
    else:
        r = max(R, end)
        total += r*(end**-p - r**-p) + p/(p - 1)*r**(1 - p)
    return total


def check_packet(nodes, a, n, p, P):
    """Exact tail check on 50 points per cell; returns (norm, worst tail ratio)."""
    norm = float(np.sqrt(max(a @ P @ a, 0.0)))
    tau_nodes = np.r_[tail_rows(nodes) @ a, 0.0]  # tau at every node; zero at the last
    worst = 0.0
    for i in range(len(nodes) - 1):
        x0, x1, c0, c1 = nodes[i], nodes[i + 1], a[i], a[i + 1]
        U = np.linspace(x0, x1, 51)[1:] if i == 0 else np.linspace(x0, x1, 51)
        cu = c0 + (c1 - c0)*(U - x0)/(x1 - x0)
        tau = tau_nodes[i + 1] + (x1 - U)*(cu + c1)  # 2 * trapezoid of a linear piece
        worst = max(worst, float(np.max(tau*U**p)))
    return norm, worst


def tail_at(nodes, U):
    """Rows giving tau(U) = 2 int_U^inf c du for nonnegative piecewise-linear c, at arbitrary U > 0."""
    full = np.vstack([tail_rows(nodes), np.zeros(len(nodes))])  # tau at every node; zero at the last
    rows = np.zeros((len(U), len(nodes)))
    for r, x in enumerate(U):
        i = min(np.searchsorted(nodes, x, side="right") - 1, len(nodes) - 2)
        x0, x1 = nodes[i], nodes[i + 1]
        t = (x - x0)/(x1 - x0)
        rows[r] = full[i + 1]
        rows[r, i] += (x1 - x)*(1 - t)        # (x1 - x)(c(x) + c(x1)), c linear on the cell
        rows[r, i + 1] += (x1 - x)*(1 + t)
    return rows


def finish_packet(nodes, a, n, p, P):
    """Scale so that max(norm, worst tail ratio) = 1 exactly: an admissible packet."""
    norm, worst = check_packet(nodes, np.abs(a), n, p, P)
    norm = float(np.sqrt(max(a @ P @ a, 0.0)))
    s = max(norm, worst)
    return a/s, norm, worst


def solve_lower(n, p, nodes, warm=None, signed=False, log=print, label=""):
    """Maximize L_n over piecewise-linear packets; tails imposed at nodes and midpoints, then the
    exact check on 50 points per cell and a final rescaling make the packet admissible."""
    P = packet_form(nodes, n)
    free = np.arange(len(nodes) - 1) if n == 0 else np.arange(1, len(nodes) - 1)
    scale = np.ones(len(free))
    big = nodes[free] > 1
    scale[big] = nodes[free][big]**-(p + 1)
    lo_, hi_ = nodes[:-1], nodes[1:]
    pts = np.unique(np.r_[nodes[1:-1], lo_ + 0.25*(hi_ - lo_), lo_ + 0.5*(hi_ - lo_), lo_ + 0.75*(hi_ - lo_)])
    pts = pts[pts > 0]
    A = tail_at(nodes, pts)[:, free]*scale*(pts**p)[:, None]   # tau(U) U^p <= 1
    Pf = P[np.ix_(free, free)]*np.outer(scale, scale)
    lrow = target_row(nodes, n)[free]*scale
    k = len(free)
    if warm is not None:
        x0 = np.maximum(warm[free], 0)/scale
        viol = max(float(np.max(A @ x0)), float(np.sqrt(max(x0 @ Pf @ x0, 0))), 1e-300)
        x0 = 0.98*x0/viol
    else:
        x0 = np.full(k, 1e-3)
    if signed:
        def split(z):
            return z[:k] - z[k:], z[:k] + z[k:]
        cons = [dict(type="ineq", fun=lambda z: 1 - A @ split(z)[1], jac=lambda z: -np.hstack([A, A])),
                dict(type="ineq", fun=lambda z: 1 - split(z)[0] @ Pf @ split(z)[0],
                     jac=lambda z: np.hstack([-2*Pf @ split(z)[0], 2*Pf @ split(z)[0]]))]
        fun = lambda z: (-(lrow @ split(z)[0]), -np.hstack([lrow, -lrow]))
        z0 = np.r_[x0, np.zeros(k)]
        bnds = [(0, None)]*(2*k)
    else:
        cons = [dict(type="ineq", fun=lambda x: 1 - A @ x, jac=lambda x: -A),
                dict(type="ineq", fun=lambda x: 1 - x @ Pf @ x, jac=lambda x: -2*Pf @ x)]
        fun = lambda x: (-(lrow @ x), -lrow)
        z0 = x0
        bnds = [(0, None)]*k
    t0 = time.time()
    res = minimize(fun, z0, jac=True, method="SLSQP", bounds=bnds, constraints=cons,
                   options=dict(maxiter=4000, ftol=1e-14))
    x = res.x[:k] - res.x[k:] if signed else res.x
    a = np.zeros(len(nodes))
    a[free] = x*scale
    if not signed:
        a = np.maximum(a, 0.0)
    a, norm, worst = finish_packet(nodes, a, n, p, P)
    value = float(target_row(nodes, n) @ a)
    log(f"   lower n={n} p={p:g} {label}{' signed' if signed else ''}: {value:.6f}  ({len(nodes)} nodes;"
        f" before rescaling: norm {norm:.9f}, worst tail ratio {worst:.9f}; {res.nit} iterations,"
        f" {res.message}, {time.time()-t0:.0f}s)")
    return dict(value=value, nodes=nodes, a=a, status=str(res.message), nit=int(res.nit))


def two_box(nodes, r, U):
    W = np.where(nodes <= U, 1.0, np.where(nodes <= r*U, -1/(r - 1), 0.0))
    return W


def solve_upper(n, p, nodes, starts, log=print, label="", lo_cut=0.05, hi_cut=200.0):
    """Minimize the window bound over piecewise-linear W, which equals the target on [0, lo_cut] and
    vanishes beyond hi_cut. Every candidate (starts and solver results) is scored by the exact E(W)."""
    Q = window_form(nodes, n)
    N = len(nodes)
    target = np.ones(N) if n == 0 else nodes.copy()
    fixed = {j: target[j] for j in range(N) if nodes[j] <= lo_cut}
    fixed.update({j: 0.0 for j in range(N) if nodes[j] >= hi_cut})
    free = np.array([j for j in range(N) if j not in fixed])
    base = np.zeros(N)
    for j, v in fixed.items():
        base[j] = v
    kW = len(free)
    ncell = N - 1
    h = np.diff(nodes)
    mrow = np.zeros(N)
    mrow[:-1] += h/2
    mrow[1:] += h/2
    rscale = np.ones(ncell - 1) if n == 0 else np.maximum(1.0, nodes[2:])
    mass = nodes[1:-1]**-p - nodes[2:]**-p
    end = nodes[-1]

    def complete(W):
        W = W.copy()
        for j, v in fixed.items():
            W[j] = v
        if n == 0:  # restore the zero mean on the compensation lobe only, never on the plateau
            lobe = free[W[free] < 0]
            if len(lobe) == 0:
                lobe = free[nodes[free] > nodes[free][len(free)//2]]
            W[lobe] -= (mrow @ W)/mrow[lobe].sum()
        return W

    def unpack(z):
        W = base.copy()
        W[free] = z[:kW]
        return W, z[kW:]*rscale

    def beyond(r):
        if n == 0:
            return r*end**-p, end**-p
        rr = max(r, end)
        val = rr*(end**-p - rr**-p) + p/(p - 1)*rr**(1 - p)
        return val, (end**-p - rr**-p if r >= end else 0.0)

    def fun(z):
        W, R = unpack(z)
        nz = np.sqrt(max(W @ Q @ W, 1e-300))
        b_end, d_end = beyond(R[-1])
        gR = mass.copy()
        gR[-1] += d_end
        return mass @ R + b_end + nz, np.r_[((Q @ W)/nz)[free], gR*rscale]

    rows, rhs = [], []
    pos = {j: i for i, j in enumerate(free)}
    for c in range(1, ncell):
        for node in (c, c + 1):
            for sgn in (1.0, -1.0):
                row = np.zeros(kW + ncell - 1)
                row[kW + c - 1] = rscale[c - 1]
                if node in fixed:
                    const = -sgn*(target[node] - fixed[node])
                else:
                    const = -sgn*target[node]
                    row[pos[node]] = sgn
                rows.append(row)
                rhs.append(const)
    for c in range(2, ncell):
        row = np.zeros(kW + ncell - 1)
        row[kW + c - 1] = rscale[c - 1]
        row[kW + c - 2] = -rscale[c - 2]
        rows.append(row)
        rhs.append(0.0)
    G, g0 = np.array(rows), np.array(rhs)
    cons = [dict(type="ineq", fun=lambda z: G @ z + g0, jac=lambda z: G)]
    if n == 0:
        mfree, mconst = mrow[free], mrow @ base
        cons.append(dict(type="eq", fun=lambda z: np.array([mfree @ z[:kW] + mconst]),
                         jac=lambda z: np.r_[mfree, np.zeros(ncell - 1)][None, :]))

    best = None
    t0 = time.time()
    for name, W0 in starts:
        W0 = complete(W0)
        e = np.abs(target - W0)
        R0 = np.maximum.accumulate(np.maximum(e[:-1], e[1:]))[1:]
        z0 = np.r_[W0[free], R0/rscale + 1e-9]
        cands = [(f"{name} (start)", W0)]
        try:
            res = minimize(fun, z0, jac=True, method="SLSQP", constraints=cons,
                           options=dict(maxiter=3000, ftol=1e-14))
            cands.append((f"{name} -> SLSQP {res.nit} it, {res.message}", complete(unpack(res.x)[0])))
        except Exception as exc:  # a failed solve leaves the start as the candidate
            log(f"   SLSQP failed from {name}: {exc!r}")
        for cname, W in cands:
            E, bias, noise = window_error(nodes, W, n, p, Q)
            if best is None or E < best[0]:
                best = (E, bias, noise, W, cname)
    E, bias, noise, W, cname = best
    log(f"   upper n={n} p={p:g} {label}: {E:.6f}  (bias {bias:.6f}, noise {noise:.6f}; best from {cname};"
        f" {len(nodes)} nodes, {time.time()-t0:.0f}s)")
    return dict(value=float(E), bias=float(bias), noise=float(noise), nodes=nodes, W=W, source=cname)


def start_jumps(n, p):
    """Jump radii of the analytic controls (known before the study), inserted as window nodes."""
    if n == 0:
        out = []
        for r in (2.0, RSTAR[p]):
            U = (p*(r/(r - 1))/np.sqrt(K2r(r)))**(1/(p + 1))
            out += [U, r*U]
        return out
    return [(p*np.pi/2)**(1/(p + 1))]


def window_grid(m, n, p):
    extra = []
    for U in start_jumps(n, p):
        extra += [U*(1 - 1e-4), U*(1 + 1e-4)]
    return np.unique(np.r_[grid(m, WINDOW_END), extra])


def window_starts(n, p, nodes, prev=None):
    starts = []
    if n == 0:
        for r in (2.0, RSTAR[p]):
            U = (p*(r/(r - 1))/np.sqrt(K2r(r)))**(1/(p + 1))
            starts.append((f"two-box r={r:.4g}", two_box(nodes, r, U*(1 - 1e-4)/(1 - 1e-4))))
    else:
        U = (p*np.pi/2)**(1/(p + 1))
        starts.append(("plain odd window", np.where(nodes <= U*(1 - 5e-5), nodes, 0.0)))
    if prev is not None:
        starts.append(("coarser solution", np.interp(nodes, prev["nodes"], prev["W"])))
    return starts


def K2r(r):
    return 2*r/(np.pi**2*(r - 1)**2)*((r + 1)**2*np.log(r + 1) - (r - 1)**2*np.log(r - 1) - 2*r*np.log(4*r))


RSTAR = {0.5: 14.9684, 1.0: 7.73594, 2.0: 4.55127, 3.0: 3.57098}


def refine_packet_nodes(nodes, a, n, p, K=200):
    """Registered grid at 48 per decade up to 30 support radii, plus K nodes clustered quadratically
    at the free edge of the packet from both sides (additional resolution, not registered)."""
    big = np.nonzero(a > 1e-9*np.max(a))[0]
    ue = nodes[big[-1] + 1] if big[-1] + 1 < len(nodes) else nodes[-1]
    base = grid(48, min(packet_end(n, p), 30*ue))
    t = (np.arange(K + 1)/K)**2
    edge = np.r_[ue*(1 - 0.5*t), ue*(1 + 0.3*t)]
    return np.unique(np.r_[base, edge]), ue


def refine_window_nodes(nodes, W, n, K=120):
    target = np.ones_like(nodes) if n == 0 else nodes
    dev = np.nonzero(np.abs(target - W) > 1e-6)[0]
    up = nodes[dev[0]] if len(dev) else 1.0
    t = (np.arange(K + 1)/K)**2
    edge = np.r_[up*(1 - 0.4*t), up*(1 + 0.6*t)]
    return np.unique(np.r_[grid(48, WINDOW_END), edge]), up


# ---------- gates ----------

def transform_norm(nodes, vals, parity, weight, cut=200.0):
    """Direct frequency evaluation, independent of the kernel identities.

    For piecewise-linear v vanishing at the last node, hat v = -(2/w^2) A(w) with
    A = sum_k ds_k cos(w x_k) (even) or i sum_k ds_k sin(w x_k) (odd), ds_k the slope jumps.
    Quadrature on [0, cut] in double precision; beyond cut the 1/w^3 (packet) tail is integrated
    exactly with the cosine integral and the 1/w^5 (window) tail by its mean value."""
    from scipy.integrate import quad
    from scipy.special import sici
    x = np.asarray(nodes, float)
    s = np.diff(vals)/np.diff(x)
    ds = np.r_[s[0], np.diff(s), -s[-1]]  # jumps at x_0 = 0, interior nodes, and the last node
    if parity == "odd":
        ds = ds.copy()
        ds[0] = 0.0                       # sin(0) = 0; the even extension of v' has no jump at 0
    def amp2(w):
        if parity == "even":
            A = np.sum(ds*np.cos(w*x))
        else:
            A = np.sum(ds*np.sin(w*x))
        return A*A
    if weight == "packet":
        f = lambda w: 4*amp2(w)/w**3
    else:
        f = lambda w: 4*amp2(w)/w**5/np.pi**2
    def direct_hat(w):  # cellwise closed form, accurate at small w
        tot = 0.0
        for x0, x1, v0, v1 in zip(x[:-1], x[1:], vals[:-1], vals[1:]):
            sl = (v1 - v0)/(x1 - x0)
            if parity == "even":
                F = lambda t: (v0 + sl*(t - x0))*np.sin(w*t)/w + sl*np.cos(w*t)/w**2
            else:
                F = lambda t: -(v0 + sl*(t - x0))*np.cos(w*t)/w + sl*np.sin(w*t)/w**2
            tot += F(x1) - F(x0)
        return 2*tot
    from math import factorial
    def moment(k):  # int_0^inf u^k v du for the piecewise-linear v, exactly
        tot = 0.0
        for x0, x1, v0, v1 in zip(x[:-1], x[1:], vals[:-1], vals[1:]):
            sl = (v1 - v0)/(x1 - x0)
            # v = (v0 - sl x0) + sl u on the cell
            tot += (v0 - sl*x0)*(x1**(k + 1) - x0**(k + 1))/(k + 1) + sl*(x1**(k + 2) - x0**(k + 2))/(k + 2)
        return tot
    ks = range(0, 24, 2) if parity == "even" else range(1, 25, 2)
    mom = {k: 2*moment(k) for k in ks}
    def series_hat(w):  # |hat v| from the moment series: even sum (-1)^(k/2) w^k M_k/k!, odd likewise
        if parity == "even":
            return sum((-1)**(k//2)*w**k*mom[k]/factorial(k) for k in ks)
        return sum((-1)**((k - 1)//2)*w**k*mom[k]/factorial(k) for k in ks)
    def small(w, hatf):
        h = hatf(w)
        return w*h*h if weight == "packet" else h*h/w/np.pi**2
    head = quad(lambda w: small(w, series_hat), 0, 0.01, epsabs=0, epsrel=1e-13, limit=500)[0]
    head += quad(lambda w: small(w, direct_hat), 0.01, 1.0, epsabs=0, epsrel=1e-13, limit=500)[0]
    for lo in np.arange(1.0, cut, 0.5):
        head += quad(f, lo, lo + 0.5, epsabs=0, epsrel=1e-13, limit=500)[0]
    # tail: A^2 = 1/2 sum_jk ds_j ds_k [cos((x_j - x_k) w) +- cos((x_j + x_k) w)]
    sign = 1.0 if parity == "even" else -1.0
    tail = 0.0
    for j in range(len(x)):
        for k in range(len(x)):
            for a, c in ((x[j] - x[k], 1.0), (x[j] + x[k], sign)):
                a = abs(a)
                coef = 0.5*ds[j]*ds[k]*c
                if weight == "packet":
                    if a == 0:
                        t3 = 1/(2*cut**2)
                    else:
                        ci = sici(a*cut)[1]
                        t3 = np.cos(a*cut)/(2*cut**2) - a*np.sin(a*cut)/(2*cut) + a*a/2*ci
                    tail += 4*coef*t3
                elif a == 0:
                    tail += 4*coef/(4*cut**4)/np.pi**2
    return float(head + tail)


def run_gates(out, log):
    gates = {}
    log("G1: quadratic forms against direct frequency quadrature")
    nodes = np.array([0, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2, 3.3, 3.4, 9.0, 30.0])
    c_even = np.array([1.0, 0.98, 0.95, 0.9, 0.8, 0.6, 0.35, 0.2, 0.19, 0.17, 0.03, 0.0])
    c_odd = np.array([0.0, 0.1, 0.18, 0.3, 0.45, 0.6, 0.5, 0.3, 0.28, 0.25, 0.05, 0.0])
    w_odd = np.array([0.0, 0.05, 0.1, 0.2, 0.4, 0.8, 1.2, 0.9, 0.8, 0.7, 0.1, 0.0])
    w_even = np.array([1.0, 1.0, 1.0, 1.0, 1.0, 0.7, -0.2, -0.5, -0.5, -0.45, -0.1, 0.0])
    h = np.diff(nodes)
    mrow = np.zeros(len(nodes))
    mrow[:-1] += h/2
    mrow[1:] += h/2
    sel = np.array([0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0], float)
    w_even = w_even - sel*(mrow @ w_even)/(mrow @ sel)
    rel = []
    for name, vals, n, kind in (("even packet", c_even, 0, "packet"), ("odd packet", c_odd, 1, "packet"),
                                ("even window", w_even, 0, "window"), ("odd window", w_odd, 1, "window")):
        form = packet_form(nodes, n) if kind == "packet" else window_form(nodes, n)
        q = float(vals @ form @ vals)
        d = transform_norm(nodes, vals, "even" if n == 0 else "odd", kind)
        rel.append(abs(q - d)/abs(d))
        log(f"   {name}: form {q:.14f}  quadrature {d:.14f}  relative {rel[-1]:.2e}")
    gates["G1"] = dict(max_relative=max(rel), passed=bool(max(rel) <= 1e-8))

    log("G2: two-box r = 2 with ramps of width 1e-4 at p = 1")
    d = 1e-4
    nodes = np.array([0, 1e-3, 1 - d/2, 1 + d/2, 2 - d/2, 2 + d/2])
    W = np.array([1, 1, 1, -1, -1, 0.0])
    E, bias, noise = window_error(nodes, W, 0, 1.0)
    K = np.sqrt(36*np.log(3) - 48*np.log(2))/np.pi
    log(f"   E {E:.8f} (2 + K = {2 + K:.8f}); bias {bias:.8f}; noise {noise:.8f} (K = {K:.8f})")
    gates["G2"] = dict(E=E, bias=bias, noise=noise, passed=bool(abs(E - 2 - K) <= 2e-3 and abs(bias - 2) <= 1e-3
                                                              and abs(noise - K) <= 1e-3))

    def semicircle(nodes, p):
        T = 2**(1/(2*(p + 1)))
        a = np.where(nodes < T, T**-p/T*2/np.pi*np.sqrt(np.clip(1 - (nodes/T)**2, 0, None)), 0.0)
        P = packet_form(nodes, 0)
        norm, worst = check_packet(nodes, a, 0, p, P)
        a = a/max(norm, worst)
        value = float(target_row(nodes, 0) @ a)
        return dict(value=value, control=LOWER0[p], relative=abs(value/LOWER0[p] - 1), norm=norm, tail=worst,
                    nodes=len(nodes))

    log("G3 as registered: semicircle interpolated on the fine grid")
    g3 = {}
    for p in P0:
        g3[p] = semicircle(grid(24, packet_end(0, p)), p)
        log(f"   p = {p}: value {g3[p]['value']:.6f} vs control {LOWER0[p]:.6f} (relative {g3[p]['relative']:.2e};"
            f" raw norm {g3[p]['norm']:.6f}, worst tail ratio {g3[p]['tail']:.6f})")
    log("G3 fix: the same fine grid plus 400 nodes clustered quadratically at the square-root edge u = T")
    g3e = {}
    for p in P0:
        T = 2**(1/(2*(p + 1)))
        base = grid(24, packet_end(0, p))
        edge = T*(1 - (np.arange(0, 401)/400)**2)
        nodes = np.unique(np.r_[base, edge, T])
        g3e[p] = semicircle(nodes, p)
        log(f"   p = {p}: value {g3e[p]['value']:.6f} vs control {LOWER0[p]:.6f} (relative {g3e[p]['relative']:.2e};"
            f" raw norm {g3e[p]['norm']:.6f}, {len(nodes)} nodes)")
    gates["G3_registered"] = dict(cells={str(k): v for k, v in g3.items()},
                                  passed=bool(all(v["relative"] <= 0.01 for v in g3.values())))
    gates["G3"] = dict(cells={str(k): v for k, v in g3e.items()}, note="edge-resolved discretization",
                       passed=bool(all(v["relative"] <= 0.01 for v in g3e.values())))
    (out/"gates.json").write_text(json.dumps(gates, indent=2))
    log("gates: " + ", ".join(f"{k} {'PASS' if v['passed'] else 'FAIL'}" for k, v in gates.items()))
    return gates


def env():
    return dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                os=platform.system(), machine=platform.machine())


def main():
    mode, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    logf = (out/f"{mode}.txt").open("a", encoding="utf-8")

    def log(s):
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()
    log(f"== {mode} {json.dumps(env())}")
    if mode == "gates":
        run_gates(out, log)
    elif mode == "solve":
        rows = []
        for n, plist in ((0, P0), (1, P1)):
            for p in plist:
                prev_lo = prev_up = None
                for m in MESH:
                    tag = f"n{n}_p{p:g}_{m if m == 'refined' else 'm' + str(m)}"
                    try:
                        if m == "refined":
                            pn, ue = refine_packet_nodes(prev_lo["nodes"], prev_lo["a"], n, p)
                            wn, up = refine_window_nodes(prev_up["nodes"], prev_up["W"], n)
                            log(f"   refined grids: packet edge near u = {ue:.4g}, window plateau end near u = {up:.4g}")
                        else:
                            pn, wn = grid(m, packet_end(n, p)), window_grid(m, n, p)
                        warm = None if prev_lo is None else np.interp(pn, prev_lo["nodes"], prev_lo["a"])
                        lo = solve_lower(n, p, pn, warm=warm, log=log, label=str(m))
                        up = solve_upper(n, p, wn, window_starts(n, p, wn, prev_up), log=log, label=str(m))
                    except Exception as exc:
                        log(f"   FAILED {tag}: {exc!r}")
                        continue
                    prev_lo, prev_up = lo, up
                    rows.append(dict(n=n, p=p, mesh=str(m), lower=lo["value"], upper=up["value"],
                                     bias=up["bias"], noise=up["noise"],
                                     gap=(up["value"] - lo["value"])/up["value"],
                                     lower_status=lo["status"], upper_source=up["source"]))
                    np.savetxt(out/f"packet_{tag}.csv", np.c_[lo["nodes"], lo["a"]], delimiter=",",
                               header="u,c", comments="", fmt="%.17g")
                    np.savetxt(out/f"window_{tag}.csv", np.c_[up["nodes"], up["W"]], delimiter=",",
                               header="u,W", comments="", fmt="%.17g")
                    pts = np.unique(np.r_[lo["nodes"][1:-1], (lo["nodes"][:-1] + lo["nodes"][1:])/2])
                    tau = (tail_at(lo["nodes"], pts) @ lo["a"])*pts**p
                    np.savetxt(out/f"tail_{tag}.csv", np.c_[pts, tau], delimiter=",",
                               header="U,tau(U)*U^p", comments="", fmt="%.17g")
                    log(f"   bracket {tag}: [{lo['value']:.6f}, {up['value']:.6f}] gap {rows[-1]['gap']:.4f}")
                    (out/"constants.json").write_text(json.dumps(dict(rows=rows, env=env()), indent=2))
        signed = solve_lower(1, 2.0, grid(12, packet_end(1, 2.0)), signed=True, log=log, label="12")
        plain = solve_lower(1, 2.0, grid(12, packet_end(1, 2.0)), log=log, label="12")
        (out/"constants.json").write_text(json.dumps(dict(rows=rows, signed_n1_p2_m12=signed["value"],
                                                          nonneg_n1_p2_m12=plain["value"], env=env()), indent=2))


if __name__ == "__main__":
    main()
