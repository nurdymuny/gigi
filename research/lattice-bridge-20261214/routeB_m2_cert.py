"""Route B, M2 and M3 (registration amendment 1, item 4): rigorous operator bounds for the Whitney-Wilson matrices of
variant (b) (M1W, KW, CW) by midpoint-radius arithmetic over the inputs' error bounds; then, in every block, certified
bordered-inertia counts for variant (b) at the sweep's sigmas, and certified enclosures of every line below 19.5 for
variant (b) and for the Wilson scheme (counts at lambda -+ delta).

Midpoint-radius: each quantity is a pair (m, r) of floating arrays with |exact - m| <= r elementwise. "Exact" is the same
formula in exact arithmetic on the exact inputs: the points (within dev_P of the floating ones, per coordinate) and the
links (within dev_U per entry, from the interval background; Ad(U) then within 4 dev_U + 2 dev_U^2 per entry, plus the
rounding of ad_batch). Products carry their operands' radii to all orders (one term per nonempty subset of operands),
plus gam(64) times the product of absolute values for the rounding of the midpoint; every radius is a sum of
nonnegative terms, inflated by 1 + 1e-12 to cover its own rounding. The geometry goes through the Gram matrix of edge
vectors (adjugate over determinant; volume by a square root), not QR, and the face logs through the axial vector of
Ad(W0): xi0 = f(s) v with v the axial vector, s = |v| = sin(2 phi), f(s) = arcsin(s)/s increasing (valid when
tr Ad(W0) > 1, i.e. 2 phi < pi/2, checked, and with 1/2 tr W0 > 0, so log in SU(2) and in SO(3) agree).
usage: python3.11 routeB_m2_cert.py OUT.json LEVEL
"""
import itertools
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_m2 as M2                      # noqa: E402
import stageD_level2 as L2                  # noqa: E402
import stageD_square1 as D                  # noqa: E402
import stageD_square1b as Q                 # noqa: E402
import stageD_square1_supplement as SUP     # noqa: E402
import stageD_sweep as SW                   # noqa: E402
import sweep_frob as F                      # noqa: E402
import sweep_irreps as IR                   # noqa: E402

UR = 2.0 ** -53
SAFE = 1.0 + 1e-12
PAIRS, TRIPLES, PERMS = M2.PAIRS, M2.TRIPLES, M2.PERMS
LAMBDA = 19.5
DELTAS = (1e-6, 1e-5, 1e-4, 1e-3)            # candidate half-widths of the line enclosures


def gam(k):
    return k * UR / (1 - k * UR)


G64 = gam(64)


class MR:
    __slots__ = ("m", "r")

    def __init__(self, m, r=None):
        self.m = np.asarray(m, dtype=float)
        self.r = np.zeros(self.m.shape) if r is None else np.array(np.broadcast_to(np.asarray(r, float), self.m.shape))

    def __getitem__(self, k):
        return MR(self.m[k], self.r[k])

    def __add__(self, o):
        m = self.m + o.m
        return MR(m, (self.r + o.r + UR * np.abs(m)) * SAFE)

    def __sub__(self, o):
        m = self.m - o.m
        return MR(m, (self.r + o.r + UR * np.abs(m)) * SAFE)

    def __neg__(self):
        return MR(-self.m, self.r)

    def mul_int(self, k):
        m = k * self.m
        return MR(m, (abs(k) * self.r + UR * np.abs(m)) * SAFE)

    def div_int(self, k):
        m = self.m / k
        return MR(m, (self.r / abs(k) + UR * np.abs(m)) * SAFE)


def stack(xs, axis):
    return MR(np.stack([x.m for x in xs], axis), np.stack([x.r for x in xs], axis))


def ein(spec, *ops):
    mids = [o.m for o in ops]; absm = [np.abs(x) for x in mids]; rads = [o.r for o in ops]
    nz = [bool(np.any(x)) for x in rads]
    mid = np.einsum(spec, *mids, optimize=True)
    rad = G64 * np.einsum(spec, *absm, optimize=True)
    k = len(ops)
    for mask in range(1, 2 ** k):
        if any(((mask >> j) & 1) and not nz[j] for j in range(k)):
            continue
        rad = rad + np.einsum(spec, *[rads[j] if (mask >> j) & 1 else absm[j] for j in range(k)], optimize=True)
    return MR(mid, rad * SAFE)


