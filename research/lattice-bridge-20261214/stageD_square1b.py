"""Stage D, square 1b: the relaxed background on level 1
(registration: docs/research/lattice-stageD-square1b-registration-2026-12-15.md).

Gate 1. The K-fixed space at the restricted midpoint (K = 2I x 2I with the mirror at s = 1/2) is certified
one-dimensional by orbit and stabilizer. Along its M1-unit generator x the curve U(t) = exp(t x) U0 stays in the fixed set
(proof in the registration), and a unique root of f'(t) = d/dt S(U(t)) is bracketed with every error bounded: the
background is enclosed in interval arithmetic, the invariant direction's own error is carried, and |f'''| has a global
bound. By symmetric criticality the root is a full critical point.
Gate 2. The doublet is certified at the relaxed point and at the control with the same code: counts by bordered inertia,
parities by parity-resolved counts, enclosures by endpoint counts, and the overlap angle with every term computed.
Gate 3. The changes in centre and split are scored against the registered thresholds.
Floating-point model as in stageD_square1_supplement.py (IEEE 754 basic operations; library routines checked a posteriori
where a residual exists, otherwise assumed accurate to 64 ulp).
usage: python research/lattice-bridge-20261214/stageD_square1b.py OUT.json LEVEL [S]
       (S defaults to 0.5; S = 0.35 on level 0 is the registered development test of the root bracket, without the mirror)
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp
from mpmath import iv
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageD_square1 as D                  # noqa: E402
import stageD_square1_supplement as SUP     # noqa: E402
import stageB_measure as SB                 # noqa: E402
import lattice as SQ3                       # noqa: E402

UR = D.UR
gam = D.gam
nb = D.norm2_bound
TAU_C, TAU_D = 0.0055, 0.00074
GRID = [10.0 ** (-k / 4) for k in range(8, 52)]
iv.dps = 50


# ------------------------------------------------------------------ inputs: exact points, weights, backgrounds
def weight_devs(C, pts):
    hull = ConvexHull(C.P)
    tets = [tuple(sorted(int(v) for v in s)) for s in hull.simplices]
    lab_e, lab_t = D.orbits(C, "e"), D.orbits(C, "t")
    d1 = d2 = 0.0
    for o in np.unique(lab_e):
        mem = np.where(lab_e == o)[0]; e = C.edges[mem[0]]
        st = D.stars_iv(pts, [t for t in tets if e[0] in t and e[1] in t], e, None)["star1"]
        d1 = max(d1, float(np.abs(C.star1[mem] - D.mid(st)).max()) + D.rad(st))
    for o in np.unique(lab_t):
        mem = np.where(lab_t == o)[0]; f = C.tris[mem[0]]
        st = D.stars_iv(pts, [t for t in tets if set(f) <= set(t)], None, f)["star2"]
        d2 = max(d2, float(np.abs(C.star2[mem] - D.mid(st)).max()) + D.rad(st))
    return d1, d2


def u0_intervals(C, pts):
    """The restricted midpoint U0 = (1 + h)/|1 + h|, h = x^-1 y, per link as 2x2 complex intervals [(re, im), ...]."""
    out = []
    for (x, y) in C.edges:
        px, py = pts[x], pts[y]
        a0, b0, c0, d0 = px[0], -px[1], -px[2], -px[3]
        a1, b1, c1, d1 = py
        h = [a0 * a1 - b0 * b1 - c0 * c1 - d0 * d1, a0 * b1 + b0 * a1 + c0 * d1 - d0 * c1,
             a0 * c1 - b0 * d1 + c0 * a1 + d0 * b1, a0 * d1 + b0 * c1 - c0 * b1 + d0 * a1]
        q = [h[0] + 1, h[1], h[2], h[3]]
        n_ = iv.sqrt(sum(t * t for t in q))
        q = [t / n_ for t in q]
        out.append([[(q[0], q[1]), (q[2], q[3])], [(-q[2], q[3]), (q[0], -q[1])]])
    return out


def curve_intervals(U0iv, x, dx, t_lo, t_hi):
    """U(t) = expx(t x_e) U0_e for every t in [t_lo, t_hi] and every x within dx of the double x (each component)."""
    T = iv.mpf([t_lo, t_hi])
    one = iv.mpf(1); R01 = iv.mpf([0, 1])
    out = []
    for e, U0 in enumerate(U0iv):
        a = [T * iv.mpf([float(x[3 * e + i]) - dx, float(x[3 * e + i]) + dx]) for i in range(3)]
        n2 = a[0] * a[0] + a[1] * a[1] + a[2] * a[2]
        assert n2.b < 4
        c = one - n2 / 8 + R01 * n2 * n2 / 384                          # cos(n/2): alternating Taylor enclosure
        sn = (one - n2 / 24 + R01 * n2 * n2 / 1920) / 2                # sin(n/2)/n
        # expx(a) = c I - i sn (a . sigma) = [[c - i sn a3, -sn a2 - i sn a1], [sn a2 - i sn a1, c + i sn a3]]
        E = [[(c, -sn * a[2]), (-sn * a[1], -sn * a[0])], [(sn * a[1], -sn * a[0]), (c, sn * a[2])]]
        P = [[None, None], [None, None]]
        for r_ in range(2):
            for c_ in range(2):
                re = E[r_][0][0] * U0[0][c_][0] - E[r_][0][1] * U0[0][c_][1] + E[r_][1][0] * U0[1][c_][0] - E[r_][1][1] * U0[1][c_][1]
                im = E[r_][0][0] * U0[0][c_][1] + E[r_][0][1] * U0[0][c_][0] + E[r_][1][0] * U0[1][c_][1] + E[r_][1][1] * U0[1][c_][0]
                P[r_][c_] = (re, im)
        out.append(P)
    return out


def dev_from_intervals(U, Uiv):
    dev = 0.0
    for e, P in enumerate(Uiv):
        for r_ in range(2):
            for c_ in range(2):
                re, im = P[r_][c_]; z = U[e, r_, c_]
                dev = max(dev, abs(z.real - D.mid(re)) + D.rad(re) + abs(z.imag - D.mid(im)) + D.rad(im))
    return dev


def curve_background(C, bg0, x, t):
    E = np.array([SQ3.expx(t * x[3 * e:3 * e + 3]) for e in range(C.nE)])
    U = np.einsum("eab,ebc->eac", E, bg0["U"])
    return dict(U=U, adU=SB.ad_batch(U), th=bg0["th"], u=bg0["u"])


# ------------------------------------------------------------------ rigorous operator errors
def slots_of(C):
    tri = np.array(C.tris)
    out = []
    for (a, b) in ((0, 1), (1, 2), (2, 0)):
        ia, ib = tri[:, a], tri[:, b]
        lo_, hi_ = np.minimum(ia, ib), np.maximum(ia, ib)
        out.append(np.array([C.eid[(int(p), int(q))] for p, q in zip(lo_, hi_)]))
    return out


def weight_pattern(C, wt):
    """Same sparsity as the Hessian; each triangle adds wt to every entry it touches."""
    sl = slots_of(C)
    rows, cols, vals = [], [], []
    for k in range(3):
        for i in range(3):
            rows.append(3 * sl[k] + i); cols.append(3 * sl[k] + i); vals.append(wt)
    for (k, l) in ((0, 1), (0, 2), (1, 2)):
        for i in range(3):
            for j in range(3):
                rows.append(3 * sl[k] + i); cols.append(3 * sl[l] + j); vals.append(wt)
                rows.append(3 * sl[l] + j); cols.append(3 * sl[k] + i); vals.append(wt)
    n = 3 * C.nE
    return sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))


def hess_error(C, bg, dev_U, dev_s2):
    """||H_computed - H_exact||_2: assembly rounding (componentwise), the background (per entry: each triangle moves each
    of its entries by at most 1.5 w_t dev_U), the weights (4 dev_s2 per triangle, times the unit-weight magnitude)."""
    Habs = D.hessian_abs(C, bg, np.abs(C.w)); H1 = D.hessian_abs(C, bg, np.ones_like(C.w))
    Pw = weight_pattern(C, C.w + 4 * dev_s2)
    E = gam(64) * Habs + (1.5 * dev_U * (1 + 1e-10)) * Pw + (4 * dev_s2) * H1
    return nb(E) + gam(4) * nb(Habs), Habs, H1


def gauge_error(C, dev_U):
    """||G_computed - G_exact||_2 from the entrywise bound on the Ad(U) blocks (4 dev_U + rounding per entry)."""
    eps = 4 * dev_U + 2 * gam(20)
    E_ = np.array(C.edges)
    r = (3 * np.arange(C.nE)[:, None, None] + np.arange(3)[None, :, None]).repeat(3, axis=2).ravel()
    c = (3 * E_[:, 1][:, None, None] + np.arange(3)[None, None, :]).repeat(3, axis=1).ravel()
    M = sp.csr_matrix((np.full(r.size, eps), (r, c)), shape=(3 * C.nE, 3 * C.n))
    return nb(M), eps


def rep_errors(dev_U, dev_P):
    eps_ad = 4 * dev_U + 2 * gam(20)                                    # per entry of Ad(U_e)
    eps_A = 4 * dev_P + 2 * gam(20)                                     # per entry of Ad(a), a in 2I (exact points)
    eps_B = 9 * (2 * eps_ad + eps_A + 2 * gam(3))                       # spectral, one group element's link block
    eps_Bs = 9 * (eps_A + gam(3))                                       # site blocks (no background)
    eps_M = 9 * (eps_A + eps_ad + gam(3))                               # mirror's link blocks
    return eps_ad, eps_A, eps_B, eps_Bs, eps_M


def proj_error(C, rho, eps_B):
    d = C.dims[rho]
    sabs = float(sum(abs(C.irr[rho][C.cls[k]]) for k in range(120)))
    side = (d / 120.0) * sabs * (eps_B + 3 * gam(3) + gam(121) + UR)
    return 2 * side + side * side


# ------------------------------------------------------------------ gate 1 (a): the fixed space, by orbit and stabilizer
def mirror_links(C, bg):
    inv = np.array([C.idx[SB.key(M.conj().T)] for M in C.Vm])
    src = np.empty(C.nE, int); blk = np.empty((C.nE, 3, 3))
    for e, (a, b) in enumerate(C.edges):
        ai, bi = int(inv[a]), int(inv[b])
        A_ = SQ3.ad(C.Vm[a]).T
        if ai < bi:
            f = C.eid[(ai, bi)]; B = A_
        else:
            f = C.eid[(bi, ai)]; B = A_ @ (-bg["adU"][f].T)
        src[e] = f; blk[e] = B
    assert np.all(src[src] == np.arange(C.nE))
    return src, blk                                                     # (M X)_e = blk[e] X[src[e]]


def gamma_blocks_to(C, bg, e_from, e_to):
    """All (a, b) in 2I x 2I whose action carries link e_from to link e_to, with their 3x3 blocks."""
    adU, I3 = bg["adU"], np.eye(3)
    eL, sL, eR, sR = C.emap["L"], C.esgn["L"], C.emap["R"], C.esgn["R"]
    out = []
    e1 = eR[:, e_from]
    for b in range(120):
        BR = ((-adU[e1[b]]) if sR[b, e_from] < 0 else I3) @ C.adA[b]
        for a in np.where(eL[:, e1[b]] == e_to)[0]:
            BL = (-adU[e_to]) if sL[a, e1[b]] < 0 else I3
            out.append(BL @ BR)
    return out


def fixed_dims(C, bg, use_mirror, eps_B, eps_M):
    lab = D.orbits(C, "e")
    reps = [int(np.where(lab == o)[0][0]) for o in np.unique(lab)]
    src, blk = mirror_links(C, bg) if use_mirror else (None, None)
    rows = []
    dimG, trM, errG, errM = 0, 0.0, 0.0, 0.0
    for e in reps:
        st = gamma_blocks_to(C, bg, e, e)
        P = np.mean(st, axis=0)
        tr = float(np.trace(P)); k = int(round(tr))
        err = math.sqrt(3) * eps_B + 3 * gam(len(st) + 2)
        assert abs(tr - k) + err < 0.25, (e, tr)
        idem = float(np.abs(P @ P - P).max())
        row = dict(link=e, orbit_size=int((lab == lab[e]).sum()), stabilizer=len(st), fixed_dim=k, trace=tr,
                   idempotence=idem)
        dimG += k; errG += err
        if use_mirror:
            m = int(src[e])
            back = gamma_blocks_to(C, bg, m, e)
            if back:
                Bp = back[0] @ blk[m]
                tm = float(np.trace(Bp @ P))
                row.update(mirror_same_orbit=True, mirror_trace=tm)
                trM += tm; errM += math.sqrt(3) * (2 * eps_B + eps_M + 3 * gam(3)) * 3 + 3 * gam(6)
            else:
                row.update(mirror_same_orbit=False, mirror_trace=0.0)
        rows.append(row)
    out = dict(orbits=rows, dim_gamma=dimG, err_gamma=errG)
    if use_mirror:
        km = int(round(trM))
        assert abs(trM - km) + errM < 0.25, trM
        assert (dimG + km) % 2 == 0
        out.update(mirror_trace=trM, mirror_trace_int=km, err_mirror=errM, dim_K=(dimG + km) // 2)
    else:
        out.update(dim_K=dimG)
    return out


def k_project(C, bg, Y, Mir):
    Z = C.apply_proj("L", "1", C.apply_proj("R", "1", Y[:, None], bg["adU"]), bg["adU"]).ravel()
    return Z if Mir is None else 0.5 * (Z + Mir @ Z)


def gradient_abs(C, bg):
    U = bg["U"]
    tri = np.array(C.tris)
    slots, V0, D1 = [], [], []
    for (a, b) in ((0, 1), (1, 2), (2, 0)):
        ia, ib = tri[:, a], tri[:, b]
        fwd = ia < ib
        lo_, hi_ = np.where(fwd, ia, ib), np.where(fwd, ib, ia)
        e = np.array([C.eid[(int(p), int(q))] for p, q in zip(lo_, hi_)])
        slots.append(e)
        Us = np.abs(U[e]); Ud = np.transpose(Us, (0, 2, 1))
        V0.append(np.where(fwd[:, None, None], Us, Ud))
        D1.append(np.stack([np.where(fwd[:, None, None], np.einsum("ab,tbc->tac", np.abs(SB.TAU[i]), Us),
                                     np.einsum("tab,bc->tac", Ud, np.abs(SB.TAU[i]))) for i in range(3)], 1))
    tr = [np.einsum("tiab,tbc,tca->ti", D1[0], V0[1], V0[2]), np.einsum("tab,tibc,tca->ti", V0[0], D1[1], V0[2]),
          np.einsum("tab,tbc,tica->ti", V0[0], V0[1], D1[2])]
    g = np.zeros(3 * C.nE)
    for k in range(3):
        idx = (3 * slots[k][:, None] + np.arange(3)[None, :]).ravel()
        np.add.at(g, idx, ((np.abs(C.w)[:, None] / 2) * tr[k]).ravel())
    return g


def link_sums(C, w):
    sl = slots_of(C)
    We = np.zeros(C.nE); Ne = np.zeros(C.nE)
    for k in range(3):
        np.add.at(We, sl[k], w); np.add.at(Ne, sl[k], 1.0)
    return We, Ne


def f1_bound(C, bg, x, dx, dev_U, dev_s2):
    """f'(t) at the computed background and its distance to the exact f'(t) (exact background, exact x)."""
    g = SUP.gradient(C, bg)
    fp = float(g @ x)
    We, Ne = link_sums(C, C.w + 4 * dev_s2)
    err_g = gam(40) * gradient_abs(C, bg) + np.repeat(3 * dev_U * We + 2 * dev_s2 * Ne, 3)
    err = (float(err_g @ (np.abs(x) + dx)) + (float(np.linalg.norm(g)) + float(np.linalg.norm(err_g))) * dx
           + gam(len(x) + 2) * float(np.abs(g) @ np.abs(x)))
    return fp, err * 1.01


def f2_bound(C, bg, x, dx, dev_U, dev_s2):
    H = C.hessian(bg)
    dH, _, _ = hess_error(C, bg, dev_U, dev_s2)
    Hx = H @ x
    fpp = float(x @ Hx)
    xn = float(np.linalg.norm(x)); Hn = nb(abs(H))
    err = (xn ** 2 * dH + 2 * (float(np.linalg.norm(Hx)) + dH * xn) * dx + (Hn + dH) * dx ** 2
           + gam(len(x) + 50) * float(np.abs(x) @ (abs(H) @ np.abs(x))))
    return fpp, err * 1.01, H, dH


def gate1(C, bg0, level, s, use_mirror, U0iv, dev_U0, dev_P, dev_s1, dev_s2, log):
    _, _, eps_B, _, eps_M = rep_errors(dev_U0, dev_P)
    dims = fixed_dims(C, bg0, use_mirror, eps_B, eps_M)
    log(f"gate 1a: Gamma-invariant link fields {dims['dim_gamma']} (orbits: "
        + ", ".join(f"{r['orbit_size']}x stab {r['stabilizer']} -> {r['fixed_dim']}" for r in dims["orbits"]) + ")"
        + (f"; mirror trace {dims['mirror_trace']:+.12f} -> K-invariant {dims['dim_K']}" if use_mirror else f"; K = Gamma: {dims['dim_K']}"))
    out = dict(dims=dims)
    if dims["dim_K"] == 0:
        log("gate 1: the fixed space is a point; the control is critical by symmetric criticality (t* = 0)")
        out.update(critical_by_symmetry=True, t_tilde=0.0, r=0.0, dev_U_relaxed=dev_U0)
        return out, bg0, None
    if dims["dim_K"] != 1:
        out.update(stop=f"fixed space has dimension {dims['dim_K']}, not 1")
        return out, None, None
    M1 = C.M1
    Mir = D.mirror_matrix(C, bg0) if use_mirror else None
    rng = np.random.default_rng(23)
    y = k_project(C, bg0, k_project(C, bg0, rng.standard_normal(3 * C.nE), Mir), Mir)
    x = y / math.sqrt(float(y @ (M1 * y)))
    if float(SUP.gradient(C, bg0) @ x) > 0:
        x = -x
    # how far x is from an exactly K-invariant, exactly M1-normalised x*
    dP1 = proj_error(C, "1", eps_B)
    dPK = dP1 + (0.5 * eps_M if use_mirror else 0.0)
    xn = float(np.linalg.norm(x))
    eps1 = float(np.linalg.norm(x - k_project(C, bg0, x, Mir))) + dPK * xn
    nu = math.sqrt(float(M1.max()) + dev_s1) * eps1 + dev_s1 * xn ** 2 + 8 * UR
    dx = (eps1 + (xn + eps1) * nu / (1 - nu)) * 1.01
    # Newton in double precision
    t = 0.0; hist = []
    for it in range(40):
        b = curve_background(C, bg0, x, t)
        fp = float(SUP.gradient(C, b) @ x)
        fpp = float(x @ (C.hessian(b) @ x))
        hist.append((t, fp, fpp))
        step = -fp / fpp
        t += step
        if abs(step) <= 1e-14 * max(1.0, abs(t)):
            break
    tt = t
    log(f"gate 1c: f'(0) = {hist[0][1]:+.6e}, f''(0) = {hist[0][2]:.6e}; Newton -> t~ = {tt:+.15e} in {len(hist)} steps; "
        f"|x - P_K x| + |dP_K| |x| <= {eps1:.1e}, dx <= {dx:.1e}")
    # the background at t~, enclosed; f' and f'' there with rigorous errors
    bt = curve_background(C, bg0, x, tt)
    if U0iv is not None:
        dev_t = dev_from_intervals(bt["U"], curve_intervals(U0iv, x, dx, tt, tt))
    else:
        dev_t = dev_U0 + abs(tt) * dx / 2 * math.sqrt(2) + 64 * UR * 4  # development test only (no intervals at s != 1/2)
    fp, efp = f1_bound(C, bt, x, dx, dev_t, dev_s2)
    fpp, efpp, Ht, dHt = f2_bound(C, bt, x, dx, dev_t, dev_s2)
    xe = np.linalg.norm(x.reshape(-1, 3), axis=1) + dx
    sl = slots_of(C)
    L3 = float(np.sum((C.w + 4 * dev_s2) * ((xe[sl[0]] + xe[sl[1]] + xe[sl[2]]) / 2) ** 3)) * (1 + gam(len(C.w) + 8))
    sgn = 1.0 if fpp > 0 else -1.0

    def lower_on(J):
        """A lower bound on |f''| over J: one expansion about t~ if it suffices, else a grid of pieces on J."""
        low1 = abs(fpp) - efpp - L3 * max(tt - J[0], J[1] - tt)
        if low1 > 0:
            return low1, 1
        pieces = int(math.ceil(L3 * (J[1] - J[0]) / (0.5 * abs(fpp)))) + 1
        h = (J[1] - J[0]) / pieces
        lows = []
        for i in range(pieces):
            tc = J[0] + (i + 0.5) * h
            bc = curve_background(C, bg0, x, tc)
            dev_c = (dev_from_intervals(bc["U"], curve_intervals(U0iv, x, dx, tc, tc)) if U0iv is not None
                     else dev_U0 + abs(tc) * dx / 2 * math.sqrt(2) + 64 * UR * 4)
            fc, ec, _, _ = f2_bound(C, bc, x, dx, dev_c, dev_s2)
            if fc * sgn <= 0:
                return -1.0, pieces
            lows.append(abs(fc) - ec - L3 * h / 2)
        return min(lows), pieces

    # the bracket must lie inside J; widen J's margin r0 until it holds (J always contains 0 and t~)
    r0 = 1e-9 * max(1.0, abs(tt))
    for _ in range(8):
        J = [min(0.0, tt) - r0, max(0.0, tt) + r0]
        low, pieces = lower_on(J)
        r = 2 * (abs(fp) + efp) / low if low > 0 else float("nan")
        if not (low > 0) or r <= r0:
            break
        r0 = 2 * r
    certified_sign = low > 0
    ok = bool(certified_sign and r <= r0)
    log(f"gate 1c: f'(t~) = {fp:+.3e} +- {efp:.1e}; f''(t~) = {fpp:.9e} +- {efpp:.1e}; L3 = {L3:.3e}; |f''| >= {low:.6e} on "
        f"J = [{J[0]:+.3e}, {J[1]:+.3e}] ({pieces} piece{'s' if pieces > 1 else ''}); bracket t* in t~ +- {r:.2e}; certified {ok}")
    dev_rel = dev_t + math.sqrt(2) * r * float(xe.max()) / 2 if ok else float("nan")
    out.update(critical_by_symmetry=False, x_dx=dx, x_eps1=eps1, newton=hist, t_tilde=tt, fprime=fp, fprime_err=efp,
               fsecond=fpp, fsecond_err=efpp, L3=L3, J=J, pieces=pieces, fsecond_low=low, r=r, r0=r0, bracket_certified=ok,
               dev_U_at_t=dev_t, dev_U_relaxed=dev_rel, sign_fsecond=sgn)
    if level == 0 and not use_mirror:                                   # development test: the root must be s = 1/2
        xs = np.array([SQ3.coords(bg0["th"][e] * bg0["u"][e]) for e in range(C.nE)]).ravel()
        kap = float(x @ xs) / float(xs @ xs)
        col = float(np.linalg.norm(x - kap * xs))
        s_br = sorted([s + kap * (tt - r), s + kap * (tt + r)])
        out.update(dev_test=dict(x_along_ds=kap, off_ds=col, s_bracket=s_br, contains_half=bool(s_br[0] <= 0.5 <= s_br[1])))
        log(f"development test: x is d/ds times {kap:+.6e} (off by {col:.1e}); s* in [{s_br[0]:.15f}, {s_br[1]:.15f}]; "
            f"contains 1/2: {s_br[0] <= 0.5 <= s_br[1]}")
    return out, (bt if ok else None), x


# ------------------------------------------------------------------ gate 2: the doublet at a background
def site_mirror(C):
    inv = np.array([C.idx[SB.key(M.conj().T)] for M in C.Vm])
    rows, cols, vals = [], [], []
    for a in range(C.n):
        A_ = SQ3.ad(C.Vm[a]).T
        for i in range(3):
            for j in range(3):
                rows.append(3 * a + i); cols.append(3 * int(inv[a]) + j); vals.append(A_[i, j])
    return sp.csr_matrix((vals, (rows, cols)), shape=(3 * C.n, 3 * C.n))


def certify(C, bg, dev_U, dev_P, dev_s1, dev_s2, level, log, tag):
    content = (json.load(open(HERE / "lattice_content.json")) if level == 0 else json.load(open(HERE / "stageB_complex.json"))["content"])
    mL, mG = content["link"]["3x3"], content["gauge"].get("3x3", 0)
    H = C.hessian(bg); G = C.gauge_map(bg); M1 = C.M1
    dH, Habs, H1 = hess_error(C, bg, dev_U, dev_s2)
    dG, _ = gauge_error(C, dev_U)
    dM = dev_s1
    _, _, eps_B, eps_Bs, eps_M = rep_errors(dev_U, dev_P)
    dP3 = proj_error(C, "3", eps_B); dP3s = proj_error(C, "3", eps_Bs)
    Hn = nb(abs(H)); Gn = nb(abs(G))
    sq1 = dict(dH=nb((gam(64) + 3 * 2 * 2 * 1e-15 * 4) * Habs + (4 * dev_s2) * H1) + gam(4) * nb(Habs),
               dG=(8 * 1e-15 + gam(16)) * math.sqrt(6) + gam(4), dP=2 * 9 * (8 * 1e-15 + gam(32)) + 2 * gam(240))
    rng = np.random.default_rng(7)
    m = 9 * mL
    X = rng.standard_normal((3 * C.nE, m + 6))
    Uq_, svb, _ = np.linalg.svd(C.apply_proj("L", "3", C.apply_proj("R", "3", X, bg["adU"]), bg["adU"]), full_matrices=False)
    assert svb[m - 1] > 1e-6 * svb[0] and svb[m] < 1e-8 * svb[0]
    V = Uq_[:, :m]
    rV = float(np.linalg.norm(V - C.apply_proj("L", "3", C.apply_proj("R", "3", V, bg["adU"]), bg["adU"]), 2))
    dV = rV + 2 * dP3
    gm = 9 * mG
    Xs = rng.standard_normal((3 * C.n, gm + 6))
    Us_, _, _ = np.linalg.svd(D.site_proj(C, "L", "3", D.site_proj(C, "R", "3", Xs)), full_matrices=False)
    Wb = Us_[:, :gm]
    rW = float(np.linalg.norm(Wb - D.site_proj(C, "L", "3", D.site_proj(C, "R", "3", Wb)), 2))
    dW = rW + 2 * dP3s
    MV = M1[:, None] * V
    A, gA = D.chunked_tdot(V, H @ V); Bm, gB = D.chunked_tdot(V, MV); Cr, gC = D.chunked_tdot(Wb, G.T @ MV)
    A = 0.5 * (A + A.T); Bm = 0.5 * (Bm + Bm.T)
    absV = np.abs(V)
    AbsA, _ = D.chunked_tdot(absV, abs(H) @ absV)
    AbsB, _ = D.chunked_tdot(absV, M1[:, None] * absV)
    AbsC, _ = D.chunked_tdot(np.abs(Wb), abs(G.T) @ (M1[:, None] * absV))
    Hex = Hn + dH
    tA = dict(reduced_product_rounding=(gA + gam(48)) * nb(AbsA) * 1.01, operator=dH, block_basis=2.0 * Hex * (math.sqrt(2) * dV) * 1.01)
    tB = dict(reduced_product_rounding=gB * nb(AbsB) * 1.01, operator=dM, block_basis=2.0 * float(M1.max() + dM) * (math.sqrt(2) * dV) * 1.01)
    tC = dict(reduced_product_rounding=gC * nb(AbsC) * 1.01, operator=(dG * float(M1.max()) + Gn * dM),
              block_basis=2.0 * (Gn + dG) * float(M1.max() + dM) * math.sqrt(2) * (dV + dW) * 1.01)
    eA, eB, eC = sum(tA.values()), sum(tB.values()), sum(tC.values())
    sC = np.linalg.svd(Cr, compute_uv=False)
    assert sC[-1] > 10 * eC
    _, _, VtA = np.linalg.svd(Cr, full_matrices=True)
    Z = VtA[gm:].T
    lam, Uv = sla.eigh(Z.T @ A @ Z, Z.T @ Bm @ Z)
    P = dict(H=H, G=G, M1=M1, V=V, Wb=Wb, A=A, Bm=Bm, Cr=Cr, Z=Z, lam=lam, Uv=Uv, gm=gm, eA=eA, eB=eB, eC=eC,
             dH=dH, dG=dG, dM=dM, dV=dV, dW=dW, Hn=Hn, Gn=Gn, Hex=Hex, sC=sC)
    rho = [float(lam[0:9].mean()), float(lam[9:18].mean())]
    mid = 0.5 * (rho[0] + rho[1])
    log(f"[{tag}] dev_U {dev_U:.2e}; ||dH|| {dH:.2e} (square 1's formula {sq1['dH']:.2e}); ||dG|| {dG:.2e} (square 1's {sq1['dG']:.2e}); "
        f"dP {dP3:.2e} (square 1's {sq1['dP']:.2e}); dV {dV:.1e}; eA {eA:.2e}, eB {eB:.1e}, eC {eC:.1e}; lines {rho[0]:.12f}, {rho[1]:.12f}")
    counts = [SUP.count_detail(P, sg) for sg in (6.0, 40.0, 79.0, mid)]
    log(f"[{tag}] counts: " + "; ".join(f"{c['sigma']:.6f} -> {c['count']} ({'ok' if c['certified'] else 'NOT certified'}, "
                                        f"min|eig| {c['min_abs_eig']:.1e} vs {c['radius']:.1e})" for c in counts))
    encl = []
    for (r, below, above) in ((rho[0], 0, 9), (rho[1], 9, 18)):
        best = None
        for eta in GRID:
            cl, ch = SUP.count_detail(P, r - eta), SUP.count_detail(P, r + eta)
            if cl["certified"] and ch["certified"] and cl["count"] == below and ch["count"] == above:
                best = eta
        encl.append(dict(rho=r, eta=best, interval=[r - best, r + best] if best else None))
    ok_encl = all(e_["interval"] for e_ in encl)
    if ok_encl:
        l1, l2 = encl[0]["interval"], encl[1]["interval"]
        cen = [0.5 * (l1[0] + l2[0]) - 6.0, 0.5 * (l1[1] + l2[1]) - 6.0]
        spl = [l2[0] - l1[1], l2[1] - l1[0]]
        log(f"[{tag}] enclosures: eta {encl[0]['eta']:.2e}, {encl[1]['eta']:.2e}; c in [{cen[0]:.10f}, {cen[1]:.10f}], "
            f"d in [{spl[0]:.10f}, {spl[1]:.10f}]")
    else:
        cen = spl = None
        log(f"[{tag}] enclosures NOT certified")
    # parities by parity-resolved counts
    Mir = D.mirror_matrix(C, bg); MirS = site_mirror(C)
    Mb = V.T @ (Mir @ V); Mb = 0.5 * (Mb + Mb.T)
    Ws = Wb.T @ (MirS @ Wb); Ws = 0.5 * (Ws + Ws.T)
    mw, mq = np.linalg.eigh(Mb); sw, sq_ = np.linalg.eigh(Ws)
    rb = float(np.linalg.norm(Mb @ mq - mq * mw, 2)); rs = float(np.linalg.norm(Ws @ sq_ - sq_ * sw, 2))
    errMb = 0.5 * (eps_M + 2 * math.sqrt(2) * dV) * 2 + gam(len(V) + 4) * nb(np.abs(V).T @ (abs(Mir) @ np.abs(V)))
    errWs = 0.5 * (9 * (4 * dev_P + 2 * gam(20) + gam(3)) + 2 * math.sqrt(2) * dW) * 2 + gam(3 * C.n + 4) * nb(np.abs(Wb).T @ (abs(MirS) @ np.abs(Wb)))
    s_par = (float(np.abs(np.abs(mw) - 1).max()) + rb + errMb) / 1.9
    s_parW = (float(np.abs(np.abs(sw) - 1).max()) + rs + errWs) / 1.9
    nA = nb(np.abs(A)); nB = nb(np.abs(Bm)); nC = nb(np.abs(Cr))
    par = {}
    for sgn, name in ((1, "even"), (-1, "odd")):
        Q = mq[:, (mw > 0) if sgn > 0 else (mw < 0)]; R = sq_[:, (sw > 0) if sgn > 0 else (sw < 0)]
        As, Bs, Cs = Q.T @ A @ Q, Q.T @ Bm @ Q, R.T @ Cr @ Q
        As = 0.5 * (As + As.T); Bs = 0.5 * (Bs + Bs.T)
        rq = gam(2 * len(A) + 4)
        eAs = eA + 2 * math.sqrt(2) * (nA + eA) * s_par + rq * nb(np.abs(Q).T @ np.abs(A) @ np.abs(Q))
        eBs = eB + 2 * math.sqrt(2) * (nB + eB) * s_par + rq * nb(np.abs(Q).T @ np.abs(Bm) @ np.abs(Q))
        eCs = eC + math.sqrt(2) * (nC + eC) * (s_par + s_parW) + rq * nb(np.abs(R).T @ np.abs(Cr) @ np.abs(Q))
        Ps = dict(A=As, Bm=Bs, Cr=Cs, gm=R.shape[1], eA=eAs, eB=eBs, eC=eCs)
        sCs = np.linalg.svd(Cs, compute_uv=False)
        assert sCs[-1] > 10 * eCs
        cm, c40 = SUP.count_detail(Ps, mid), SUP.count_detail(Ps, 40.0)
        par[name] = dict(dim=Q.shape[1], gauge_dim=R.shape[1], count_mid=cm["count"], count_mid_certified=cm["certified"],
                         count_40=c40["count"], count_40_certified=c40["certified"], radius_mid=cm["radius"],
                         min_abs_eig_mid=cm["min_abs_eig"])
    ev, od = par["even"], par["odd"]
    lower = upper = None
    if ev["count_mid_certified"] and od["count_mid_certified"] and ev["count_mid"] + od["count_mid"] == 9:
        lower = {6: +1, 3: -1}.get(ev["count_mid"])                     # a +1 line puts 6 dims in the even part, a -1 line 3
    if (lower is not None and ev["count_40_certified"] and od["count_40_certified"]
            and ev["count_40"] + od["count_40"] == 18):
        upper = {6: +1, 3: -1}.get(ev["count_40"] - ev["count_mid"])
    opp = bool(lower is not None and upper is not None and lower == -upper)
    mg_ctrl = float(abs(Mir @ G - G @ MirS).max())                     # the two mirrors intertwine the gauge map
    log(f"[{tag}] parities: even part {ev['dim']} dims (gauge {ev['gauge_dim']}), counts below mid / 40: {ev['count_mid']} / "
        f"{ev['count_40']}; odd part {par['odd']['dim']} dims: {par['odd']['count_mid']} / {par['odd']['count_40']}; "
        f"lower {lower}, upper {upper}; opposite certified {opp} (mirror split errors {s_par:.1e}, {s_parW:.1e}; "
        f"|M G - G M_site| {mg_ctrl:.1e})")
    ang = SUP.angle(C, bg, P, [e_["interval"] for e_ in encl], log) if ok_encl else None
    return dict(tag=tag, dev_U=dev_U, dH=dH, dG=dG, dP3=dP3, dV=dV, dW=dW, square1_constants=sq1, eA_terms=tA, eB_terms=tB,
                eC_terms=tC, eA=eA, eB=eB, eC=eC, lines=rho, counts=counts, enclosures=encl, centre_error=cen, split=spl,
                parity=dict(sectors=par, lower=lower, upper=upper, opposite=opp, s_par=s_par, s_parW=s_parW, mirror_gauge_control=mg_ctrl),
                angle=None if ang is None else {k: v for k, v in ang.items() if k != "image_error"},
                image_error=None if ang is None else ang["image_error"])


def checks(R):
    c = R["counts"]
    b_ok = all(x["certified"] for x in c[:3]) and [x["count"] for x in c[:3]] == [0, 18, 18]
    a_ok = R["parity"]["opposite"] and R["parity"]["lower"] == 1
    c_ok = R["angle"] is not None and R["angle"]["bound"] <= 0.02
    return dict(parities=bool(a_ok), counts=bool(b_ok), overlap=bool(c_ok), enclosed=R["centre_error"] is not None)


def main(out, level, s):
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)   # noqa: E731
    C = SB.Complex(level)
    bg0 = C.background(s)
    use_mirror = abs(s - 0.5) < 1e-12
    log(f"level {level}: {C.n} points, {C.nE} links; s = {s}; mirror {'in K' if use_mirror else 'not a symmetry here'}")
    pts, dev_P = D.exact_points(C)
    dev_s1, dev_s2 = weight_devs(C, pts)
    if use_mirror:
        U0iv = u0_intervals(C, pts)
        dev_U0 = dev_from_intervals(bg0["U"], U0iv)
    else:
        U0iv, dev_U0 = None, 64 * UR * 4                               # development test only (no intervals at s != 1/2)
    log(f"inputs: points {dev_P:.1e}, *1 {dev_s1:.1e}, *2 {dev_s2:.1e}, U0 {dev_U0:.1e}")
    g1, bt, x = gate1(C, bg0, level, s, use_mirror, U0iv, dev_U0, dev_P, dev_s1, dev_s2, log)
    res = dict(level=level, s=s, inputs=dict(points=dev_P, star1=dev_s1, star2=dev_s2, U0=dev_U0), gate1=g1)
    if "stop" in g1 or (not g1.get("critical_by_symmetry") and not g1.get("bracket_certified")):
        res["verdict"] = "gate 1 failed: " + g1.get("stop", "bracket not certified")
        log(res["verdict"])
    elif not use_mirror:
        res["verdict"] = "development test of gate 1 only"
    else:
        ctrl = certify(C, bg0, dev_U0, dev_P, dev_s1, dev_s2, level, log, "control")
        if g1.get("critical_by_symmetry"):
            relx = ctrl
        else:
            relx = certify(C, bt, g1["dev_U_relaxed"], dev_P, dev_s1, dev_s2, level, log, "relaxed")
        res.update(control=ctrl, relaxed=relx, control_checks=checks(ctrl), relaxed_checks=checks(relx))
        same = all(checks(relx).values())
        if not same:
            res["verdict"] = "gate 2 failed at the relaxed point: not the same doublet; changes not scored"
        else:
            c0, c1, d0, d1 = ctrl["centre_error"], relx["centre_error"], ctrl["split"], relx["split"]
            dc = [c1[0] - c0[1], c1[1] - c0[0]]
            dd = [d1[0] - d0[1], d1[1] - d0[0]]

            def where(iv_, tau):
                if -tau < iv_[0] and iv_[1] < tau:
                    return "below"
                if iv_[0] >= tau or iv_[1] <= -tau:
                    return "beyond"
                return "straddles"
            wc, wd = where(dc, TAU_C), where(dd, TAU_D)
            if wc == "beyond" or wd == "beyond":
                verdict = "relaxed branch: use the relaxed critical branch for the physical comparison"
            elif wc == "below" and wd == "below":
                verdict = "restricted remains a benchmark: both changes certified below their thresholds"
            else:
                verdict = "unresolved"
            res.update(delta_centre=dc, delta_split=dd, delta_centre_vs_threshold=wc, delta_split_vs_threshold=wd, verdict=verdict)
            log(f"gate 3: delta c in [{dc[0]:+.10f}, {dc[1]:+.10f}] ({wc} {TAU_C}); delta d in [{dd[0]:+.10f}, {dd[1]:+.10f}] "
                f"({wd} {TAU_D}) -> {verdict}")
    res["seconds"] = time.time() - t0
    json.dump(res, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0.5)
