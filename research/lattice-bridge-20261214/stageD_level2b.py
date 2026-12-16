"""Stage D, level 2b: relaxing the background on level 2
(registration: docs/research/lattice-stageD-level2b-registration-2026-12-15.md).

Gate 1, the count: the mirror-even, Gamma-invariant link fields and gauge (site) fields, by orbit and stabilizer; the rank
  of the gauge map between them; n = n_link - rank, the directions that can move.
Gate 2, one nearby stationary point: in the gauge-fixed chart U(t) = exp(sum t_i x_i) U0 (x_i an M1-orthonormal basis of the
  mirror-even invariant link fields M1-orthogonal to the gauge image), Newton for F(t) = dS/dt (a saddle, not a minimum), then
  a contraction certificate in the max norm, with the background enclosed in intervals over the whole box, and a global
  third-derivative bound. Full stationarity: the chart tangents and the gauge directions span the symmetry-fixed tangent
  space at the root (rank certified), so dS vanishes there and, by symmetric criticality, everywhere.
Gate 3, the same pair: stageD_level2.certify at the relaxed background, the bracket carried; changes against the saved
  control and the materiality thresholds.
LEVEL 1 must reproduce square 1b (validation); LEVEL 2 is the registered run.
usage: python research/lattice-bridge-20261214/stageD_level2b.py OUT.json LEVEL
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import mpmath
from mpmath.libmp import to_str
from mpmath import iv
from flint import acb, acb_mat, arb, ctx

ctx.prec = 128          # Amendment 2: Amendment 1's Arb steps ran at the default 53 bits (rigorous, coarse)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageD_square1 as D                  # noqa: E402
import stageD_square1b as Q                 # noqa: E402
import stageD_square1_supplement as SUP     # noqa: E402
import stageD_level2 as L2                  # noqa: E402
import stageB_measure as SB                 # noqa: E402
import level2_complex as LC                 # noqa: E402
import lattice as SQ3                       # noqa: E402

S = 0.5
UR = D.UR
gam = D.gam
nb = D.norm2_bound
TAU_C, TAU_D = 9.75e-4, 1.77e-4
TAU_C_W, TAU_D_W = 1.48e-3, 1.42e-4                  # Amendment 3: V2w, 10% of its own errors
SQ1B_RELAXED = dict(c=(0.0550908042, 0.0550928042), d=(0.0073879654, 0.0073919654))   # square 1b, level 1, relaxed
iv.dps = 50


# ------------------------------------------------------------------ gate 1: the count
def site_orbit_dims(C, eps_A):
    """Gamma-invariant and mirror-even Gamma-invariant gauge (site) fields, by orbit and stabilizer."""
    lab = LC.orbits([C.vmap["L"][k] for k in range(120)] + [C.vmap["R"][k] for k in range(120)], C.n)
    inv = np.array([C.idx[SB.key(M.conj().T)] for M in C.Vm])
    dimG, trM, err, rows = 0, 0.0, 0.0, []
    for o in np.unique(lab):
        x = int(np.where(lab == o)[0][0])
        blocks = []
        x1 = C.vmap["R"][:, x]
        for b in range(120):
            for a in np.where(C.vmap["L"][:, x1[b]] == x)[0]:
                blocks.append(C.adA[b])                                 # left action: identity on values; right: Ad(b)
        P = np.mean(blocks, axis=0)
        tr = float(np.trace(P)); k = int(round(tr))
        e1 = math.sqrt(3) * 9 * (eps_A + gam(3)) + 3 * gam(len(blocks) + 2)
        assert abs(tr - k) + e1 < 0.25, tr
        dimG += k; err += e1
        t_ = int(inv[x])                                                # the mirror sends site x to inv(x)
        Bm = SQ3.ad(C.Vm[t_]).T                                         # (M xi)_t = Ad(t)^T xi_{inv t}
        back = []
        tt = C.vmap["R"][:, t_]
        for b in range(120):
            for a in np.where(C.vmap["L"][:, tt[b]] == x)[0]:
                back.append(C.adA[b])
        tm = float(np.trace(back[0] @ Bm @ P)) if back else 0.0
        trM += tm; err += math.sqrt(3) * 9 * (2 * eps_A + 3 * gam(3))
        rows.append(dict(size=int((lab == o).sum()), stabilizer=len(blocks), fixed=k, mirror_same_orbit=bool(back), mirror_trace=tm))
    km = int(round(trM))
    assert abs(trM - km) + err < 0.25, trM
    return dict(orbits=rows, dim_gamma=dimG, mirror_trace=trM, dim_K=(dimG + km) // 2, err=err)


def link_orbit_dims(C, bg, eps_B, eps_M):
    """As stageD_square1b.fixed_dims (orbit and stabilizer for link fields with the mirror), with vectorised orbits."""
    lab = LC.orbits([C.emap["L"][k] for k in range(120)] + [C.emap["R"][k] for k in range(120)], C.nE)
    src, blk = Q.mirror_links(C, bg)
    dimG, trM, errG, errM, rows = 0, 0.0, 0.0, 0.0, []
    for o in np.unique(lab):
        e = int(np.where(lab == o)[0][0])
        st = Q.gamma_blocks_to(C, bg, e, e)
        P = np.mean(st, axis=0)
        tr = float(np.trace(P)); k = int(round(tr))
        er = math.sqrt(3) * eps_B + 3 * gam(len(st) + 2)
        assert abs(tr - k) + er < 0.25, (e, tr)
        dimG += k; errG += er
        m = int(src[e])
        back = Q.gamma_blocks_to(C, bg, m, e)
        tm = float(np.trace(back[0] @ blk[m] @ P)) if back else 0.0
        trM += tm; errM += math.sqrt(3) * (2 * eps_B + eps_M + 3 * gam(3)) * 3 + 3 * gam(6)
        rows.append(dict(size=int((lab == o).sum()), stabilizer=len(st), fixed=k, mirror_same_orbit=bool(back), mirror_trace=tm))
    km = int(round(trM))
    assert abs(trM - km) + errM < 0.25, trM
    return dict(orbits=rows, dim_gamma=dimG, mirror_trace=trM, dim_K=(dimG + km) // 2, err=errG + errM)


def k_basis_links(C, bg, Mir, n, seed=31):
    rng = np.random.default_rng(seed)
    R = rng.standard_normal((3 * C.nE, n + 12))
    Z = C.apply_proj("L", "1", C.apply_proj("R", "1", R, bg["adU"]), bg["adU"])
    Z = 0.5 * (Z + Mir @ Z)
    U, sv, _ = np.linalg.svd(Z, full_matrices=False)
    return U[:, :n], sv


def k_basis_sites(C, MirS, n, seed=32):
    rng = np.random.default_rng(seed)
    R = rng.standard_normal((3 * C.n, n + 12))
    Z = D.site_proj(C, "L", "1", D.site_proj(C, "R", "1", R))
    Z = 0.5 * (Z + MirS @ Z)
    U, sv, _ = np.linalg.svd(Z, full_matrices=False)
    return U[:, :n], sv


# ------------------------------------------------------------------ Amendment 2: the chart from orbit representatives
def orbit_chart(C, bg, Mir, n_link, M1, eps_B, eps_M, g0):
    """The mirror-even Gamma-invariant link fields, built from one link per orbit: an orthonormal basis V of the
    stabilizer-fixed vectors there, carried to the rest of the orbit by ONE 3x3 block per link (no group average).
    Returns an M1-orthonormal chart basis xs = Z T (Z the mirror-even parts, T a float coefficient matrix) and a
    rigorous per-entry bound on |xs - xs*|, xs* = Z* T an exact mirror-even invariant field with the same T."""
    eL, sL, eR, sR = C.emap["L"], C.esgn["L"], C.emap["R"], C.esgn["R"]
    adU, I3 = bg["adU"], np.eye(3)
    lab = LC.orbits([eL[k] for k in range(120)] + [eR[k] for k in range(120)], C.nE)
    cols, dX = [], 0.0
    for o in np.unique(lab):
        e0 = int(np.where(lab == o)[0][0])
        st = Q.gamma_blocks_to(C, bg, e0, e0)
        P = np.mean(st, axis=0)
        w, W = np.linalg.eigh(0.5 * (P + P.T))
        V = W[:, w > 0.5]
        if V.shape[1] == 0:
            continue
        # |B*_s V - V| for the exact stabilizer blocks: the computed residual, the blocks' error, rounding
        fix = max(float(np.abs(B @ V - V).max()) for B in st) + math.sqrt(3) * eps_B + 3 * gam(3)
        Xo = np.zeros((3 * C.nE, V.shape[1])); seen = np.zeros(C.nE, bool)
        for b_ in range(120):
            e1 = eR[b_, e0]
            BR = ((-adU[e1]) if sR[b_, e0] < 0 else I3) @ C.adA[b_]
            for a_ in range(120):
                e2 = eL[a_, e1]
                if seen[e2]:
                    continue
                BL = (-adU[e2]) if sL[a_, e1] < 0 else I3
                Xo[3 * e2:3 * e2 + 3] = (BL @ BR) @ V
                seen[e2] = True
        assert seen[lab == o].all() and not seen[lab != o].any()
        cols.append(Xo)
        # x*(g e0) = B*_g v*, v* = P*_0 V (|v* - V| <= fix); computed fl(B_g V): block error, transported fix, rounding
        dX = max(dX, math.sqrt(3) * fix + 2 * math.sqrt(3) * eps_B + 9 * gam(3))
    X = np.hstack(cols)
    Z = 0.5 * (X + Mir @ X)
    dZ = 0.5 * (dX + math.sqrt(3) * dX + math.sqrt(3) * eps_M * float(np.abs(X).max())) + 4 * gam(6) * float(np.abs(Z).max())
    _, s, Vt = np.linalg.svd(Z, full_matrices=False)
    assert s[n_link - 1] > 1e-6 * s[0] and (len(s) == n_link or s[n_link] < 1e-8 * s[0])
    T = Vt[:n_link].T / s[:n_link]
    x0 = Z @ T
    G = x0.T @ (M1[:, None] * x0)
    T = T @ np.linalg.inv(np.linalg.cholesky(0.5 * (G + G.T))).T
    if n_link == 1 and float(g0 @ (Z @ T)[:, 0]) > 0:
        T = -T                                                           # as square 1b: S decreases at t = 0
    xs = Z @ T
    dx_entry = float(np.abs(T).sum(0).max()) * dZ + gam(Z.shape[1] + 2) * float((np.abs(Z) @ np.abs(T)).max())
    return xs, dx_entry, dict(orbits_used=len(cols), dX=dX, dZ=dZ, T_colsum=float(np.abs(T).sum(0).max()))


def triangle_weight_balls(C, pts):
    """Amendment 2: w_t = 4 star2(t) as an Arb ball from its orbit's 50-digit interval (constant on Gamma-orbits)."""
    Tr = np.array(C.tris); n = np.int64(C.n)
    tcode = (Tr[:, 0].astype(np.int64) * n + Tr[:, 1]) * n + Tr[:, 2]
    tmaps = []
    for side in ("L", "R"):
        for k in range(120):
            s = np.sort(C.vmap[side][k][Tr], axis=1).astype(np.int64)
            c = (s[:, 0] * n + s[:, 1]) * n + s[:, 2]
            i = np.searchsorted(tcode, c); assert np.all(tcode[i] == c)
            tmaps.append(i)
    lab = LC.orbits(tmaps, C.nT)
    tets = C.tets
    ball = {}
    for o in np.unique(lab):
        f = C.tris[int(np.where(lab == o)[0][0])]
        tt = [tuple(int(v) for v in t_) for t_ in tets[(tets == f[0]).any(1) & (tets == f[1]).any(1) & (tets == f[2]).any(1)]]
        st = D.stars_iv(pts, tt, None, f)["star2"]
        ball[int(o)] = 4 * _ball50(st)
    assert np.allclose(C.w, 4 * C.star2)
    return [ball[int(o)] for o in lab], len(ball)


