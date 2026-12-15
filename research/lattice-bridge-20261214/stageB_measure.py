"""Stage B measurement: the two-level pilot (registration: docs/research/lattice-stageB-registration-draft-2026-12-14.md,
as amended by Amendment 1; this script is committed before any stage B spectrum is computed).

Levels: 0 = the 600-cell; 1 = the convex hull of its 120 vertices, 720 edge midpoints and 600 cell centres on S^3.
Scheme (both levels): weighted Wilson action S = sum_t 4*2(t) (1 - Re tr W_t / 2); background U_xy = (x^-1 y)^s; link inner
product M1 = diag(*1); for a basis Z of ker(G^T M1) inside each Gamma-content, solve Z^T H Z u = lambda Z^T M1 Z u; mode
overlaps in the M1 inner product. Gates B0 (controls; B0(h), B0(i) stop the run before scoring if they fail), B1 (naming
on level 1), B2 (23 comparisons, factor 2.06 by the longest link, 18 of 23, tau = 0.02), B3 (midpoint split <= 0.020),
B4 reported.
usage: python research/lattice-bridge-20261214/stageB_measure.py OUT.json [LEVELS, default "0,1"]
"""
import itertools
import json
import math
import resource
import sys
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "research" / "gauge-observer-20261202"))
import lattice as SQ3          # noqa: E402  (Square 3: q2m, coords, ad, TAU, expx)
import smooth_round as SR      # noqa: E402
import identify as ID          # noqa: E402  (smooth_groups, frame_log)

GRID = [0.0, 0.2, 0.35, 0.5, 0.65, 0.8]
I2 = np.eye(2, dtype=complex)
TAU = SQ3.TAU
NAME = {0: "1", 1: "2", 2: "3", 3: "4s", 4: "5", 5: "6"}
TARGET, TAU_ABS, NEED_B2, B3_MAX = 2.06, 0.02, 18, 0.020
SPLIT0 = 0.040206                                   # level-0 midpoint split, weighted scheme (stageB_amend_numbers.txt)


def key(M):
    return tuple(np.round([M[0, 0].real, M[0, 0].imag, M[0, 1].real, M[0, 1].imag], 8) + 0.0)


def circumcentre(pts):
    A = pts[1:] - pts[0]
    lam = np.linalg.solve(A @ A.T, 0.5 * np.sum(A * A, axis=1))
    return pts[0] + lam @ A


def tri_area(pts):
    A = pts[1:] - pts[0]
    return 0.5 * math.sqrt(max(0.0, np.linalg.det(A @ A.T)))


def ad_batch(Us):
    """Adjoint 3x3 matrices of a batch of SU(2) matrices (same convention as SQ3.ad)."""
    out = np.empty(Us.shape[:-2] + (3, 3))
    for i in range(3):
        for j in range(3):
            out[..., i, j] = (-2 * np.einsum("ab,...bc,cd,...ad->...", TAU[i], Us, TAU[j], Us.conj())).real
    return out