def mul(a, b):
    return ein("...,...->...", a, b)


def div(a, b):
    assert np.all(np.abs(b.m) > b.r)
    m = a.m / b.m
    return MR(m, ((a.r + np.abs(m) * b.r) / (np.abs(b.m) - b.r) + 2 * UR * np.abs(m)) * SAFE)


def sqrt(a):
    assert np.all(a.m - a.r > 0)
    m = np.sqrt(a.m)
    return MR(m, (a.r / (np.sqrt(a.m - a.r) + m) + 2 * UR * m) * SAFE)


# ------------------------------------------------------------------ geometry
def mr_geometry(Pm, dev_P, T):
    X = MR(Pm[T], dev_P)
    E = X[:, 1:] - MR(np.broadcast_to(X.m[:, :1], X.m[:, 1:].shape), np.broadcast_to(X.r[:, :1], X.m[:, 1:].shape))
    Gm = ein("tka,tla->tkl", E, E)

    def g(i, j):
        return Gm[:, i, j]
    cof = {}
    for i in range(3):
        for j in range(3):
            r1, r2 = [k for k in range(3) if k != i]
            c1, c2 = [k for k in range(3) if k != j]
            mn = mul(g(r1, c1), g(r2, c2)) - mul(g(r1, c2), g(r2, c1))
            cof[(i, j)] = mn if (i + j) % 2 == 0 else -mn
    det = mul(g(0, 0), cof[(0, 0)]) + mul(g(0, 1), cof[(0, 1)]) + mul(g(0, 2), cof[(0, 2)])
    inv = [[div(cof[(j, i)], det) for j in range(3)] for i in range(3)]
    Gg = [[None] * 4 for _ in range(4)]
    for a in range(3):
        for b in range(3):
            Gg[a + 1][b + 1] = inv[a][b]
    for b in range(3):
        col = inv[0][b] + inv[1][b] + inv[2][b]
        Gg[0][b + 1] = -col; Gg[b + 1][0] = -col
    Gg[0][0] = (inv[0][0] + inv[0][1] + inv[0][2]) + (inv[1][0] + inv[1][1] + inv[1][2]) + (inv[2][0] + inv[2][1] + inv[2][2])
    G = stack([stack(row, 1) for row in Gg], 1)              # (nT, 4, 4)
    vol = sqrt(det).div_int(6)
    return G, vol


def mr_whitney(G, vol):
    BC = ein("txz,tyw->txyzw", G, G) - ein("txw,tyz->txyzw", G, G)
    nT = G.m.shape[0]
    zero = MR(np.zeros(nT))

    def lw(a, b):                                            # (1 + delta_ab) as an exact integer weight
        return 2 if a == b else 1
    M1 = [[None] * 6 for _ in range(6)]
    for p, (i, j) in enumerate(PAIRS):
        for q, (k, l) in enumerate(PAIRS):
            br = (G[:, j, l].mul_int(lw(i, k)) - G[:, j, k].mul_int(lw(i, l))) - (G[:, i, l].mul_int(lw(j, k)) - G[:, i, k].mul_int(lw(j, l)))
            M1[p][q] = mul(vol, br).div_int(20)
    M2_ = [[None] * 4 for _ in range(4)]
    for f, (i, j, k) in enumerate(TRIPLES):
        for h, (i2, j2, k2) in enumerate(TRIPLES):
            acc = zero
            for a, b, c in ((i, j, k), (j, k, i), (k, i, j)):
                for a2, b2, c2 in ((i2, j2, k2), (j2, k2, i2), (k2, i2, j2)):
                    acc = acc + BC[:, b, c, b2, c2].mul_int(lw(a, a2))
            M2_[f][h] = mul(vol, acc).div_int(5)
    I = [[[None] * 6 for _ in range(6)] for _ in range(4)]
    for f, (i, j, k) in enumerate(TRIPLES):
        for p, (a1, a2) in enumerate(PAIRS):
            for q, (b1, b2) in enumerate(PAIRS):
                terms = [(a1, b1, a2, b2, 1), (a1, b2, a2, b1, -1), (a2, b1, a1, b2, -1), (a2, b2, a1, b1, 1)]
                acc = zero
                for a, b, c in ((i, j, k), (j, k, i), (k, i, j)):
                    for m_, n_, y, z, sg in terms:
                        kk = int(round(M2.C3[a, m_, n_] * 120))
                        acc = acc + BC[:, b, c, y, z].mul_int(sg * kk)
                I[f][p][q] = mul(vol, acc).div_int(60)
    M1t = stack([stack(row, 1) for row in M1], 1)
    M2t = stack([stack(row, 1) for row in M2_], 1)
    It = stack([stack([stack(row, 1) for row in I[f]], 1) for f in range(4)], 1)
    return M1t, M2t, It