# ------------------------------------------------------------------ the chart
def expx_batch(X):
    """exp(sum_a X_a tau_a) per link, vectorised (as lattice.expx)."""
    n = np.linalg.norm(X, axis=1)
    c = np.cos(n / 2)
    sn = np.where(n > 1e-300, np.sin(n / 2) / np.where(n > 0, n, 1.0), 0.5)
    E = np.empty((len(X), 2, 2), complex)
    E[:, 0, 0] = c - 1j * sn * X[:, 2]; E[:, 0, 1] = -sn * X[:, 1] - 1j * sn * X[:, 0]
    E[:, 1, 0] = sn * X[:, 1] - 1j * sn * X[:, 0]; E[:, 1, 1] = c + 1j * sn * X[:, 2]
    return E


def chart_background(C, bg0, xs, t):
    X = (xs @ t).reshape(C.nE, 3)
    U = np.einsum("eab,ebc->eac", expx_batch(X), bg0["U"])
    return dict(U=U, adU=SB.ad_batch(U), th=bg0["th"], u=bg0["u"]), X


def dexp(a, b):
    """Left-trivialised derivative of exp on su(2) ([tau_i, tau_j] = eps_ijk tau_k): b + c1 a x b + c2 a x (a x b)."""
    th = np.linalg.norm(a, axis=1)
    small = th < 1e-2
    th2 = th * th
    c1 = np.where(small, 0.5 - th2 / 24 + th2 * th2 / 720, (1 - np.cos(th)) / np.where(small, 1.0, th2))
    c2 = np.where(small, 1 / 6 - th2 / 120 + th2 * th2 / 5040, (th - np.sin(th)) / np.where(small, 1.0, th2 * th))
    ab = np.cross(a, b)
    return b + c1[:, None] * ab + c2[:, None] * np.cross(a, ab)