class Complex:
    def __init__(self, level):
        els = SR.binary_icosahedral()
        # snap 2I's coordinates to their exact values (0, 1/2, 1, phi/2, 1/(2 phi), with signs): the builder's 12-digit
        # rounding leaves errors up to 6e-14, which showed up as 9e-13 spreads in the weights on the 600-cell
        exact = np.array([0.0, 0.5, 1.0, SR.PHI / 2, 1 / (2 * SR.PHI)])
        raw = np.array(els, float)
        V0 = np.sign(raw) * exact[np.argmin(np.abs(np.abs(raw)[..., None] - exact), axis=-1)]
        assert np.abs(V0 - raw).max() < 1e-11 and np.abs(np.linalg.norm(V0, axis=1) - 1).max() < 1e-15
        els = [tuple(q) for q in V0]
        self.snap_max = float(np.abs(V0 - raw).max())
        if level == 0:
            P = V0
        else:
            G0 = V0 @ V0.T
            E0 = [(i, j) for i in range(120) for j in range(i + 1, 120) if abs(G0[i, j] - SR.PHI / 2) < 1e-9]
            adj = {i: set() for i in range(120)}
            for i, j in E0:
                adj[i].add(j); adj[j].add(i)
            T0 = set()
            for i, j in E0:
                for k in adj[i] & adj[j]:
                    for l in adj[i] & adj[j]:
                        if k < l and l in adj[k]:
                            T0.add(tuple(sorted((i, j, k, l))))
            mids = [(V0[i] + V0[j]) / np.linalg.norm(V0[i] + V0[j]) for i, j in E0]
            cens = [V0[list(t)].sum(0) / np.linalg.norm(V0[list(t)].sum(0)) for t in sorted(T0)]
            P = np.vstack([V0, np.array(mids), np.array(cens)])
        self.level, self.P, self.n = level, P, len(P)
        self.Vm = np.array([SQ3.q2m(p) for p in P])
        self.idx = {key(M): i for i, M in enumerate(self.Vm)}
        assert len(self.idx) == self.n
        hull = ConvexHull(P)
        tets = [tuple(sorted(int(v) for v in s)) for s in hull.simplices]
        self.edges = sorted({p for t in tets for p in itertools.combinations(t, 2)})
        self.eid = {e: k for k, e in enumerate(self.edges)}
        self.tris = sorted({p for t in tets for p in itertools.combinations(t, 3)})
        self.nE, self.nT = len(self.edges), len(self.tris)
        self.arc = np.array([math.acos(max(-1.0, min(1.0, float(P[u] @ P[v])))) for u, v in self.edges])
        # circumcentric Hodge stars (same construction as stageB_stars.py)
        cc_t = {t: circumcentre(P[list(t)]) for t in tets}
        cc_f = {f: circumcentre(P[list(f)]) for f in self.tris}
        s2 = {f: 0.0 for f in self.tris}; s1 = {e: 0.0 for e in self.edges}
        for t in tets:
            ct = cc_t[t]
            for f in itertools.combinations(t, 3):
                other = [v for v in t if v not in f][0]
                cf = cc_f[f]
                Q = np.linalg.qr((P[list(f)][1:] - P[list(f)][0]).T)[0]
                nrm = P[other] - cf; nrm = nrm - Q @ (Q.T @ nrm); nrm /= np.linalg.norm(nrm)
                s2[f] += float((ct - cf) @ nrm)
            for e in itertools.combinations(t, 2):
                me = 0.5 * (P[e[0]] + P[e[1]])
                for f in [f for f in itertools.combinations(t, 3) if e[0] in f and e[1] in f]:
                    cf = cc_f[f]
                    third = [v for v in f if v not in e][0]; fourth = [v for v in t if v not in f][0]
                    uu = P[e[1]] - P[e[0]]; uu /= np.linalg.norm(uu)
                    a_vec = cf - me
                    inf_ = P[third] - me; inf_ = inf_ - (inf_ @ uu) * uu; inf_ /= np.linalg.norm(inf_)
                    sgn = 1.0 if a_vec @ inf_ >= 0 else -1.0
                    Q = np.linalg.qr((P[list(f)][1:] - P[list(f)][0]).T)[0]
                    nrm = P[fourth] - cf; nrm = nrm - Q @ (Q.T @ nrm); nrm /= np.linalg.norm(nrm)
                    s1[e] += sgn * 0.5 * np.linalg.norm(a_vec) * float((ct - cf) @ nrm)
        self.star2 = np.array([s2[f] / tri_area(P[list(f)]) for f in self.tris])
        self.star1 = np.array([s1[e] / np.linalg.norm(P[e[0]] - P[e[1]]) for e in self.edges])
        self.M1 = np.repeat(self.star1, 3)
        self.w = 4 * self.star2
        # the symmetry group Gamma = 2I x 2I: point maps, link maps (s-independent), colour blocks
        self.els = els
        self.A = np.array([SQ3.q2m(q) for q in els])
        self.cls = [SR.class_of(q) for q in els]
        tables = SR.two_i_tables(els, 12)
        self.irr = {k: np.array(v) for k, v in tables["irreps"].items()}
        self.dims = {k: int(round(v[0])) for k, v in self.irr.items()}
        self.adA = ad_batch(self.A)
        self.vmap = {"L": np.array([[self.idx[key(A @ x)] for x in self.Vm] for A in self.A]),
                     "R": np.array([[self.idx[key(x @ A.conj().T)] for x in self.Vm] for A in self.A])}
        self.emap, self.esgn = {}, {}
        for side in ("L", "R"):
            f = np.empty((120, self.nE), int); sg = np.empty((120, self.nE), int)
            for k in range(120):
                vm = self.vmap[side][k]
                for e, (x, y) in enumerate(self.edges):
                    xp, yp = vm[x], vm[y]
                    if xp < yp:
                        f[k, e] = self.eid[(xp, yp)]; sg[k, e] = 1
                    else:
                        f[k, e] = self.eid[(yp, xp)]; sg[k, e] = -1
            self.emap[side], self.esgn[side] = f, sg

    # ------------------------------------------------------------------ s-dependent pieces
    def background(self, s):
        x = self.Vm[[e[0] for e in self.edges]]; y = self.Vm[[e[1] for e in self.edges]]
        h = np.einsum("eba,ebc->eac", x.conj(), y)                     # x^-1 y
        c = np.clip(np.einsum("eaa->e", h).real / 2, -1.0, 1.0)
        th = np.arccos(c)
        u = (h - c[:, None, None] * I2) / np.sin(th)[:, None, None]
        U = np.cos(s * th)[:, None, None] * I2 + np.sin(s * th)[:, None, None] * u
        return dict(U=U, adU=ad_batch(U), th=th, u=u)

    def hessian(self, bg):
        U = bg["U"]
        tri = np.array(self.tris)
        slots = []
        for (a, b) in ((0, 1), (1, 2), (2, 0)):
            ia, ib = tri[:, a], tri[:, b]
            fwd = ia < ib
            lo, hi = np.where(fwd, ia, ib), np.where(fwd, ib, ia)
            e = np.array([self.eid[(int(p), int(q))] for p, q in zip(lo, hi)])
            slots.append((e, fwd))
        V0, D1 = [], []
        for (e, fwd) in slots:
            Us = U[e]
            Ud = np.conj(np.transpose(Us, (0, 2, 1)))
            V0.append(np.where(fwd[:, None, None], Us, Ud))
            d = []
            for i in range(3):
                d.append(np.where(fwd[:, None, None], np.einsum("ab,tbc->tac", TAU[i], Us), -np.einsum("tab,bc->tac", Ud, TAU[i])))
            D1.append(np.stack(d, 1))                                   # (T, 3, 2, 2)
        W = np.einsum("tab,tbc,tcd->tad", V0[0], V0[1], V0[2])
        diag = (self.w / 8) * np.einsum("taa->t", W).real               # same for all three links of the triangle
        rows, cols, vals = [], [], []
        for k in range(3):
            e = slots[k][0]
            for i in range(3):
                rows.append(3 * e + i); cols.append(3 * e + i); vals.append(diag)
        pairs = {(0, 1): "tiab,tjbc,tca->tij", (0, 2): "tiab,tbc,tjca->tij", (1, 2): "tab,tibc,tjca->tij"}
        for (k, l), sig in pairs.items():
            if (k, l) == (0, 1):
                v = np.einsum(sig, D1[0], D1[1], V0[2])
            elif (k, l) == (0, 2):
                v = np.einsum(sig, D1[0], V0[1], D1[2])
            else:
                v = np.einsum(sig, V0[0], D1[1], D1[2])
            v = -0.5 * v.real * self.w[:, None, None]
            ek, el = slots[k][0], slots[l][0]
            for i in range(3):
                for j in range(3):
                    rows.append(3 * ek + i); cols.append(3 * el + j); vals.append(v[:, i, j])
                    rows.append(3 * el + j); cols.append(3 * ek + i); vals.append(v[:, i, j])
        H = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(3 * self.nE, 3 * self.nE))
        return 0.5 * (H + H.T)

    def action(self, bg, X):
        U = bg["U"]
        E = np.array([SQ3.expx(X[3 * e:3 * e + 3]) for e in range(self.nE)])
        Up = np.einsum("eab,ebc->eac", E, U)
        tot = 0.0
        tri = np.array(self.tris)
        prods = None
        for (a, b) in ((0, 1), (1, 2), (2, 0)):
            ia, ib = tri[:, a], tri[:, b]
            fwd = ia < ib
            lo, hi = np.where(fwd, ia, ib), np.where(fwd, ib, ia)
            e = np.array([self.eid[(int(p), int(q))] for p, q in zip(lo, hi)])
            M = np.where(fwd[:, None, None], Up[e], np.conj(np.transpose(Up[e], (0, 2, 1))))
            prods = M if prods is None else np.einsum("tab,tbc->tac", prods, M)
        tot = float(np.sum(self.w * (1 - 0.5 * np.einsum("taa->t", prods).real)))
        return tot

    def gauge_map(self, bg):
        rows, cols, vals = [], [], []
        for e, (x, y) in enumerate(self.edges):
            for i in range(3):
                rows.append(3 * e + i); cols.append(3 * x + i); vals.append(1.0)
                for j in range(3):
                    rows.append(3 * e + i); cols.append(3 * y + j); vals.append(-bg["adU"][e, i, j])
        return sp.csr_matrix((vals, (rows, cols)), shape=(3 * self.nE, 3 * self.n))

    def apply_rep(self, k, side, X3, adU):
        f, sg = self.emap[side][k], self.esgn[side][k]
        CX = X3 if side == "L" else np.einsum("ij,ejm->eim", self.adA[k], X3)
        neg = sg < 0
        if neg.any():
            CX = CX.copy()
            CX[neg] = -np.einsum("eij,ejm->eim", adU[f[neg]], CX[neg])
        Y = np.empty_like(X3)
        Y[f] = CX
        return Y

    def apply_proj(self, side, rho, X, adU):
        X3 = X.reshape(self.nE, 3, -1)
        chi = self.irr[rho]; d = self.dims[rho]
        Y = np.zeros_like(X3)
        for k in range(120):
            c = chi[self.cls[k]]
            if c != 0:
                Y += c * self.apply_rep(k, side, X3, adU)
        return (d / 120.0) * Y.reshape(X.shape)

    def site_rep(self, k, side):
        vm = self.vmap[side][k]; C = np.eye(3) if side == "L" else self.adA[k]
        rows, cols, vals = [], [], []
        for x in range(self.n):
            for i in range(3):
                for j in range(3):
                    if C[i, j] != 0:
                        rows.append(3 * vm[x] + i); cols.append(3 * x + j); vals.append(C[i, j])
        return sp.csr_matrix((vals, (rows, cols)), shape=(3 * self.n, 3 * self.n))

    def link_rep(self, k, side, adU):
        I = np.eye(3 * self.nE).reshape(self.nE, 3, 3 * self.nE) if self.nE <= 800 else None
        if I is None:
            return None
        return self.apply_rep(k, side, I, adU).reshape(3 * self.nE, 3 * self.nE)