# ------------------------------------------------------------------ twist
def mr_frames(C, adU, rA, T):
    eidx = np.array([[C.eid[(int(t[i]), int(t[j]))] for i, j in PAIRS] for t in T])
    m = np.broadcast_to(np.eye(3), (len(T), 4, 4, 3, 3)).copy(); r = np.zeros(m.shape)
    for p, (i, j) in enumerate(PAIRS):
        m[:, i, j] = adU[eidx[:, p]]; m[:, j, i] = np.transpose(adU[eidx[:, p]], (0, 2, 1))
        r[:, i, j] = rA; r[:, j, i] = rA
    return eidx, MR(m, r)


def xdir(A, x, y):
    return MR(np.broadcast_to(np.eye(3), (A.m.shape[0], 3, 3))) if x < y else -A[:, x, y]


def face_blocks(A, order):
    a, b, c = order
    W = ein("tij,tjk,tkl->til", A[:, a, b], A[:, b, c], A[:, c, a])
    return {(min(a, b), max(a, b)): xdir(A, a, b),
            (min(b, c), max(b, c)): ein("tij,tjk->tik", A[:, a, b], xdir(A, b, c)),
            (min(a, c), max(a, c)): -ein("tij,tjk->tik", W, xdir(A, a, c))}


def carry_R(A, sig):
    b = sig[0]; r = {v: k for k, v in enumerate(sig)}
    return stack([A[:, b, i] if r[i] < r[j] else ein("tij,tjk->tik", A[:, b, j], A[:, j, i]) for (i, j) in PAIRS], 1)


def mr_log_axial(W):
    """xi0 for a batch of rotations Ad(W0) (midpoint-radius), via the axial vector and f(s) = arcsin(s)/s."""
    v = stack([(W[:, 2, 1] - W[:, 1, 2]).div_int(2), (W[:, 0, 2] - W[:, 2, 0]).div_int(2), (W[:, 1, 0] - W[:, 0, 1]).div_int(2)], 1)
    tr = W[:, 0, 0] + W[:, 1, 1] + W[:, 2, 2]
    assert np.all(tr.m - tr.r > 1.0), "a face rotation of angle >= pi/2"
    sm = np.linalg.norm(v.m, axis=1); sr = np.linalg.norm(v.r, axis=1)
    slo = np.maximum((sm - sr) * (1 - 1e-14), 0.0); shi = np.minimum((sm + sr) * (1 + 1e-14), 1.0)
    f = lambda s: np.where(s > 0, np.arcsin(s) / np.where(s > 0, s, 1.0), 1.0)          # noqa: E731
    flo = f(slo) * (1 - 1e-14); fhi = f(shi) * (1 + 1e-14)
    fac = MR(0.5 * (flo + fhi), 0.5 * (fhi - flo) * SAFE + 4 * UR * fhi)
    return ein("t,ti->ti", fac, v)