def tangents(C, xs, X):
    return np.column_stack([dexp(X, xs[:, i].reshape(C.nE, 3)).ravel() for i in range(xs.shape[1])])


def curve_intervals_multi(U0iv, xs, dx, T_lo, T_hi):
    """U(t) = expx(sum_i t_i x_i(e)) U0_e for every t in the box and every x_i within dx (each component); intervals."""
    n = xs.shape[1]
    Ts = [iv.mpf([float(T_lo[i]), float(T_hi[i])]) for i in range(n)]
    one = iv.mpf(1); R01 = iv.mpf([0, 1])
    out = []
    for e, U0 in enumerate(U0iv):
        a = []
        for c in range(3):
            acc = iv.mpf(0)
            for i in range(n):
                v = float(xs[3 * e + c, i])
                acc += Ts[i] * iv.mpf([v - dx, v + dx])
            a.append(acc)
        n2 = a[0] * a[0] + a[1] * a[1] + a[2] * a[2]
        assert n2.b < 4
        cc = one - n2 / 8 + R01 * n2 * n2 / 384
        sn = (one - n2 / 24 + R01 * n2 * n2 / 1920) / 2
        E = [[(cc, -sn * a[2]), (-sn * a[1], -sn * a[0])], [(sn * a[1], -sn * a[0]), (cc, sn * a[2])]]
        P = [[None, None], [None, None]]
        for r_ in range(2):
            for c_ in range(2):
                re = E[r_][0][0] * U0[0][c_][0] - E[r_][0][1] * U0[0][c_][1] + E[r_][1][0] * U0[1][c_][0] - E[r_][1][1] * U0[1][c_][1]
                im = E[r_][0][0] * U0[0][c_][1] + E[r_][0][1] * U0[0][c_][0] + E[r_][1][0] * U0[1][c_][1] + E[r_][1][1] * U0[1][c_][0]
                P[r_][c_] = (re, im)
        out.append(P)
    return out