def image(C, s, j, vecs, bg, nodes=24):
    """The exact transport map of a smooth cluster onto every link (identify.py's map, on general geodesic links)."""
    from scipy.linalg import expm
    d = j + 1
    rho = SR.S.spin_rep(j)
    pis = np.array([expm(sum(z * rho[a] for a, z in enumerate(ID.frame_log(V)))) for V in C.Vm])
    xg, wg = np.polynomial.legendre.leggauss(nodes)
    taus, wts = 0.5 * (xg + 1), 0.5 * wg
    th, u = bg["th"], bg["u"]
    Ya = np.array([SQ3.coords(th[e] * u[e]) / 2.0 for e in range(C.nE)])            # (E, 3)
    gens = np.einsum("ea,amn->emn", Ya, np.array(rho))                               # (E, d, d)
    mu, Wv = np.linalg.eig(gens)
    Winv = np.linalg.inv(Wv)
    rows = np.einsum("emk,tek,ekn->etmn", Wv, np.exp(np.einsum("t,ek->tek", taus, mu)), Winv)   # expm(t gen)
    xs = np.array([e[0] for e in C.edges])
    rows = np.einsum("eab,etbc->etac", pis[xs], rows)                                # pi_j(x e^{tY})
    Ut = np.cos(s * np.outer(th, taus))[..., None, None] * I2 + np.sin(s * np.outer(th, taus))[..., None, None] * u[:, None]
    Ads = ad_batch(Ut)                                                               # (E, T, 3, 3)
    fields = []
    for v in vecs.T:
        w = v.reshape(3, 3, d)
        for mp in range(d):
            b = np.einsum("etm,icm->etic", rows[:, :, mp, :], w)
            B = np.einsum("ei,etic->etc", Ya, b)
            X = np.einsum("t,etab,etb->ea", wts, Ads, B).reshape(-1)
            fields.append(X.real); fields.append(X.imag)
    M = np.column_stack(fields)
    Uu, sv, _ = np.linalg.svd(M, full_matrices=False)
    return Uu[:, sv > 1e-8 * sv[0]]