def cross_mr(v):
    z = MR(np.zeros(v.m.shape[0]))
    rows = [[z, -v[:, 2], v[:, 1]], [v[:, 2], z, -v[:, 0]], [-v[:, 1], v[:, 0], z]]
    return stack([stack(rw, 1) for rw in rows], 1)


def mr_averages(M1t, M2t, It, A):
    nT = M1t.m.shape[0]
    acc1 = MR(np.zeros((nT, 6, 6, 3, 3))); accK = MR(np.zeros((nT, 6, 6, 3, 3))); accC = MR(np.zeros((nT, 6, 6, 3, 3)))
    for sig in PERMS:
        base = sig[0]; rk = {v: k for k, v in enumerate(sig)}
        R = carry_R(A, sig)
        acc1 = acc1 + ein("tpq,tpai,tqaj->tpqij", M1t, R, R)
        Cm = [[MR(np.zeros((nT, 3, 3))) for _ in range(6)] for _ in range(4)]
        Fx = []
        for f, tri in enumerate(TRIPLES):
            order = tuple(sorted(tri, key=lambda v: rk[v]))
            s_f = M2.perm_sign(order)
            carry = A[:, base, order[0]]
            for (x, y), blk in face_blocks(A, order).items():
                Cm[f][PAIRS.index((x, y))] = ein("tij,tjk->tik", carry, blk).mul_int(s_f)
            a, b, c = order
            W = ein("tij,tjk,tkl->til", A[:, a, b], A[:, b, c], A[:, c, a])
            Fx.append(cross_mr(ein("tij,tj->ti", carry, mr_log_axial(W)).mul_int(s_f)))
        CmS = stack([stack(row, 1) for row in Cm], 1)
        accK = accK + ein("tfg,tfpai,tgqaj->tpqij", M2t, CmS, CmS)
        S = -ein("tfpq,tfij->tpqij", It, stack(Fx, 1))
        accC = accC + ein("tpai,tpqab,tqbj->tpqij", R, S, R)
    return acc1.div_int(24), accK.div_int(24), accC.div_int(24)


def mr_assemble(B, idx, n):
    Mm = M2.assemble(B.m, idx, n); Mr = M2.assemble(B.r, idx, n); Ma = M2.assemble(np.abs(B.m), idx, n)
    # M2.assemble returns 0.5 (M + M^T); the exact matrix is symmetric, so this bounds |sym(fl) - exact| with the radii
    # symmetrised the same way, plus the summation (<= 64 contributions per entry) and symmetrisation roundings
    return Mm.tocsr(), (Mr * SAFE + (G64 + 2 * UR) * Ma).tocsr()


def mr_build(C, bg, dev_P, dev_U, chunk=6000, log=print):
    rA = (4 * dev_U + 2 * dev_U ** 2 + 2 * gam(20) * (1 + 4 * dev_U)) * SAFE
    T = M2.tets_of(C)
    n3 = 3 * C.nE
    out = {k: sp.csr_matrix((n3, n3)) for k in ("M1W", "KW", "CW", "M1Wr", "KWr", "CWr")}
    trmin = 1.0
    for c0 in range(0, len(T), chunk):
        Tc = T[c0:c0 + chunk]
        G, vol = mr_geometry(C.P, dev_P, Tc)
        M1t, M2t, It = mr_whitney(G, vol)
        eidx, A = mr_frames(C, bg["adU"], rA, Tc)
        Ul = M2.local_U(bg["U"], eidx)
        for tri in TRIPLES:
            a, b, c = tri
            trmin = min(trmin, float((0.5 * np.einsum("taa->t", Ul[:, a, b] @ Ul[:, b, c] @ Ul[:, c, a]).real).min()))
        B1, BK, BC_ = mr_averages(M1t, M2t, It, A)
        for name, B in (("M1W", B1), ("KW", BK), ("CW", BC_)):
            Mm, Mr = mr_assemble(B, eidx, C.nE)
            out[name] = out[name] + Mm; out[name + "r"] = out[name + "r"] + Mr
        log(f"  midpoint-radius build: tetrahedra {c0 + len(Tc)} of {len(T)}")
    assert trmin > 0.5, trmin
    # summing the chunks: one more rounding per entry
    for name in ("M1W", "KW", "CW"):
        out[name + "r"] = (out[name + "r"] + (len(range(0, len(T), chunk)) * UR) * abs(out[name])) * SAFE
    out["HWb"] = (out["KW"] + out["CW"]).tocsr()
    out["HWbr"] = ((out["KWr"] + out["CWr"]) * SAFE + UR * abs(out["HWb"])).tocsr()
    out["rA"] = rA; out["half_trace_min"] = trmin
    return out