# ------------------------------------------------------------------ Amendment 1: F(t~) in Arb balls
def _ball50(x):
    """Amendment 2: a 50-digit mpmath interval -> an Arb ball containing it at the full working precision (through
    50-digit endpoint strings; no double in between)."""
    return arb(to_str(x._mpi_[0], 50)).union(arb(to_str(x._mpi_[1], 50)))


def _ball(x):
    """mpmath interval -> arb ball containing it."""
    return arb(D.mid(x), D.rad(x))


def F_ball(C, U_t_iv, xs, dx, tt, dev_s2, log, wb=None):
    """F_i(t~) = sum_e grad S(U*(t~))_e . dexp_{X*_e}(x*_i(e)) as Arb balls, for every x* within dx of x and every
    exact weight; U*(t~) is enclosed by U_t_iv (built from the exact points and x within dx)."""
    t0 = time.time()
    n = xs.shape[1]
    cv = _ball50 if wb is not None else _ball
    Ub = [acb_mat([[acb(cv(P[r][c][0]), cv(P[r][c][1])) for c in range(2)] for r in range(2)]) for P in U_t_iv]
    half = arb(1) / 2
    TAUb = [acb_mat([[acb(0), acb(0, -half)], [acb(0, -half), acb(0)]]),
            acb_mat([[acb(0), acb(-half)], [acb(half), acb(0)]]),
            acb_mat([[acb(0, -half), acb(0)], [acb(0), acb(0, half)]])]
    g = [arb(0)] * (3 * C.nE)
    for ti, f in enumerate(C.tris):
        w = wb[ti] if wb is not None else arb(float(C.w[ti]), 4 * dev_s2 + abs(float(C.w[ti])) * 4 * UR)
        ed, V, Dk = [], [], []
        for (a_, b_) in ((0, 1), (1, 2), (2, 0)):
            x, y = f[a_], f[b_]
            fwd = x < y
            e = C.eid[(x, y) if fwd else (y, x)]
            U = Ub[e]
            Ud = U.transpose().conjugate()
            ed.append(e)
            V.append(U if fwd else Ud)
            Dk.append([(TAUb[i] * U) if fwd else -(Ud * TAUb[i]) for i in range(3)])
        P = [V[1] * V[2], V[2] * V[0], V[0] * V[1]]                    # slot k pairs with the product of the other two
        for k in range(3):
            for i in range(3):
                A, B = Dk[k][i], P[k]
                trv = A[0, 0] * B[0, 0] + A[0, 1] * B[1, 0] + A[1, 0] * B[0, 1] + A[1, 1] * B[1, 1]
                g[3 * ed[k] + i] = g[3 * ed[k] + i] - w * trv.real / 2
    log(f"    gradient at U*(t~) as balls: {time.time() - t0:.0f}s")
    X = xs.reshape(C.nE, 3, n)
    pre = []                                                            # per link: X*, c1, c2 (independent of i)
    ttb = [arb(float(v)) for v in tt]
    for e in range(C.nE):
        a = [sum((ttb[j] * arb(float(X[e, c, j]), dx) for j in range(n)), arb(0)) for c in range(3)]
        th2 = a[0] * a[0] + a[1] * a[1] + a[2] * a[2]
        q = th2.upper()
        assert q < 1
        c1 = half - th2 / 24 + arb(0, float(q * q) / 720)
        c2 = arb(1) / 6 - th2 / 120 + arb(0, float(q * q) / 5040)
        pre.append((a, c1, c2))
    F = []
    for i in range(n):
        acc = arb(0)
        for e in range(C.nE):
            a, c1, c2 = pre[e]
            bv = [arb(float(X[e, c, i]), dx) for c in range(3)]
            ab = [a[1] * bv[2] - a[2] * bv[1], a[2] * bv[0] - a[0] * bv[2], a[0] * bv[1] - a[1] * bv[0]]
            aab = [a[1] * ab[2] - a[2] * ab[1], a[2] * ab[0] - a[0] * ab[2], a[0] * ab[1] - a[1] * ab[0]]
            for c in range(3):
                acc += g[3 * e + c] * (bv[c] + c1 * ab[c] + c2 * aab[c])
        F.append(acc)
    rad = max(float(v.rad()) for v in F)
    log(f"    F(t~) as balls: {time.time() - t0:.0f}s; mid {[float(v.mid()) for v in F][:3]}...")
    return F, rad


