"""Stage D, level 2: the midpoint doublet on V2, restricted to restricted
(registration: docs/research/lattice-stageD-level2-registration-2026-12-15.md, approved with Amendment 1).

The 3x3 block is reduced to one weight vector (e0 x e0) per copy: the Hessian restricted to the isotypic component is the
identity on the 9-dimensional irrep times an m x m matrix on the copies, so each line appears once. Certified, with every
rounding step carried as in squares 1 and 1b:
  controls   the reduction (the Hessian, M1, G and G^T M1 carry the weight subspaces into themselves; the mirror preserves
             them; the reduced gauge constraint has full row rank, certified);
  I1-I3      overlap with the transported smooth doublet; one line of each mirror parity in [5, 7]; N(5) = 0, N(7) = 2;
  scoring    the absolute centre error and the split, by endpoint counts on the registered grid;
  reported   the absolute gradient and doublet-gauge coupling at the restricted background, with the coupling's ratio to
             the split.
LEVEL 1 reproduces square 1 with the same code (validation); LEVEL 2 is the registered run.
usage: python research/lattice-bridge-20261214/stageD_level2.py OUT.json LEVEL
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from mpmath import iv
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageD_square1 as D                  # noqa: E402
import stageD_square1b as Q                 # noqa: E402
import stageD_square1_supplement as SUP     # noqa: E402
import stageB_measure as SB                 # noqa: E402
import level2_complex as L                  # noqa: E402
import identify as ID                       # noqa: E402
import lattice as SQ3                       # noqa: E402

S = 0.5
UR = D.UR
gam = D.gam
nb = D.norm2_bound
GRID = [10.0 ** (-k / 4) for k in range(8, 52)]
WIN = (5.0, 7.0)
SQ1 = dict(c=(0.0550898353, 0.0550899477), d=(0.0073873836, 0.0073876085))     # square 1, certified (level 1)
iv.dps = 50


# ------------------------------------------------------------------ the complexes
# V2w (D3, e9e01031): split points slid along the three non-reversible level-1 link types, measured from the lower
# point type (V: 600-cell vertices 0-119, E: edge points 120-839, C: cell centres 840-1439); E-E and C-C stay at 1/2.
ALPHA_V2W = {("V", "E"): "0.557", ("V", "C"): "0.6425", ("E", "C"): "0.523"}


def ptype(i):
    return "V" if i < 120 else ("E" if i < 840 else "C")


def split_points(P, edges, alpha):
    """normalize((1 - a) p + a q) per link, with a by endpoint types (from the lower type); 1/2 for same-type links."""
    out = []
    for i, j in edges:
        ti, tj = ptype(i), ptype(j)
        if alpha is None or ti == tj:
            a_, b_, al = i, j, 0.5
        else:
            (a_, ta), (b_, tb) = sorted(((i, ti), (j, tj)), key=lambda z: "VEC".index(z[1]))
            al = float(alpha[(ta, tb)])
        v = (1 - al) * P[a_] + al * P[b_]
        out.append(v / np.linalg.norm(v))
    return np.vstack([P, np.array(out)])


class ComplexV2(SB.Complex):
    """Level 2: the convex hull of level 1's points and the normalised midpoints of its links (Amendment 1a), or with
    alpha = ALPHA_V2W the well-centred V2w of D3."""

    def __init__(self, alpha=None):
        C1 = SB.Complex(1)
        assert all(ptype(i) == t_ for i, t_ in ((0, "V"), (119, "V"), (120, "E"), (839, "E"), (840, "C"), (1439, "C")))
        P2 = split_points(C1.P, np.array(C1.edges), alpha) if alpha is not None else L.midpoint_refine(C1.P, np.array(C1.edges))
        els = [tuple(q) for q in C1.P[:120]]
        M = L.Mesh(P2, els)
        M.stars(); M.group_maps()
        self.C1, self.level, self.P, self.n = C1, 2, P2, len(P2)
        self.Vm = M.Vm
        self.idx = {SB.key(X): i for i, X in enumerate(self.Vm)}
        assert len(self.idx) == self.n
        self.edges = [tuple(int(v) for v in e) for e in M.edges]
        self.eid = {e: k for k, e in enumerate(self.edges)}
        self.tris = [tuple(int(v) for v in f) for f in M.tris]
        self.nE, self.nT = len(self.edges), len(self.tris)
        self.arc = np.arccos(np.clip(np.einsum("ea,ea->e", P2[M.edges[:, 0]], P2[M.edges[:, 1]]), -1, 1))
        self.star1, self.star2 = M.star1, M.star2
        self.M1 = np.repeat(self.star1, 3)
        self.w = 4 * self.star2
        self.els, self.A, self.cls, self.irr, self.dims, self.adA = C1.els, C1.A, C1.cls, C1.irr, C1.dims, C1.adA
        self.vmap, self.emap, self.esgn = M.vmap, M.emap, M.esgn
        self.tets = M.tets


def build(level):
    if level in (2, "2w"):
        alpha = ALPHA_V2W if level == "2w" else None
        C = ComplexV2(alpha)
        pts1, _ = D.exact_points(C.C1)
        pts = list(pts1)
        for (i, j) in C.C1.edges:
            ti, tj = ptype(i), ptype(j)
            if alpha is None or ti == tj:
                v = [pts1[i][k] + pts1[j][k] for k in range(4)]
            else:
                (a_, ta), (b_, tb) = sorted(((i, ti), (j, tj)), key=lambda z: "VEC".index(z[1]))
                al = iv.mpf(alpha[(ta, tb)])
                v = [(1 - al) * pts1[a_][k] + al * pts1[b_][k] for k in range(4)]
            n_ = iv.sqrt(sum(x * x for x in v))
            pts.append([x / n_ for x in v])
        dev = max(abs(C.P[i, k] - D.mid(pts[i][k])) + D.rad(pts[i][k]) for i in range(C.n) for k in range(4))
        if alpha is None:
            content = json.load(open(HERE / "level2_complex.json"))["level2"]["content_3x3"]
        else:
            Mw = L.Mesh(C.P, C.els); Mw.tets = C.tets
            content = L.facts(Mw, "V2w", lambda m: None)["content_3x3"]
        mL, mG = int(round(content["link"])), int(round(content["gauge"]))
    else:
        C = SB.Complex(level)
        C.tets = np.unique(np.sort(ConvexHull(C.P).simplices, axis=1), axis=0)
        pts, dev = D.exact_points(C)
        content = (json.load(open(HERE / "lattice_content.json")) if level == 0 else json.load(open(HERE / "stageB_complex.json"))["content"])
        mL, mG = content["link"]["3x3"], content["gauge"].get("3x3", 0)
    return C, pts, dev, mL, mG


# ------------------------------------------------------------------ weights by orbit (vectorised orbits)
def weight_devs(C, pts):
    E = np.array(C.edges); Tr = np.array(C.tris); n = np.int64(C.n)
    ecode = E[:, 0].astype(np.int64) * n + E[:, 1]
    tcode = (Tr[:, 0].astype(np.int64) * n + Tr[:, 1]) * n + Tr[:, 2]
    emaps, tmaps = [], []
    for side in ("L", "R"):
        for k in range(120):
            emaps.append(C.emap[side][k])
            vm = C.vmap[side][k]
            s = np.sort(vm[Tr], axis=1).astype(np.int64)
            c = (s[:, 0] * n + s[:, 1]) * n + s[:, 2]
            i = np.searchsorted(tcode, c); assert np.all(tcode[i] == c)
            tmaps.append(i)
    lab_e, lab_t = L.orbits(emaps, C.nE), L.orbits(tmaps, C.nT)
    tets = C.tets
    d1 = d2 = 0.0
    for o in np.unique(lab_e):
        mem = np.where(lab_e == o)[0]; e = C.edges[mem[0]]
        tt = [tuple(int(v) for v in t) for t in tets[(tets == e[0]).any(1) & (tets == e[1]).any(1)]]
        st = D.stars_iv(pts, tt, e, None)["star1"]
        d1 = max(d1, float(np.abs(C.star1[mem] - D.mid(st)).max()) + D.rad(st))
    for o in np.unique(lab_t):
        mem = np.where(lab_t == o)[0]; f = C.tris[mem[0]]
        tt = [tuple(int(v) for v in t) for t in tets[(tets == f[0]).any(1) & (tets == f[1]).any(1) & (tets == f[2]).any(1)]]
        st = D.stars_iv(pts, tt, None, f)["star2"]
        d2 = max(d2, float(np.abs(C.star2[mem] - D.mid(st)).max()) + D.rad(st))
    return d1, d2, int(len(np.unique(lab_e))), int(len(np.unique(lab_t)))


# ------------------------------------------------------------------ the weight projectors (e0 x e0)
def wproj(C, bg, X, chunk=96):
    out = np.empty_like(X)
    for a in range(0, X.shape[1], chunk):
        Y = X[:, a:a + chunk]
        for side in ("R", "L"):
            X3 = Y.reshape(C.nE, 3, -1); Z = np.zeros_like(X3)
            for k in range(120):
                Z += C.adA[k][0, 0] * C.apply_rep(k, side, X3, bg["adU"])
            Y = (3 / 120.0) * Z.reshape(Y.shape)
        out[:, a:a + chunk] = Y
    return out


def wproj_site(C, X):
    for side in ("R", "L"):
        X3 = X.reshape(C.n, 3, -1); Y = np.zeros_like(X3)
        for k in range(120):
            vm = C.vmap[side][k]
            CX = X3 if side == "L" else np.einsum("ij,ejm->eim", C.adA[k], X3)
            Z = np.empty_like(X3); Z[vm] = CX
            Y += C.adA[k][0, 0] * Z
        X = (3 / 120.0) * Y.reshape(X.shape)
    return X


def wproj_error(C, eps_B):
    s = float(np.abs([C.adA[k][0, 0] for k in range(120)]).sum())
    side = (3 / 120.0) * s * (eps_B + 3 * gam(3) + gam(121) + UR)
    return 2 * side + side * side


def weight_basis(C, Pfun, N, m, dP, seed):
    """An orthonormal basis of the weight subspace from one projection of random fields; its distance to the exact
    subspace by Wedin's theorem (no second projection)."""
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((N, m + max(6, -(-m // 4))))                # oversampling keeps sigma_m(P_w X) away from 0
    Y = Pfun(X)
    U, sv, _ = np.linalg.svd(Y, full_matrices=False)
    assert sv[m - 1] > 1e-6 * sv[0] and sv[m] < 1e-8 * sv[0], (sv[m - 1], sv[m])
    V = U[:, :m]
    Xn = float(np.linalg.norm(X, 2))
    proj = dP * Xn
    svd_rnd = gam(4 * N) * float(sv[0])
    gapm = float(sv[m - 1] - sv[m])
    orth = float(np.abs(V.T @ V - np.eye(m)).max()) * m
    dV_wedin = proj / (sv[m - 1] - proj) + svd_rnd / (gapm - svd_rnd) + orth
    # a second valid bound: the residual of V under the computed projector, plus its error (square 1's route)
    rV = float(np.linalg.norm(V - Pfun(V), 2))
    dV_res = rV + 2 * dP + orth
    dV = min(dV_wedin, dV_res)
    return V, dV, dict(sigma_m=float(sv[m - 1]), sigma_m1=float(sv[m]), X_norm=Xn, projector_error=dP, dV_wedin=dV_wedin,
                       residual=rV, dV_residual=dV_res, dV=dV)


# ------------------------------------------------------------------ the certificate on one level
def certify(C, pts, dev_P, mL, mG, level, log, bg=None, dev_U=None, devs=None):
    """With bg and dev_U given (a relaxed background and its certified distance to the exact one), the same certificate
    runs at that background; with neither, at the restricted midpoint as registered for level 2."""
    out = {}
    dev_s1, dev_s2, n_lo, n_to = devs if devs is not None else weight_devs(C, pts)
    if bg is None:
        bg = C.background(S)
        U0iv = Q.u0_intervals(C, pts)
        dev_U = Q.dev_from_intervals(bg["U"], U0iv)
    out["inputs"] = dict(points=dev_P, star1=dev_s1, star2=dev_s2, U0=dev_U, link_orbits=n_lo, triangle_orbits=n_to)
    log(f"inputs: points {dev_P:.1e}, *1 {dev_s1:.1e} ({n_lo} link orbits), *2 {dev_s2:.1e} ({n_to} triangle orbits), U0 {dev_U:.1e}")
    H = C.hessian(bg); G = C.gauge_map(bg); M1 = C.M1
    dH, Habs, H1 = Q.hess_error(C, bg, dev_U, dev_s2)
    dG, _ = Q.gauge_error(C, dev_U)
    dM = dev_s1
    _, _, eps_B, eps_Bs, eps_M = Q.rep_errors(dev_U, dev_P)
    dPw, dPws = wproj_error(C, eps_B), wproj_error(C, eps_Bs)
    Hn, Gn = nb(abs(H)), nb(abs(G))
    N, Ns = 3 * C.nE, 3 * C.n
    V, dV, vinfo = weight_basis(C, lambda X: wproj(C, bg, X), N, mL, dPw, 7)
    W, dW, winfo = weight_basis(C, lambda X: wproj_site(C, X), Ns, mG, dPws, 8)
    log(f"weight bases: links {mL} (sigma_m {vinfo['sigma_m']:.3e}, next {vinfo['sigma_m1']:.1e}; dV {dV:.1e} = min(Wedin "
        f"{vinfo['dV_wedin']:.1e}, residual {vinfo['dV_residual']:.1e})), "
        f"gauge {mG} (next {winfo['sigma_m1']:.1e}; dW {dW:.1e}); ||dH|| {dH:.2e}, ||dG|| {dG:.2e}")
    # ---- the reduction as a control (Amendment 1c)
    Mir = D.mirror_matrix(C, bg); MirS = Q.site_mirror(C)
    HV = H @ V; MV = M1[:, None] * V; GW = G @ W; GtMV = G.T @ MV
    rel = lambda Y, B: float(np.linalg.norm(Y - B @ (B.T @ Y), 2) / max(np.linalg.norm(Y, 2), 1e-300))   # noqa: E731
    ctrl = dict(H=rel(HV, V), M1=rel(MV, V), G=rel(GW, V), GtM1=rel(GtMV, W), mirror_links=rel(Mir @ V, V),
                mirror_sites=rel(MirS @ W, W), mirror_intertwines_G=float(abs(Mir @ G - G @ MirS).max()))
    # ---- reduced matrices with rigorous radii (as in squares 1 and 1b)
    A, gA = D.chunked_tdot(V, HV); Bm, gB = D.chunked_tdot(V, MV); Cr, gC = D.chunked_tdot(W, GtMV)
    A = 0.5 * (A + A.T); Bm = 0.5 * (Bm + Bm.T)
    absV = np.abs(V)
    AbsA, _ = D.chunked_tdot(absV, abs(H) @ absV)
    AbsB, _ = D.chunked_tdot(absV, M1[:, None] * absV)
    AbsC, _ = D.chunked_tdot(np.abs(W), abs(G.T) @ (M1[:, None] * absV))
    Hex = Hn + dH
    tA = dict(reduced_product_rounding=(gA + gam(48)) * nb(AbsA) * 1.01, operator=dH, basis=2.0 * Hex * (math.sqrt(2) * dV) * 1.01)
    tB = dict(reduced_product_rounding=gB * nb(AbsB) * 1.01, operator=dM, basis=2.0 * float(M1.max() + dM) * (math.sqrt(2) * dV) * 1.01)
    tC = dict(reduced_product_rounding=gC * nb(AbsC) * 1.01, operator=(dG * float(M1.max()) + Gn * dM),
              basis=2.0 * (Gn + dG) * float(M1.max() + dM) * math.sqrt(2) * (dV + dW) * 1.01)
    eA, eB, eC = sum(tA.values()), sum(tB.values()), sum(tC.values())
    sC = np.linalg.svd(Cr, compute_uv=False)
    ctrl.update(constraint_rank=int(len(sC)), constraint_smin=float(sC[-1]), constraint_radius=eC,
                constraints_independent=bool(sC[-1] > 10 * eC))
    ctrl["pass"] = bool(max(ctrl[k] for k in ("H", "M1", "G", "GtM1", "mirror_links", "mirror_sites")) < 1e-10
                        and ctrl["mirror_intertwines_G"] < 1e-12 and ctrl["constraints_independent"] and len(sC) == mG)
    log(f"reduction controls: residuals H {ctrl['H']:.1e}, M1 {ctrl['M1']:.1e}, G {ctrl['G']:.1e}, G^T M1 {ctrl['GtM1']:.1e}, "
        f"mirror {ctrl['mirror_links']:.1e} / {ctrl['mirror_sites']:.1e} (|M G - G M| {ctrl['mirror_intertwines_G']:.1e}); "
        f"constraint {mG} x {mL}: smallest singular value {sC[-1]:.3e} vs 10 x radius {10 * eC:.1e} -> pass {ctrl['pass']}")
    out["controls"] = ctrl
    out.update(eA_terms=tA, eB_terms=tB, eC_terms=tC, eA=eA, eB=eB, eC=eC, dV=dV, dW=dW, dH=dH, dG=dG, dPw=dPw,
               link_basis=vinfo, gauge_basis=winfo)
    _, _, VtA = np.linalg.svd(Cr, full_matrices=True)
    Z = VtA[mG:].T
    lam, Uv = sla.eigh(Z.T @ A @ Z, Z.T @ Bm @ Z)
    P = dict(A=A, Bm=Bm, Cr=Cr, gm=mG, eA=eA, eB=eB, eC=eC)
    rho = [float(lam[0]), float(lam[1])]
    mid = 0.5 * (rho[0] + rho[1])
    log(f"reduced block: {mL} copies, {mG} constraints, {mL - mG} in the slice; lowest lines {[round(float(x), 9) for x in lam[:4]]}; "
        f"eA {eA:.2e}, eB {eB:.1e}, eC {eC:.1e}")
    # ---- counts (lines counted once)
    sig = [WIN[0], WIN[1], 6.0, 40.0, 79.0, mid]
    counts = [SUP.count_detail(P, s_) for s_ in sig]
    log("counts: " + "; ".join(f"N({c['sigma']:.6f}) = {c['count']}{'' if c['certified'] else ' (NOT certified)'} "
                               f"(min|eig| {c['min_abs_eig']:.1e} vs {c['radius']:.1e})" for c in counts))
    out["counts"] = counts
    N5, N7 = counts[0], counts[1]
    I3 = bool(N5["certified"] and N7["certified"] and N5["count"] == 0 and N7["count"] == 2)
    # ---- parities by parity-resolved counts in the weight subspace
    Mb = V.T @ (Mir @ V); Mb = 0.5 * (Mb + Mb.T)
    Ws = W.T @ (MirS @ W); Ws = 0.5 * (Ws + Ws.T)
    mw, mq = np.linalg.eigh(Mb); sw, sq_ = np.linalg.eigh(Ws)
    rb = float(np.linalg.norm(Mb @ mq - mq * mw, 2)); rs = float(np.linalg.norm(Ws @ sq_ - sq_ * sw, 2))
    errMb = eps_M + 2 * math.sqrt(2) * dV + gam(N + 4) * nb(np.abs(V).T @ (abs(Mir) @ np.abs(V)))
    errWs = 9 * (4 * dev_P + 2 * gam(20) + gam(3)) + 2 * math.sqrt(2) * dW + gam(Ns + 4) * nb(np.abs(W).T @ (abs(MirS) @ np.abs(W)))
    s_par = (float(np.abs(np.abs(mw) - 1).max()) + rb + errMb) / 1.9
    s_parW = (float(np.abs(np.abs(sw) - 1).max()) + rs + errWs) / 1.9
    nA, nBm, nC = nb(np.abs(A)), nb(np.abs(Bm)), nb(np.abs(Cr))
    par = {}
    for sgn, name in ((1, "even"), (-1, "odd")):
        Qm = mq[:, (mw > 0) if sgn > 0 else (mw < 0)]; Rm = sq_[:, (sw > 0) if sgn > 0 else (sw < 0)]
        As, Bs, Cs = Qm.T @ A @ Qm, Qm.T @ Bm @ Qm, Rm.T @ Cr @ Qm
        As = 0.5 * (As + As.T); Bs = 0.5 * (Bs + Bs.T)
        rq = gam(2 * len(A) + 4)
        Ps = dict(A=As, Bm=Bs, Cr=Cs, gm=Rm.shape[1],
                  eA=eA + 2 * math.sqrt(2) * (nA + eA) * s_par + rq * nb(np.abs(Qm).T @ np.abs(A) @ np.abs(Qm)),
                  eB=eB + 2 * math.sqrt(2) * (nBm + eB) * s_par + rq * nb(np.abs(Qm).T @ np.abs(Bm) @ np.abs(Qm)),
                  eC=(eC + math.sqrt(2) * (nC + eC) * (s_par + s_parW) + rq * nb(np.abs(Rm).T @ np.abs(Cr) @ np.abs(Qm)))
                  if Rm.shape[1] else 0.0)
        if Rm.shape[1]:
            assert np.linalg.svd(Cs, compute_uv=False)[-1] > 10 * Ps["eC"]
        c5, c7, cm = count_any(Ps, WIN[0]), count_any(Ps, WIN[1]), count_any(Ps, mid)
        par[name] = dict(dim=Qm.shape[1], gauge_dim=Rm.shape[1], N5=c5["count"], N7=c7["count"], Nmid=cm["count"],
                         certified=bool(c5["certified"] and c7["certified"] and cm["certified"]))
    ev, od = par["even"], par["odd"]
    I2 = bool(ev["certified"] and od["certified"] and ev["N7"] - ev["N5"] == 1 and od["N7"] - od["N5"] == 1)
    lower = ("even" if ev["Nmid"] == 1 else "odd") if (ev["certified"] and od["certified"] and ev["Nmid"] + od["Nmid"] == 1) else None
    log(f"parities: even part {ev['dim']} copies ({ev['gauge_dim']} constraints): N(5), N(7), N(mid) = {ev['N5']}, {ev['N7']}, {ev['Nmid']}; "
        f"odd part {od['dim']} ({od['gauge_dim']}): {od['N5']}, {od['N7']}, {od['Nmid']}; one of each in [5, 7]: {I2}; lower line {lower} "
        f"(mirror split errors {s_par:.1e}, {s_parW:.1e})")
    out["parities"] = dict(sectors=par, one_of_each=I2, lower=lower, s_par=s_par, s_parW=s_parW)
    # ---- enclosures by endpoint counts (lines once): 0/1 around the lower line, 1/2 around the upper
    encl = []
    for (r, below, above) in ((rho[0], 0, 1), (rho[1], 1, 2)):
        best = None
        for eta in GRID:
            cl, ch = SUP.count_detail(P, r - eta), SUP.count_detail(P, r + eta)
            if cl["certified"] and ch["certified"] and cl["count"] == below and ch["count"] == above:
                best = eta
        encl.append(dict(rho=r, eta=best, interval=[r - best, r + best] if best else None))
    if all(e_["interval"] for e_ in encl):
        l1, l2 = encl[0]["interval"], encl[1]["interval"]
        cen = [0.5 * (l1[0] + l2[0]) - 6.0, 0.5 * (l1[1] + l2[1]) - 6.0]
        spl = [l2[0] - l1[1], l2[1] - l1[0]]
        joint = False
    else:                                                               # the pair, enclosed jointly
        best = None
        for eta in GRID:
            cl, ch = SUP.count_detail(P, rho[0] - eta), SUP.count_detail(P, rho[1] + eta)
            if cl["certified"] and ch["certified"] and cl["count"] == 0 and ch["count"] == 2:
                best = eta
        if best is None:
            cen = spl = None; joint = None
        else:
            lo_, hi_ = rho[0] - best, rho[1] + best
            cen = [lo_ - 6.0, hi_ - 6.0]; spl = [0.0, hi_ - lo_]; joint = True
    if cen is None:
        abs_c = None
        log("enclosures NOT certified (neither per line nor jointly)")
    else:
        abs_c = [0.0 if cen[0] <= 0 <= cen[1] else min(abs(cen[0]), abs(cen[1])), max(abs(cen[0]), abs(cen[1]))]
        log(f"enclosures ({'joint' if joint else 'per line'}): eta {[e_['eta'] for e_ in encl]}; c in [{cen[0]:.10f}, {cen[1]:.10f}], "
            f"|c| <= {abs_c[1]:.10f}; d in [{spl[0]:.10f}, {spl[1]:.10f}]")
    out.update(lines=rho, enclosures=encl, joint=joint, centre_error=cen, abs_centre_error=abs_c, split=spl)
    # ---- I1: the overlap, in reduced coordinates
    n40_ok = bool(counts[3]["certified"] and counts[3]["count"] == 2)
    ang = reduced_angle(C, bg, V, dV, Z, Uv, lam, A, Bm, Cr, eA, eB, eC, sC, dPw, dM, n40_ok, log)
    out["angle"] = ang
    I1 = bool(ang["bound"] <= 0.02)
    out["identification"] = dict(I1_overlap=I1, I2_parities=I2, I3_counts=I3,
                                 all=bool(I1 and I2 and I3 and ctrl["pass"] and cen is not None))
    # ---- reported: gradient and coupling, unrelaxed
    out["offshell"] = offshell(C, bg, V, Z, Uv, lam, H, G, M1, Mir, rho, spl if spl else [rho[1] - rho[0]] * 2, log)
    return out


def count_any(P, sigma):
    """SUP.count_detail, also when a parity sector has no constraints (then there is no border)."""
    if P["gm"]:
        return SUP.count_detail(P, sigma)
    K = P["A"] - sigma * P["Bm"]
    mu, Qk = np.linalg.eigh(K)
    R = K @ Qk - Qk * mu
    nK = nb(np.abs(K))
    eR = nb(np.abs(R)) + gam(len(K) + 2) * nK * nb(np.abs(Qk))
    eO = float(np.abs(Qk.T @ Qk - np.eye(len(K))).max()) * len(K)
    radius = (eR + nK * eO) * (1 + eO) + P["eA"] + abs(sigma) * P["eB"]
    return dict(sigma=sigma, count=int((mu < 0).sum()), certified=bool(float(np.abs(mu).min()) > radius),
                min_abs_eig=float(np.abs(mu).min()), radius=radius)


def reduced_angle(C, bg, V, dV, Z, Uv, lam, A, Bm, Cr, eA, eB, eC, sC, dPw, dM, n40_ok, log):
    """sin of the largest principal angle (M1 geometry) between the computed pair and the transported smooth doublet,
    both in the weight subspace's slice; every term bounded."""
    M1 = C.M1
    kap = float(M1.max() / M1.min())
    grp = [g for g in ID.smooth_groups(S, (1, 1, 1)) if g["j"] == 2 and abs(g["r"] - 1) < 1e-9][0]
    vecs = grp["vecs"]
    Mt, aux = SUP.image_fields(C, S, 2, vecs, bg, nodes=24, how="eig")
    Mabs, _ = SUP.image_fields(C, S, 2, vecs, bg, nodes=24, how="eig", absmode=True)
    ierr = SUP.image_error(C, bg, vecs, Mt, aux, Mabs, 24, log)
    Mw = wproj(C, bg, Mt)                                               # the weight component of the image: rank 2
    Uw, sw, _ = np.linalg.svd(Mw, full_matrices=False)
    dMw = dPw * float(np.linalg.norm(Mt)) + ierr["dM_F"]
    den = float(sw[1] - sw[2] - dMw)
    sin_E = dMw / den
    sin_M1 = math.sqrt(kap) * sin_E
    T2 = Uw[:, :2]
    c = V.T @ T2
    outside = float(np.linalg.norm(T2 - V @ c, 2))
    Bc = Bm
    Lc = np.linalg.cholesky(Bc)
    BZ = Z.T @ Bc @ Z
    Tc = Z @ np.linalg.solve(BZ, Z.T @ (Bc @ c))
    Gt = Tc.T @ Bc @ Tc; Gc = c.T @ Bc @ c
    cos2 = np.linalg.eigvalsh(np.linalg.solve(np.linalg.cholesky(Gc), np.linalg.solve(np.linalg.cholesky(Gc), Gt).T).T)
    smin = math.sqrt(max(float(cos2.min()), 0.0))
    sin_proj = (sin_M1 + math.sqrt(kap) * outside) / (smin - sin_M1 - math.sqrt(kap) * outside)
    dZ = eC / float(sC[-1])
    sin_slice = 2 * (dV + dZ) * math.sqrt(kap) / smin
    sin_metric = 2 * (dM / float(M1.min()) + eB / float(np.linalg.eigvalsh(Bm).min()))   # exact M1, and B's own error
    ew, evv = np.linalg.eigh(Gt)
    Tq = Tc @ evv @ np.diag(ew ** -0.5)                                 # B-orthonormal transported pair (coefficients)
    X = Z @ Uv[:, :2]                                                   # the computed pair, B-orthonormal
    Ct = Tq.T @ Bc @ X
    Rr = X - Tq @ Ct
    sin_direct = float(np.linalg.norm(Lc.T @ Rr, 2))
    m = len(Bc)
    EX = float(np.linalg.norm(X.T @ Bc @ X - np.eye(2), 2)); ET = float(np.linalg.norm(Tq.T @ Bc @ Tq - np.eye(2), 2))
    eps_direct = gam(4 * m) * (1 + float(np.linalg.norm(np.abs(Lc).T @ (np.abs(X) + np.abs(Tq) @ np.abs(Ct)), 2))) + 2.1 * (EX + ET)
    # the computed pair against the exact pair: reduced Davis-Kahan; the rest of the spectrum lies above 40 (N(40) = 2)
    # and nothing lies below 5 (N(5) = 0)
    Sm = Z.T @ A @ Z; Mm = Z.T @ Bc @ Z
    u = Uv[:, :2]
    nA = nb(np.abs(A)); nB = nb(np.abs(Bc))
    dAs = eA + 2 * (nA + eA) * math.sqrt(2) * dZ; dBs = eB + 2 * (nB + eB) * math.sqrt(2) * dZ
    lmin_M = float(np.linalg.eigvalsh(Mm).min()) - dBs
    r = [float(np.linalg.norm(Sm @ u[:, i] - lam[i] * (Mm @ u[:, i]))) + (dAs + abs(lam[i]) * dBs) * float(np.linalg.norm(u[:, i]))
         for i in range(2)]
    gap = (40.0 - float(lam[1]) - max(r) / lmin_M) if n40_ok else float("nan")       # the rest lies above 40 only if N(40) = 2
    # a non-positive mass bound or gap means Davis-Kahan does not apply: not certified (found in level 2b run 2, where the
    # inflated basis error made the gap negative and the printed "bound" negative)
    sin_pair = (math.sqrt(2) * max(r) / math.sqrt(lmin_M) / gap) if (lmin_M > 0 and gap > 0) else float("inf")
    bound = sin_direct + eps_direct + sin_pair + sin_proj + sin_slice + sin_metric
    log(f"overlap: sin_max {sin_direct:.9f} (+- {eps_direct:.1e}); pair vs exact {sin_pair:.1e}; image (Wedin {sigma_str(sw)}, "
        f"M1, outside the basis {outside:.1e}, projection) {sin_proj:.2e}; basis/slice {sin_slice:.1e}; metric {sin_metric:.1e}; "
        f"certified bound {bound:.6f}")
    return dict(sin_direct=sin_direct, eps_direct=eps_direct, sin_pair=sin_pair, sin_image_projected=sin_proj,
                sin_basis_slice=sin_slice, sin_metric=sin_metric, bound=bound, weight_image_sigmas=[float(x) for x in sw[:4]],
                outside_basis=outside, slice_cos_min=smin, m1_cond=kap, image_error=ierr)


def sigma_str(sw):
    return f"sigma_2 {sw[1]:.3e}, sigma_3 {sw[2]:.1e}"


def offshell(C, bg, V, Z, Uv, lam, H, G, M1, Mir, rho, spl, log):
    g = SUP.gradient(C, bg)
    gn = float(np.sqrt((g ** 2 / M1).sum()))
    P11 = C.apply_proj("L", "1", C.apply_proj("R", "1", g[:, None], bg["adU"]), bg["adU"]).ravel()
    share = float(np.sqrt((P11 ** 2 / M1).sum())) / max(gn, 1e-300)
    odd = 0.5 * (g - Mir @ g)
    xs = np.array([SQ3.coords(bg["th"][e] * bg["u"][e]) for e in range(C.nE)]).ravel()
    full = V @ (Z @ Uv[:, :2])
    Xp = SUP.m1_orthonormal(full, M1)
    r = H @ Xp - (M1[:, None] * Xp) * np.array([lam[0], lam[1]])
    GMG = (G.T @ sp.diags(M1) @ G).tocsc()
    y = spla.splu(GMG).solve(np.asarray(G.T @ r))
    cpl = M1[:, None] * (G @ y)
    sq = np.sqrt(M1)[:, None]
    coupling = float(np.linalg.norm(cpl / sq, 2))
    rest = float(np.linalg.norm((r - cpl) / sq, 2))
    dmid = 0.5 * (spl[0] + spl[1])
    o = dict(grad_norm=gn, grad_share_1x1=share, grad_mirror_odd=float(np.sqrt((odd ** 2 / M1).sum())) / max(gn, 1e-300),
             dS_ds=float(g @ xs), coupling=coupling, slice_residual=rest, coupling_over_split=coupling / dmid)
    log(f"off-shell (unrelaxed): ||grad S|| {gn:.4e} (share in 1x1 {share:.6f}, mirror-odd part {o['grad_mirror_odd']:.1e}, "
        f"dS/ds {o['dS_ds']:.1e}); doublet-gauge coupling {coupling:.3e} (slice residual {rest:.1e}); coupling / split {o['coupling_over_split']:.4f}")
    return o


def main(out, level):
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)   # noqa: E731
    C, pts, dev_P, mL, mG = build(level)
    log(f"level {level}: {C.n} points, {C.nE} links, {C.nT} triangles; 3x3 block: {mL} link copies, {mG} gauge copies")
    R = certify(C, pts, dev_P, mL, mG, level, log)
    R.update(level=level, s=S, seconds=time.time() - t0)
    if level == 1:                                                      # validation against square 1
        c, d = R["centre_error"], R["split"]
        ov = c[0] <= SQ1["c"][1] and SQ1["c"][0] <= c[1] and d[0] <= SQ1["d"][1] and SQ1["d"][0] <= d[1]
        R["validation"] = dict(counts=[x["count"] for x in R["counts"]], enclosures_overlap_square1=bool(ov),
                               lower_even=R["parities"]["lower"] == "even", angle_bound=R["angle"]["bound"])
        log(f"validation against square 1: counts {R['validation']['counts']} (expected 0, 2, 0, 2, 2, 1); enclosures overlap "
            f"square 1's: {ov}; lower line even: {R['validation']['lower_even']}; overlap bound {R['angle']['bound']:.6f}")
    json.dump(R, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if sys.argv[2] == "2w" else int(sys.argv[2]))