# ------------------------------------------------------------------ certified counts and enclosures
def nnz_cols(X):
    X = X.tocsc()
    return int(np.diff(X.indptr).max()) if X.shape[1] else 0


def nnz_rows(X):
    X = X.tocsr()
    return int(np.diff(X.indptr).max()) if X.shape[0] else 0


def reduced_mass(Op, Opa, Mm, Ma, G, Ga, V, W, chunk=64):
    """V^T Op V, V^T M V, W^T G^T M V and the matching products of absolute values (M a sparse mass), in column chunks."""
    m = V.shape[1]; g = W.shape[1]
    A = np.zeros((m, m)); Bm = np.zeros((m, m)); Cr = np.zeros((g, m))
    aA = np.zeros((m, m)); aB = np.zeros((m, m)); aC = np.zeros((g, m))
    Vt, aVt = V.T.tocsr(), abs(V).T.tocsr(); Wt, aWt = W.T.tocsr(), abs(W).T.tocsr()
    for c0 in range(0, m, chunk):
        Vc = V[:, c0:c0 + chunk].toarray(); aVc = np.abs(Vc)
        A[:, c0:c0 + chunk] = Vt @ (Op @ Vc); aA[:, c0:c0 + chunk] = aVt @ (Opa @ aVc)
        MV = Mm @ Vc; aMV = Ma @ aVc
        Bm[:, c0:c0 + chunk] = Vt @ MV; aB[:, c0:c0 + chunk] = aVt @ aMV
        if g:
            Cr[:, c0:c0 + chunk] = Wt @ (G.T @ MV); aC[:, c0:c0 + chunk] = aWt @ (Ga.T @ aMV)
    return 0.5 * (A + A.T), 0.5 * (Bm + Bm.T), Cr, aA, aB, aC


def problem(A, Bm, Cr, g, eA, eB, eC):
    return dict(A=A, Bm=Bm, Cr=Cr, gm=g, eA=eA, eB=eB, eC=eC)


def lines_of(P):
    Z = sla.null_space(P["Cr"]) if P["gm"] else np.eye(P["A"].shape[0])
    return sla.eigh(Z.T @ P["A"] @ Z, Z.T @ P["Bm"] @ Z, eigvals_only=True) if Z.shape[1] else np.array([])


def enclose(P, lam, below=LAMBDA):
    """Certified enclosures [l - d, l + d] of every line l < below, from counts at both ends; d is the smallest of
    1e-6, 1e-5, 1e-4, 1e-3 that certifies, always below a third of the distance to the neighbouring lines."""
    out = []
    for k, l in enumerate(lam):
        if l >= below:
            break
        gap = min([abs(l - x) for i, x in enumerate(lam) if i != k] + [1.0])
        best = None
        for d in DELTAS:
            if d >= gap / 3:
                break
            lo, hi = SUP.count_detail(P, l - d), SUP.count_detail(P, l + d)
            ok = lo["certified"] and hi["certified"] and lo["count"] <= k and hi["count"] >= k + 1
            best = dict(line=float(l), lo=l - d, hi=l + d, half_width=d, certified=bool(ok), counts=[lo["count"], hi["count"]],
                        margins=[lo["min_abs_eig"] / lo["radius"], hi["min_abs_eig"] / hi["radius"]])
            if ok:
                break
        out.append(best)
    return out