# ------------------------------------------------------------------ gates 1 and 2
def gates_1_2(C, pts, dev_P, devs, bg0, U0iv, dev_U0, log):
    dev_s1, dev_s2 = devs[0], devs[1]
    M1 = C.M1
    _, eps_A, eps_B, eps_Bs, eps_M = Q.rep_errors(dev_U0, dev_P)
    out = {}
    # ---- gate 1
    Ld = link_orbit_dims(C, bg0, eps_B, eps_M)
    Sd = site_orbit_dims(C, eps_A)
    n_link, n_gauge = Ld["dim_K"], Sd["dim_K"]
    if n_link == 0:                                                     # the fixed set is a point: critical by symmetry
        out["gate1"] = dict(links=Ld, sites=Sd, n_link=0, n_gauge=n_gauge, rank=0, n=0)
        out["stop"] = "gate 1: no mirror-even invariant link fields; the midpoint is critical by symmetric criticality"
        log(f"gate 1: mirror-even invariant link fields 0 (Gamma-invariant {Ld['dim_gamma']}, mirror trace {Ld['mirror_trace']:+.9f}); "
            f"gauge fields {n_gauge}; n = 0: {out['stop']}")
        return out, None
    Mir = D.mirror_matrix(C, bg0); MirS = Q.site_mirror(C)
    XK, svl = k_basis_links(C, bg0, Mir, n_link)
    assert svl[n_link - 1] > 1e-6 * svl[0] and (len(svl) == n_link or svl[n_link] < 1e-8 * svl[0])
    G = C.gauge_map(bg0)
    dG, _ = Q.gauge_error(C, dev_U0)
    if n_gauge:
        XiK, svs = k_basis_sites(C, MirS, n_gauge)
        assert svs[n_gauge - 1] > 1e-6 * svs[0] and svs[n_gauge] < 1e-8 * svs[0]
        dP1s = Q.proj_error(C, "1", eps_Bs) + 0.5 * 9 * (eps_A + gam(3))
        rXi = float(np.linalg.norm(XiK - 0.5 * (D.site_proj(C, "L", "1", D.site_proj(C, "R", "1", XiK)) + MirS @ D.site_proj(C, "L", "1", D.site_proj(C, "R", "1", XiK))), 2))
        dXi = rXi + 2 * dP1s
        GX = G @ XiK
        sg = np.linalg.svd(GX, compute_uv=False)
        Gn = nb(abs(G))
        rad = dG + Gn * math.sqrt(2) * dXi + gam(3 * C.n) * Gn
        r = int((sg > rad).sum())
        rank_certified = bool(sg.min() > rad)                      # full column rank certified
    else:
        XiK, sg, rad, r, rank_certified, dXi = None, np.array([]), 0.0, 0, True, 0.0
    n = n_link - r
    out["gate1"] = dict(links=Ld, sites=Sd, n_link=n_link, n_gauge=n_gauge, rank=r, rank_certified=rank_certified,
                        gauge_singular_values=[float(v) for v in sg], rank_radius=rad, n=n,
                        link_basis_sv=[float(v) for v in svl[:n_link + 2]])
    log(f"gate 1: mirror-even invariant link fields {n_link} (Gamma-invariant {Ld['dim_gamma']}, mirror trace {Ld['mirror_trace']:+.9f}; "
        f"{len(Ld['orbits'])} orbits); gauge fields {n_gauge} (Gamma-invariant {Sd['dim_gamma']}, mirror trace {Sd['mirror_trace']:+.9f}); "
        f"rank of G on them {r} (singular values {[round(float(v), 6) for v in sg]} vs radius {rad:.1e}; certified {rank_certified}); "
        f"directions that can move: n = {n}")
    if n < 1 or not rank_certified:
        out["stop"] = f"gate 1: n = {n}, rank certified {rank_certified}"
        return out, None
    # ---- the chart: the gauge-fixed part of the fixed space
    if r:
        CK = (G @ XiK).T @ (M1[:, None] * XK)
        _, _, Vt = np.linalg.svd(CK, full_matrices=True)
        xs = XK @ Vt[r:].T
    else:
        xs = XK.copy()
    xs = SUP.m1_orthonormal(xs, M1)
    g0 = SUP.gradient(C, bg0)
    if n == 1 and float(g0 @ xs[:, 0]) > 0:
        xs = -xs                                                        # as square 1b: S decreases at t = 0
    # exact K-invariant directions x*_i = P_K x_i: distance bound
    dP1 = Q.proj_error(C, "1", eps_B) + 0.5 * eps_M
    Pk = lambda Y: 0.5 * (C.apply_proj("L", "1", C.apply_proj("R", "1", Y, bg0["adU"]), bg0["adU"])           # noqa: E731
                          + Mir @ C.apply_proj("L", "1", C.apply_proj("R", "1", Y, bg0["adU"]), bg0["adU"]))
    dx = float(np.linalg.norm(xs - Pk(xs), axis=0).max()) + dP1 * float(np.linalg.norm(xs, axis=0).max())
    dx_entry = dx_col = dx                                              # the projection route: a column 2-norm bound
    if r == 0:
        # Amendment 2: the chart from orbit representatives, with a per-entry bound (no group average)
        xs_o, dx_e, oinfo = orbit_chart(C, bg0, Mir, n_link, M1, eps_B, eps_M, g0)
        sub = float(np.linalg.svd(xs.T @ (M1[:, None] * xs_o), compute_uv=False).min())
        log(f"gate 2 (amendment 2): orbit chart from {oinfo['orbits_used']} orbits: per-entry bound {dx_e:.1e} (column bound "
            f"{dx_e * math.sqrt(3 * C.nE):.1e}) against the projection route's {dx:.1e}; same subspace: smallest cosine {sub:.12f}")
        assert sub > 1 - 1e-9
        xs, dx_entry, dx_col = xs_o, dx_e, dx_e * math.sqrt(3 * C.nE)
        dx = dx_col
    # ---- Newton (a saddle: no minimisation)
    t = np.zeros(n); hist = []
    for it in range(30):
        b, X = chart_background(C, bg0, xs, t)
        g = SUP.gradient(C, b); H = C.hessian(b)
        tau = tangents(C, xs, X)
        F = tau.T @ g; J = tau.T @ (H @ tau); J = 0.5 * (J + J.T)
        hist.append(dict(t_norm=float(np.abs(t).max()), F_norm=float(np.abs(F).max())))
        step = -np.linalg.solve(J, F)
        t = t + step
        if np.abs(step).max() <= 1e-14 * max(1.0, float(np.abs(t).max())):
            break
    tt = t
    ev = np.linalg.eigvalsh(J)
    log(f"gate 2: chart of {n} direction(s); dx {dx_col:.1e} (per entry {dx_entry:.1e}); Newton {len(hist)} steps, |t~|_max {np.abs(tt).max():.6e}; "
        f"DF eigenvalues in [{ev.min():.4f}, {ev.max():.4f}] ({int((ev < 0).sum())} negative)")
    # ---- rigorous F and DF at t~
    b, X = chart_background(C, bg0, xs, tt)
    U_t_iv = curve_intervals_multi(U0iv, xs, dx_entry, tt, tt)
    dev_t = Q.dev_from_intervals(b["U"], U_t_iv)
    g = SUP.gradient(C, b); H = C.hessian(b)
    tau = tangents(C, xs, X)
    F = tau.T @ g
    J = tau.T @ (H @ tau); J = 0.5 * (J + J.T)
    We, Ne = Q.link_sums(C, C.w + 4 * dev_s2)
    err_g = gam(40) * Q.gradient_abs(C, b) + np.repeat(3 * dev_t * We + 2 * dev_s2 * Ne, 3)
    xe = np.linalg.norm(xs.reshape(C.nE, 3, n), axis=1)                 # (E, n): |x_i(e)|
    Xn = np.linalg.norm(X, axis=1)
    tn = np.linalg.norm(tau, axis=0)
    # |tau_i - tau*_i|_2: x vs x* (dexp has norm <= 1 + |X|, and X* - X <= sum|t_i| dx per link), plus rounding
    dtau = dx * (1 + Xn.max() + float(np.abs(tt).sum())) * 1.01 + gam(30) * float(tn.max())
    ag = np.abs(g) + err_g
    nag = float(np.linalg.norm(ag))
    eF = np.array([float(err_g @ np.abs(tau[:, i])) + nag * dtau + gam(len(g) + 2) * float(np.abs(g) @ np.abs(tau[:, i]))
                   for i in range(n)])
    dH, _, _ = Q.hess_error(C, b, dev_t, dev_s2)
    Hn = nb(abs(H))
    agl = np.linalg.norm(ag.reshape(C.nE, 3), axis=1)
    chart = np.array([[float(np.sum(agl * xe[:, i] * xe[:, j] * (0.5 + Xn + Xn ** 2))) for j in range(n)] for i in range(n)])
    eJ = (dH * np.outer(tn, tn) + 2 * (Hn + dH) * np.outer(tn, np.full(n, dtau)) + (Hn + dH) * dtau ** 2 + chart
          + gam(len(g) + 50) * (np.abs(tau).T @ (abs(H) @ np.abs(tau))))
    # the global third-derivative bound along the chart (trilinear norm, Euclidean)
    sl = Q.slots_of(C)
    sop = np.linalg.svd(xs.reshape(C.nE, 3, n), compute_uv=False)[:, 0] * (1 + 1e-12) + math.sqrt(3 * n) * dx_entry   # per-link operator norms
    L3 = float(np.sum((C.w + 4 * dev_s2) * ((sop[sl[0]] + sop[sl[1]] + sop[sl[2]]) / 2) ** 3)) * (1 + gam(len(C.w) + 8))
    # contraction certificate in the max norm
    Y = np.linalg.inv(J)
    nY = float(np.abs(Y).sum(1).max())
    a0_prior = float(np.abs(Y @ F).max()) + nY * float(eF.max()) + gam(n + 2) * float((np.abs(Y) @ np.abs(F)).max())
    # Amendment 1: F(t~) as Arb balls over every triangle, with the background enclosed for every x* within dx
    wb, n_tw = triangle_weight_balls(C, pts) if r == 0 else (None, 0)
    if wb is not None:
        log(f"gate 2 (amendment 2): triangle weights as Arb balls from {n_tw} orbit intervals")
    Fb, Fb_rad = F_ball(C, U_t_iv, xs, dx_entry, tt, dev_s2, log, wb)
    a0 = max(float(abs(sum((arb(float(Y[i, j])) * Fb[j] for j in range(n)), arb(0))).upper()) for i in range(n))
    log(f"gate 2: F(t~) in Arb balls: max radius {Fb_rad:.1e} (the a priori bound was {eF.max():.1e}); |Y F| <= {a0:.2e} "
        f"(a priori route: {a0_prior:.2e})")
    b0 = float(np.abs(np.eye(n) - Y @ J).sum(1).max()) + nY * float(eJ.sum(1).max()) + gam(n + 2) * n
    Lc = nY * n * L3                                                    # ||DF(t) - DF(t~)||_inf <= n L3 ||t - t~||_inf
    disc = (1 - b0) ** 2 - 4 * Lc * a0
    ok = bool(b0 < 1 and disc > 0)
    if ok:
        r_lo = (1 - b0 - math.sqrt(disc)) / (2 * Lc) * (1 + 1e-9) + 1e-300
        r_hi = (1 - b0 + math.sqrt(disc)) / (2 * Lc) * (1 - 1e-9)
    else:
        r_lo = r_hi = float("nan")
    log(f"gate 2: |F(t~)| {np.abs(F).max():.2e} (+- {eF.max():.1e}); |I - Y DF| {b0:.2e}; ||Y|| {nY:.3e}; L3 {L3:.3e}; "
        f"certified: one root in the box of radius {r_lo:.2e}, unique up to {r_hi:.2e} -> {ok}")
    out["gate2"] = dict(n=n, dx=dx, newton=hist, t_tilde=[float(v) for v in tt], F=[float(v) for v in F], eF=[float(v) for v in eF],
                        F_ball_max_radius=Fb_rad, a0_prior=a0_prior,
                        DF_eigs=[float(v) for v in ev], a0=a0, b0=b0, Y_norm=nY, L3=L3, r_root=r_lo, r_unique=r_hi,
                        certified=ok, dev_U_at_t=dev_t)
    if not ok:
        out["stop"] = "gate 2: the contraction certificate failed"
        return out, None
    # ---- full stationarity: chart tangents and gauge directions span the fixed tangent space at the root
    if n_gauge:
        Gb = C.gauge_map(b)
        Mcov = np.hstack([tau, Gb @ XiK])
    else:
        Mcov = tau
    sc = np.linalg.svd(Mcov, compute_uv=False)
    dGt, _ = Q.gauge_error(C, dev_t + r_lo * float(xe.max()) * math.sqrt(n))
    dtau_box = r_lo * math.sqrt(n) * float(xe.sum(1).max()) * float(np.sqrt((xe ** 2).sum())) * (1 + Xn.max())   # t* vs t~
    radc = (dtau * math.sqrt(n) + dtau_box
            + (dGt + nb(abs(C.gauge_map(b))) * math.sqrt(2) * dXi) * (1 if n_gauge else 0) + gam(len(g)) * float(sc[0]))
    cover = bool(len(sc) == n_link and sc.min() > radc)
    log(f"gate 2: chart tangents + gauge directions at the root: rank {len(sc)} of {n_link}, smallest singular value {sc.min():.3e} "
        f"vs radius {radc:.1e} -> they span the fixed tangent space: {cover}")
    out["gate2"].update(coverage_smin=float(sc.min()), coverage_radius=radc, coverage=cover)
    if not cover:
        out["stop"] = "gate 2: coverage not certified"
        return out, None
    # the relaxed background, carried over the whole box
    lo, hi = tt - r_lo, tt + r_lo
    dev_box = Q.dev_from_intervals(b["U"], curve_intervals_multi(U0iv, xs, dx_entry, lo, hi))
    out["gate2"].update(dev_U_relaxed=dev_box, t_box=[[float(a_), float(b_)] for a_, b_ in zip(lo, hi)])
    log(f"gate 2: background over the box carried as {dev_box:.2e} per entry (control {dev_U0:.2e})")
    return out, (b, dev_box)