def run(C, out_rows, log):
    signs = (1, 1, 1)
    smooth = json.load(open(HERE / "smooth_round.json"))
    content = json.load(open(HERE / "lattice_content.json")) if C.level == 0 else json.load(open(HERE / "stageB_complex.json"))["content"]
    linkm = content["link"]
    rng = np.random.default_rng(20261215 + C.level)
    res = dict(level=C.level, n_points=C.n, n_links=C.nE, n_tris=C.nT, h_max=float(C.arc.max()), h_mean=float(C.arc.mean()),
               star1=[float(C.star1.min()), float(C.star1.max())], star2=[float(C.star2.min()), float(C.star2.max())],
               per_s={}, controls={})
    # B0(h): weights respect the symmetry
    wdev = 0.0
    for side in ("L", "R"):
        for k in range(0, 120, 7):
            f = C.emap[side][k]
            wdev = max(wdev, float(np.abs(C.star1[f] - C.star1).max()))
    tri_idx = {t: i for i, t in enumerate(C.tris)}
    for side in ("L", "R"):
        for k in range(0, 120, 11):
            vm = C.vmap[side][k]
            img = [tri_idx[tuple(sorted(vm[list(t)]))] for t in C.tris]
            wdev = max(wdev, float(np.abs(C.star2[img] - C.star2).max()))
    res["controls"]["B0h_weight_symmetry"] = wdev
    log(f"level {C.level}: {C.n} points, {C.nE} links, {C.nT} triangles; B0(h) weight symmetry {wdev:.1e}")
    for s in GRID:
        t0 = time.time()
        bg = C.background(s)
        H = C.hessian(bg)
        G = C.gauge_map(bg)
        GtM = (G.T @ sp.diags(C.M1)).tocsr()
        # B0(a): commutation of H, G and M1 with one left and one right symmetry
        comm = 0.0
        for (k, side) in ((17, "L"), (43, "R")):
            Xr = rng.standard_normal((3 * C.nE, 3))
            RX = C.apply_rep(k, side, Xr.reshape(C.nE, 3, 3), bg["adU"]).reshape(Xr.shape)
            HRX = H @ RX
            RHX = C.apply_rep(k, side, (H @ Xr).reshape(C.nE, 3, 3), bg["adU"]).reshape(Xr.shape)
            comm = max(comm, float(np.abs(HRX - RHX).max() / max(1.0, np.abs(HRX).max())))
            RM = C.apply_rep(k, side, (C.M1[:, None] * Xr).reshape(C.nE, 3, 3), bg["adU"]).reshape(Xr.shape)
            comm = max(comm, float(np.abs(C.M1[:, None] * RX - RM).max() / max(1.0, np.abs(RM).max())))
            xi = rng.standard_normal((3 * C.n, 3))
            GR = G @ (C.site_rep(k, side) @ xi)
            RG = C.apply_rep(k, side, (G @ xi).reshape(C.nE, 3, 3), bg["adU"]).reshape(-1, 3)
            comm = max(comm, float(np.abs(GR - RG).max() / max(1.0, np.abs(GR).max())))
        # B0(b): Hessian against finite differences of the action (Richardson), two random directions
        fd = 0.0
        for _ in range(2):
            dvec = rng.standard_normal(3 * C.nE); dvec /= np.linalg.norm(dvec)
            S0 = C.action(bg, np.zeros(3 * C.nE))
            def D(eps):
                return (C.action(bg, eps * dvec) - 2 * S0 + C.action(bg, -eps * dvec)) / eps ** 2
            Dr = (4 * D(1e-2) - D(2e-2)) / 3                    # Richardson: truncation O(eps^4), little round-off
            q = float(dvec @ (H @ dvec))
            fd = max(fd, abs(Dr - q) / max(1.0, abs(q)))
        # B0(d): rank of G
        GtG = (G.T @ G).toarray()
        evG = np.linalg.eigvalsh(GtG)
        rankG = int((evG > 1e-9 * evG.max()).sum())
        groups = ID.smooth_groups(s, signs) if s > 0 else []
        wanted = {}
        for g in groups:
            wanted.setdefault(f"{NAME[g['j']]}x{NAME[int(round(2 * g['r']))]}", []).append(g)
        if s == 0.0:
            wanted = {"1x1": []}
        per = dict(B0a_commutation=comm, B0b_fd=fd, rank_G=rankG, contents={}, groups=[])
        for pair, grps in wanted.items():
            a, b = pair.split("x")
            dd = C.dims[a] * C.dims[b]
            mult = linkm.get(pair, 0)
            m = mult * dd
            X = rng.standard_normal((3 * C.nE, m + 6))
            Y = C.apply_proj("L", a, C.apply_proj("R", b, X, bg["adU"]), bg["adU"])
            Uq, sv, _ = np.linalg.svd(Y, full_matrices=False)
            dims_ok = bool(sv[m - 1] > 1e-6 * sv[0] and (m + 6 > len(sv) or sv[m] < 1e-8 * sv[0]))
            Q = Uq[:, :m]
            Aq = GtM @ Q
            _, svA, VtA = np.linalg.svd(Aq, full_matrices=True)
            rk = int((svA > 1e-9 * max(1.0, svA[0])).sum())
            Z = Q @ VtA[rk:].T
            Ah = Z.T @ (H @ Z); Ah = 0.5 * (Ah + Ah.T)
            Bm = Z.T @ (C.M1[:, None] * Z); Bm = 0.5 * (Bm + Bm.T)
            lam, Uv = sla.eigh(Ah, Bm)
            # B0(i): resolution in the weighted inner product
            orth = float(np.abs(Uv.T @ Bm @ Uv - np.eye(len(lam))).max())
            Rr = Ah @ Uv - (Bm @ Uv) * lam
            relres = float((np.linalg.norm(Rr, axis=0) / (np.linalg.norm(Ah, 2) * np.linalg.norm(Uv, axis=0))).max())
            cho = sla.cho_factor(Bm)
            bnd = float(np.sqrt(np.maximum(0, np.einsum("ik,ik->k", Rr, sla.cho_solve(cho, Rr)))).max())
            condB = float(np.linalg.cond(Bm))
            nlines = len(lam) // dd
            vals = [float(lam[k * dd:(k + 1) * dd].mean()) for k in range(nlines)]
            spread = max(float(np.ptp(lam[k * dd:(k + 1) * dd])) for k in range(nlines))
            lines = [Z @ Uv[:, k * dd:(k + 1) * dd] for k in range(nlines)]
            per["contents"][pair] = dict(copies_slice=nlines, dims_ok=dims_ok, lines=vals[:12], spread=spread, orth=orth,
                                         relres=relres, res_bound=bnd, condB=condB, lam_max=float(lam.max()))
            for g in grps:
                T = image(C, s, g["j"], g["vecs"], bg)
                leak = float(np.linalg.norm(T - Q @ (Q.T @ T)) / np.linalg.norm(T))
                TM = T.T @ (C.M1[:, None] * T)
                ev, evec = np.linalg.eigh(TM)
                T = T @ evec @ np.diag(ev ** -0.5) @ evec.T                                  # M1-orthonormal image
                Ts = Z @ sla.cho_solve(cho, Z.T @ (C.M1[:, None] * T))                       # M1-orthogonal slice projection
                gauge_leak = float(1 - np.trace(Ts.T @ (C.M1[:, None] * Ts)) / np.trace(T.T @ (C.M1[:, None] * T)))
                want = g["m"] * dd
                Gm = Ts.T @ (C.M1[:, None] * Ts)
                gw, gv = np.linalg.eigh(Gm)
                Tq = Ts @ gv[:, -want:] @ np.diag(gw[-want:] ** -0.5)
                omegas = [float(np.linalg.norm(Lk.T @ (C.M1[:, None] * Tq)) ** 2 / want) for Lk in lines]
                top = sorted(range(len(omegas)), key=lambda k: -omegas[k])[:g["m"]]
                Omega = float(sum(omegas[k] for k in top))
                named = sorted(top) if Omega >= 0.75 else None
                per["groups"].append(dict(j=g["j"], r=g["r"], m=g["m"], in_eight=g["in_eight"], content=pair, smooth=g["value"],
                                          image_dim=int(T.shape[1]), dim_expected=want, leak=leak, gauge_leak=gauge_leak,
                                          Omega=Omega, named_lines=named, lattice=[vals[k] for k in sorted(top)],
                                          omegas_top=sorted(omegas, reverse=True)[:4]))
        per["seconds"] = time.time() - t0
        res["per_s"][f"{s:.2f}"] = per
        log(json.dumps(dict(level=C.level, s=s, B0a=f"{comm:.1e}", B0b=f"{fd:.1e}", rank_G=rankG, secs=round(per["seconds"]),
                            groups=[(g["content"], round(g["smooth"], 5), [round(x, 5) for x in g["lattice"]], round(g["Omega"], 6))
                                    for g in per["groups"]])))
    res["peak_rss_gb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20
    out_rows[C.level] = res


def score(R):
    sc = {}
    r0, r1 = R.get(0), R.get(1)
    gA = json.load(open(HERE / "lattice_measure.json"))
    # B0(f): level 0 against gauntlet A's raw spectrum times the full-precision ratio
    if r0:
        ratio = 4 * r0["star2"][0] / r0["star1"][0]
        dev = 0.0
        for s, per in r0["per_s"].items():
            for pair, cdat in per["contents"].items():
                ref = gA["per_s"][s]["slice"].get(pair, [])
                for a, b in zip(cdat["lines"], ref):
                    dev = max(dev, abs(a - ratio * b) / max(1.0, abs(ratio * b)))
        sc["B0f"] = dict(ratio_full=ratio, max_rel_dev=dev, PASS=bool(dev <= 1e-10))
    for lv, r in ((0, r0), (1, r1)):
        if not r:
            continue
        comm = max(p["B0a_commutation"] for p in r["per_s"].values())
        fd = max(p["B0b_fd"] for p in r["per_s"].values())
        ranks = {s: p["rank_G"] for s, p in r["per_s"].items()}
        dims = all(c["dims_ok"] for p in r["per_s"].values() for c in p["contents"].values())
        leak = max([g["leak"] for p in r["per_s"].values() for g in p["groups"]] or [0])
        gdims = all(g["image_dim"] == g["dim_expected"] for p in r["per_s"].values() for g in p["groups"])
        orth = max(c["orth"] for p in r["per_s"].values() for c in p["contents"].values())
        relres = max(c["relres"] for p in r["per_s"].values() for c in p["contents"].values())
        bnd = max(c["res_bound"] for p in r["per_s"].values() for c in p["contents"].values())
        mirror = 0.0
        for s, t in (("0.20", "0.80"), ("0.35", "0.65"), ("0.50", "0.50")):
            for pair, cd in r["per_s"][s]["contents"].items():
                a, b = pair.split("x")
                other = r["per_s"][t]["contents"].get(f"{b}x{a}")
                if other:
                    for x, y in zip(cd["lines"], other["lines"]):
                        mirror = max(mirror, abs(x - y) / max(1.0, abs(x)))
        sc[f"B0_level{lv}"] = dict(a_commutation=comm, b_fd=fd, c_dims=dims, d_rank=ranks, e_mirror=mirror,
                                   g_leak=leak, g_dims=gdims, h_weights=r["controls"]["B0h_weight_symmetry"],
                                   i_orth=orth, i_relres=relres, i_bound=bnd,
                                   cond_B_max=max(c["condB"] for p in r["per_s"].values() for c in p["contents"].values()),
                                   PASS_h=bool(r["controls"]["B0h_weight_symmetry"] <= 1e-12),
                                   PASS_i=bool(orth <= 1e-10 and relres <= 1e-10 and bnd <= 1e-8))
    stop = any(not sc.get(f"B0_level{lv}", {}).get(k, True) for lv in (0, 1) for k in ("PASS_h", "PASS_i"))
    sc["STOP_before_scoring"] = stop
    if stop or not (r0 and r1):
        return sc
    # B1: naming on level 1
    b1 = {}
    for s, p in r1["per_s"].items():
        if s == "0.00":
            continue
        gated = [g for g in p["groups"] if g["in_eight"]]
        named = all(g["named_lines"] is not None for g in gated)
        used = {}
        for g in gated:
            for k in (g["named_lines"] or []):
                used.setdefault((g["content"], k), 0); used[(g["content"], k)] += 1
        distinct = all(v == 1 for v in used.values())
        order = {}
        by = {}
        for g in gated:
            by.setdefault(g["content"], []).append(g)
        for kc, grp in by.items():
            singles = [g for g in grp if g["m"] == 1 and g["named_lines"] is not None]
            if len(singles) >= 2:
                g2 = sorted(singles, key=lambda g: g["smooth"])
                order[kc] = all(g2[i]["named_lines"][0] < g2[i + 1]["named_lines"][0] for i in range(len(g2) - 1))
        b1[s] = dict(all_named=named, distinct=distinct, order=order,
                     min_Omega=min(g["Omega"] for g in gated))
    sc["B1"] = dict(points=b1, PASS=all(v["all_named"] and v["distinct"] and all(v["order"].values()) for v in b1.values()))
    # B2: the 23 comparisons
    h_ratio_max = r0["h_max"] / r1["h_max"]; h_ratio_mean = r0["h_mean"] / r1["h_mean"]
    comps = []
    for s in ("0.20", "0.35", "0.50"):
        g0 = sorted((g for g in r0["per_s"][s]["groups"] if g["in_eight"]), key=lambda g: g["smooth"])
        g1 = {}
        for g in sorted((g for g in r1["per_s"][s]["groups"] if g["in_eight"]), key=lambda g: g["smooth"]):
            g1.setdefault((g["j"], g["r"]), []).append(g)          # clusters sharing (j, r) are matched in smooth order
        seen = {}
        for g in g0:
            kk = (g["j"], g["r"]); seen[kk] = seen.get(kk, -1) + 1
            lst = g1.get(kk, [])
            h1 = lst[seen[kk]] if seen[kk] < len(lst) else None
            e0 = max(abs(x - g["smooth"]) for x in g["lattice"])
            if h1 is None or h1["named_lines"] is None:
                comps.append(dict(s=s, j=g["j"], r=g["r"], content=g["content"], e0=e0, e1=None, ratio=None, passed=False))
                continue
            e1 = max(abs(x - g["smooth"]) for x in h1["lattice"])
            ratio = e0 / e1 if e1 > 0 else float("inf")
            passed = (e1 <= TAU_ABS) if e0 <= TAU_ABS else (ratio >= TARGET)
            comps.append(dict(s=s, j=g["j"], r=g["r"], content=g["content"], e0=e0, e1=e1, ratio=ratio, passed=passed,
                              p_max=math.log(ratio) / math.log(h_ratio_max) if ratio not in (0, float("inf")) else None,
                              p_mean=math.log(ratio) / math.log(h_ratio_mean) if ratio not in (0, float("inf")) else None))
    npass = sum(c["passed"] for c in comps)
    strict = [c for c in comps if not (c["s"] == "0.50" and c["content"] in ("4sx2", "5x1"))]
    sc["B2"] = dict(h_ratio_max=h_ratio_max, h_ratio_mean=h_ratio_mean, comparisons=comps, n=len(comps), passed=npass,
                    PASS=bool(len(comps) == 23 and npass >= NEED_B2),
                    strict21=dict(n=len(strict), passed=sum(c["passed"] for c in strict)))
    # B3: the midpoint split
    pair1 = [g for g in r1["per_s"]["0.50"]["groups"] if g["m"] == 2]
    if pair1 and pair1[0]["named_lines"] is not None:
        a, b = pair1[0]["lattice"]
        split = abs(b - a)
        unc = 2 * r1["per_s"]["0.50"]["contents"]["3x3"]["res_bound"]
        sc["B3"] = dict(split0=SPLIT0, split1=split, solver_uncertainty=unc, PASS=bool(split <= B3_MAX and unc <= 1e-6))
    else:
        sc["B3"] = dict(split0=SPLIT0, split1=None, PASS=False, note="the (2,1) doublet is not named on level 1")
    # B4: reported
    sc["B4"] = dict(scale_level1_s0=r1["per_s"]["0.00"]["contents"]["1x1"]["lines"][0], smooth=4.0,
                    scale_level0_s0=r0["per_s"]["0.00"]["contents"]["1x1"]["lines"][0],
                    cond_B_max_level1=sc["B0_level1"]["cond_B_max"],
                    lam_max_level1=max(c["lam_max"] for p in r1["per_s"].values() for c in p["contents"].values()),
                    seconds=dict(level0=sum(p["seconds"] for p in r0["per_s"].values()),
                                 level1=sum(p["seconds"] for p in r1["per_s"].values())),
                    peak_rss_gb=dict(level0=r0["peak_rss_gb"], level1=r1["peak_rss_gb"]))
    return sc


def main(out, levels="0,1"):
    def log(msg):
        print(msg, flush=True)
    R = {}
    for lv in [int(x) for x in levels.split(",")]:
        C = Complex(lv)
        run(C, R, log)
        json.dump({str(k): v for k, v in R.items()}, open(out, "w"), indent=1, default=float)
    sc = score(R)
    json.dump(dict(levels={str(k): v for k, v in R.items()}, score=sc), open(out, "w"), indent=1, default=float)
    print(json.dumps(sc, indent=1, default=float)[:6000])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "0,1")