def main(out_path, level):
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    C, pts, dev_P, _, _ = L2.build(level)
    bg = C.background(L2.S)
    dev_U = Q.dev_from_intervals(bg["U"], Q.u0_intervals(C, pts))
    dev_s1, dev_s2, _, _ = L2.weight_devs(C, pts)
    log(f"level {level}: inputs: points {dev_P:.1e}, U {dev_U:.1e}, *1 {dev_s1:.1e}, *2 {dev_s2:.1e}")
    O = mr_build(C, bg, dev_P, dev_U, log=log)
    Of = M2.build(C, bg)
    agree = {k: float(abs(O[k] - Of[k]).max() / abs(Of[k]).max()) for k in ("M1W", "KW", "CW")}
    nb = D.norm2_bound
    dM, dHb = nb(O["M1Wr"]), nb(O["HWbr"])
    nM, nHb = nb(abs(O["M1W"])), nb(abs(O["HWb"]))
    log(f"operators: midpoint vs floating build {agree}; |M1W| <= {nM:.3e}, ||dM1W|| <= {dM:.2e}; |HWb| <= {nHb:.3e}, "
        f"||dHWb|| <= {dHb:.2e}; Ad radius {O['rA']:.1e}; min 1/2 tr W0 {O['half_trace_min']:.6f}")
    # Wilson pieces, as in the sweep
    H = C.hessian(bg); G = C.gauge_map(bg); M1 = C.M1
    dH, _, _ = Q.hess_error(C, bg, dev_U, dev_s2)
    dG, _ = Q.gauge_error(C, dev_U)
    _, _, eps_B, eps_Bs, _ = Q.rep_errors(dev_U, dev_P)
    Habs, Gabs = abs(H), abs(G); Hn, Gn = nb(Habs), nb(Gabs)
    els = [tuple(q) for q in C.C1.P[:120]] if hasattr(C, "C1") else [tuple(q) for q in C.P[:120]]
    Dirr, eD, _ = F.irreps_bounded(els)
    LT = F.link_transports(C, bg); ST = F.site_transports(C)
    pred, sig = SW.smooth_predictions()
    Ma, HbA = abs(O["M1W"]), abs(O["HWb"])
    kOp = nnz_rows(O["HWb"]) + nnz_rows(O["M1W"]) + nnz_rows(G.T) + 64
    blocks = [(a, b) for a in IR.NAMES for b in IR.NAMES if (a in IR.SPINORIAL) == (b in IR.SPINORIAL)]
    res = []
    for al, be in blocks:
        tb = time.time()
        Ea, _, _ = F.real_structure(Dirr[al]); Eb, _, _ = F.real_structure(Dirr[be])
        w = F.j_real_vector(Ea, Eb, Dirr[al].shape[1], Dirr[be].shape[1])
        e2 = max(eD[al], eD[be])
        V, dVe, vi = SW.frob_sparse(LT, C.nE, Dirr[al], Dirr[be], w, eps_B, e2)
        W, dWe, wi = SW.frob_sparse(ST, C.n, Dirr[al], Dirr[be], w, eps_Bs, e2)
        m, g = vi["m"], wi["m"]
        p_ = sorted(pred.get((al, be), []))
        pc = [sum(1 for v in p_ if v < s_) for s_ in sig]
        row = dict(block=f"{al}x{be}", copies=m, gauge_copies=g, smooth=p_, predicted_counts=pc)
        if m == 0:
            row.update(b_counts=[0] * len(sig), b_certified=True, b_match=all(c == 0 for c in pc))
            res.append(row)
            continue
        V = V.tocsr(); W = W.tocsr()
        dV = math.sqrt(vi["nnz"]) * dVe; dW = math.sqrt(max(wi["nnz"], 1)) * dWe
        k1 = nnz_cols(V) + nnz_cols(W) + kOp
        # variant (b)
        A, Bm, Cr, aA, aB, aC = reduced_mass(O["HWb"], HbA, O["M1W"], Ma, G, Gabs, V, W)
        eA = (gam(k1) * nb(aA) + dHb + 2.0 * (nHb + dHb) * math.sqrt(2) * dV) * 1.01
        eB = (gam(k1) * nb(aB) + dM + 2.0 * (nM + dM) * math.sqrt(2) * dV) * 1.01
        eC = ((gam(k1) * nb(aC) if g else 0.0) + dG * nM + Gn * dM + 2.0 * (Gn + dG) * (nM + dM) * math.sqrt(2) * (dV + dW)) * 1.01
        Pb = problem(A, Bm, Cr, g, eA, eB, eC)
        lam_b = lines_of(Pb)
        cb = [SUP.count_detail(Pb, s_) for s_ in sig]
        row.update(b_lines=[float(x) for x in lam_b[lam_b < LAMBDA + 5]], b_counts=[c["count"] for c in cb],
                   b_certified=all(c["certified"] for c in cb), b_match=[c["count"] for c in cb] == pc,
                   b_min_margin=min(c["min_abs_eig"] / c["radius"] for c in cb), b_errors=dict(eA=eA, eB=eB, eC=eC, dV=dV, dW=dW),
                   b_enclosures=enclose(Pb, lam_b))
        # Wilson, as in the sweep
        A, Bm, Cr, aA, aB, aC = SW.reduced(H, Habs, M1, G, Gabs, V, W)
        kA = 3 * int(max(np.diff(V.tocsc().indptr).max(), 1)) + 64
        Hex = Hn + dH
        eA = (gam(kA) * nb(aA) + dH + 2.0 * Hex * math.sqrt(2) * dV) * 1.01
        eB = (gam(kA) * nb(aB) + dev_s1 + 2.0 * float(M1.max() + dev_s1) * math.sqrt(2) * dV) * 1.01
        eC = ((gam(kA) * nb(aC) if g else 0.0) + dG * float(M1.max()) + Gn * dev_s1
              + 2.0 * (Gn + dG) * float(M1.max() + dev_s1) * math.sqrt(2) * (dV + dW)) * 1.01
        Pw = problem(A, Bm, Cr, g, eA, eB, eC)
        lam_w = lines_of(Pw)
        row.update(w_lines=[float(x) for x in lam_w[lam_w < LAMBDA + 5]], w_enclosures=enclose(Pw, lam_w))
        row["seconds"] = time.time() - tb
        res.append(row)
        log(f"{al}x{be}: copies {m}/{g}; (b) counts {row['b_counts']} vs {pc}, certified {row['b_certified']}, min margin "
            f"{row['b_min_margin']:.1e}; enclosures (b) {[(round(e['line'], 6), e['half_width'], e['certified']) for e in row['b_enclosures']]} "
            f"Wilson {[(round(e['line'], 6), e['half_width'], e['certified']) for e in row['w_enclosures']]}; {row['seconds']:.0f}s")
        json.dump(dict(level=str(level), sigma=sig, deltas=DELTAS, blocks=res), open(out_path, "w"), indent=1, default=float)
    S1 = all(r["b_match"] and r["b_certified"] for r in res)
    encl = all(e["certified"] for r in res for k in ("b_enclosures", "w_enclosures") for e in r.get(k, []))
    wmax = max([e["half_width"] for r in res for k in ("b_enclosures", "w_enclosures") for e in r.get(k, [])] + [0.0])
    log(f"M2 gate (variant (b)): certified counts equal the smooth prediction in every block: {S1}; every line below "
        f"{LAMBDA} enclosed in both schemes: {encl} (widest half-width {wmax:g})")
    json.dump(dict(level=str(level), sigma=sig, deltas=DELTAS, blocks=res, M2_gate=S1, enclosures_certified=encl,
                   inputs=dict(dev_P=dev_P, dev_U=dev_U, dev_s1=dev_s1, dev_s2=dev_s2),
                   operators=dict(agree_midpoint_floating=agree, norm_M1W=nM, dM1W=dM, norm_HWb=nHb, dHWb=dHb,
                                  ad_radius=O["rA"], half_trace_min=O["half_trace_min"]),
                   seconds=time.time() - t0), open(out_path, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if sys.argv[2] == "2w" else int(sys.argv[2]))