def main(out, level):
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)   # noqa: E731
    C, pts, dev_P, mL, mG = L2.build(level)
    log(f"level {level}: {C.n} points, {C.nE} links; 3x3 block {mL}/{mG}")
    devs = L2.weight_devs(C, pts)
    bg0 = C.background(S)
    U0iv = Q.u0_intervals(C, pts)
    dev_U0 = Q.dev_from_intervals(bg0["U"], U0iv)
    log(f"inputs: points {dev_P:.1e}, *1 {devs[0]:.1e}, *2 {devs[1]:.1e}, U0 {dev_U0:.1e}")
    R, relaxed = gates_1_2(C, pts, dev_P, devs, bg0, U0iv, dev_U0, log)
    R.update(level=level)
    if relaxed is not None:
        b, dev_box = relaxed
        X = L2.certify(C, pts, dev_P, mL, mG, level, log, bg=b, dev_U=dev_box, devs=devs)
        R["relaxed"] = X
        ident = X["identification"]["all"]
        ctrl = (json.load(open(HERE / ("stageD_level2.json" if level == 2 else "stageD_level2w.json"))) if level in (2, "2w") else None)
        tau_c, tau_d = (TAU_C_W, TAU_D_W) if level == "2w" else (TAU_C, TAU_D)
        if level == 1 and X["centre_error"] is not None:
            c, d = X["centre_error"], X["split"]
            R["validation"] = dict(n=R["gate1"]["n"], t_box=R["gate2"]["t_box"],
                                   contains_square1b_t=bool(R["gate2"]["t_box"][0][0] <= 3.395949060818779e-04 <= R["gate2"]["t_box"][0][1]),
                                   enclosures_intersect_square1b=bool(c[0] <= SQ1B_RELAXED["c"][1] and SQ1B_RELAXED["c"][0] <= c[1]
                                                                     and d[0] <= SQ1B_RELAXED["d"][1] and SQ1B_RELAXED["d"][0] <= d[1]))
            log(f"validation against square 1b: n {R['validation']['n']}; t box {R['validation']['t_box']} contains square 1b's t*: "
                f"{R['validation']['contains_square1b_t']}; relaxed enclosures intersect square 1b's: {R['validation']['enclosures_intersect_square1b']}")
        if ctrl is not None and ident:
            c0, d0 = ctrl["centre_error"], ctrl["split"]
            c1, d1 = X["centre_error"], X["split"]
            dc = [c1[0] - c0[1], c1[1] - c0[0]]; dd = [d1[0] - d0[1], d1[1] - d0[0]]

            def where(iv_, tau):
                if -tau < iv_[0] and iv_[1] < tau:
                    return "below"
                if iv_[0] >= tau or iv_[1] <= -tau:
                    return "beyond"
                return "unresolved"
            wc, wd = where(dc, tau_c), where(dd, tau_d)
            verdict = ("the improvement holds at the lattice's own stationary point, within materiality" if (wc, wd) == ("below", "below")
                       else ("relaxation is material: the physical comparison uses the relaxed branch" if "beyond" in (wc, wd) else "unresolved"))
            rr = dict(c=SQ1B_RELAXED["c"][0] / max(abs(c1[0]), abs(c1[1])), d=SQ1B_RELAXED["d"][0] / d1[1])
            R.update(delta_centre=dc, delta_split=dd, delta_centre_vs_threshold=wc, delta_split_vs_threshold=wd, verdict=verdict,
                     relaxed_to_relaxed_ratios=rr)
            log(f"gate 3: delta c in [{dc[0]:+.3e}, {dc[1]:+.3e}] ({wc} {tau_c}); delta d in [{dd[0]:+.3e}, {dd[1]:+.3e}] ({wd} {tau_d}) -> {verdict}; "
                f"relaxed-to-relaxed: level-1 lower / level-2 upper = {rr['c']:.3f} (|c|), {rr['d']:.3f} (d)")
        elif ctrl is not None:
            R["verdict"] = "gate 3: the pair was not re-identified at the relaxed point; changes not scored"
            log(R["verdict"])
    R["seconds"] = time.time() - t0
    json.dump(R, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if sys.argv[2] == "2w" else int(sys.argv[2]))
