"""Stage D, square 1: certify the midpoint doublet (registration: docs/research/lattice-stageD-square1-registration-2026-12-15.md).

Object: the exact weighted-Wilson Hessian on the exact level-L mesh at s = 1/2, restricted to the 3x3 isotypic block of
link fields and to the slice ker(G^T M1). Certified, carrying every rounding step by an explicit bound (IEEE 754:
correctly rounded +, -, *, /, sqrt; generous constants):
  (a) the mirror parities of the doublet's two lines;
  (b) counts of slice eigenvalues of the block below sigma, by bordered inertia, at sigma = 6.0, 40, 79 (and between the
      two lines);
  (c) an upper bound on sin(theta_max) between the lattice pair and the transported smooth subspace (M1 inner product);
  (d) enclosures of the centre error c = (l1 + l2)/2 - 6 and the split d = l2 - l1.
Eigenvalues are enclosed from residuals of the sparse full-space operator (Kahan's theorem, in the M1 geometry), with
the counts assigning each enclosure to exactly one line.
usage: python research/lattice-bridge-20261214/stageD_square1.py OUT.json LEVEL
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
from mpmath import iv
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "research" / "gauge-observer-20261202"))
import stageB_measure as SB    # noqa: E402
import smooth_round as SR      # noqa: E402
import identify as ID          # noqa: E402
import lattice as SQ3          # noqa: E402

S = 0.5
UR = 2.0 ** -53


def gam(k):
    return k * UR / (1 - k * UR)


iv.dps = 50
PHI_I = (1 + iv.sqrt(5)) / 2
EXACT_D = np.array([0.0, 0.5, 1.0, SR.PHI / 2, 1 / (2 * SR.PHI)])
EXACT_I = [iv.mpf(0), iv.mpf(1) / 2, iv.mpf(1), PHI_I / 2, 1 / (2 * PHI_I)]


def lo(x):
    return float(x.a)


def hi(x):
    return float(x.b)


def rad(x):
    a, b = float(x.a), float(x.b)
    return 0.5 * (b - a) * (1 + 1e-12) + 2.0 ** -51 * max(abs(a), abs(b)) + 1e-300


def mid(x):
    return 0.5 * (float(x.a) + float(x.b))


# ------------------------------------------------------------------ exact points as intervals
def exact_points(C):
    els = SR.binary_icosahedral()
    raw = np.array(els, float)
    idx = np.argmin(np.abs(np.abs(raw)[..., None] - EXACT_D), axis=-1)
    V0 = [[(1 if raw[i, k] >= 0 else -1) * EXACT_I[idx[i, k]] for k in range(4)] for i in range(120)]
    if C.level == 0:
        pts = V0
    else:
        Vd = np.sign(raw) * EXACT_D[idx]
        G0 = Vd @ Vd.T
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

        def nrm(v):
            n = iv.sqrt(sum(x * x for x in v))
            return [x / n for x in v]
        mids = [nrm([V0[i][k] + V0[j][k] for k in range(4)]) for i, j in E0]
        cens = [nrm([sum(V0[t][k] for t in tt) for k in range(4)]) for tt in sorted(T0)]
        pts = V0 + mids + cens
    dev = max(abs(C.P[i, k] - mid(pts[i][k])) + rad(pts[i][k]) for i in range(C.n) for k in range(4))
    return pts, dev


def vsub(a, b):
    return [x - y for x, y in zip(a, b)]


def vdot(a, b):
    return sum(x * y for x, y in zip(a, b))


def vscale(a, s):
    return [x * s for x in a]


def vnorm(a):
    return iv.sqrt(vdot(a, a))


def cc_iv(pts):
    """circumcentre of 2..4 points in R^4 within their affine hull (interval Cramer)."""
    p0 = pts[0]
    A = [vsub(p, p0) for p in pts[1:]]
    k = len(A)
    M = [[vdot(A[i], A[j]) for j in range(k)] for i in range(k)]
    rhs = [M[i][i] / 2 for i in range(k)]

    def det(m):
        if len(m) == 1:
            return m[0][0]
        if len(m) == 2:
            return m[0][0] * m[1][1] - m[0][1] * m[1][0]
        return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    D = det(M)
    lam = []
    for i in range(k):
        Mi = [row[:] for row in M]
        for r in range(k):
            Mi[r][i] = rhs[r]
        lam.append(det(Mi) / D)
    c = p0[:]
    for i in range(k):
        c = [x + lam[i] * y for x, y in zip(c, A[i])]
    return c


def gs_remove(v, dirs):
    """remove from v its components along span(dirs) (intervals, Gram-Schmidt)."""
    basis = []
    for d in dirs:
        w = d[:]
        for b in basis:
            w = vsub(w, vscale(b, vdot(w, b)))
        basis.append(vscale(w, 1 / vnorm(w)))
    for b in basis:
        v = vsub(v, vscale(b, vdot(v, b)))
    return v


def sign_iv(x):
    if x.a > 0:
        return 1
    if x.b < 0:
        return -1
    raise ArithmeticError("undecidable sign")


def stars_iv(pts, tets, edge, face):
    """*1 of one link and *2 of one triangle, from the exact points (intervals)."""
    out = {}
    if face is not None:
        f = face
        cf = cc_iv([pts[v] for v in f])
        tot = iv.mpf(0)
        for t in tets:
            if set(f) <= set(t):
                other = [v for v in t if v not in f][0]
                ct = cc_iv([pts[v] for v in t])
                n_ = gs_remove(vsub(pts[other], cf), [vsub(pts[f[1]], pts[f[0]]), vsub(pts[f[2]], pts[f[0]])])
                n_ = vscale(n_, 1 / vnorm(n_))
                tot += vdot(vsub(ct, cf), n_)
        a1, a2 = vsub(pts[f[1]], pts[f[0]]), vsub(pts[f[2]], pts[f[0]])
        area = iv.sqrt(vdot(a1, a1) * vdot(a2, a2) - vdot(a1, a2) ** 2) / 2
        out["star2"] = tot / area
    if edge is not None:
        e = edge
        me = vscale([x + y for x, y in zip(pts[e[0]], pts[e[1]])], iv.mpf(1) / 2)
        u = vsub(pts[e[1]], pts[e[0]]); ul = vnorm(u); u = vscale(u, 1 / ul)
        tot = iv.mpf(0)
        for t in tets:
            if e[0] in t and e[1] in t:
                ct = cc_iv([pts[v] for v in t])
                for f in itertools.combinations(t, 3):
                    if e[0] in f and e[1] in f:
                        cf = cc_iv([pts[v] for v in f])
                        third = [v for v in f if v not in e][0]; fourth = [v for v in t if v not in f][0]
                        a_vec = vsub(cf, me)
                        inf_ = vsub(pts[third], me); inf_ = vsub(inf_, vscale(u, vdot(inf_, u)))
                        sg = sign_iv(vdot(a_vec, inf_))
                        n_ = gs_remove(vsub(pts[fourth], cf), [vsub(pts[f[1]], pts[f[0]]), vsub(pts[f[2]], pts[f[0]])])
                        n_ = vscale(n_, 1 / vnorm(n_))
                        tot += sg * vnorm(a_vec) * vdot(vsub(ct, cf), n_) / 2
        out["star1"] = tot / ul
    return out


def orbits(C, items_kind):
    """Gamma-orbits of links (kind 'e') or triangles (kind 't'), combinatorially."""
    items = C.edges if items_kind == "e" else C.tris
    index = {it: k for k, it in enumerate(items)}
    parent = list(range(len(items)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for side in ("L", "R"):
        for k in range(120):
            vm = C.vmap[side][k]
            for i, it in enumerate(items):
                j = index[tuple(sorted(int(vm[v]) for v in it))]
                a, b = find(i), find(j)
                if a != b:
                    parent[a] = b
    lab = np.array([find(i) for i in range(len(items))])
    return lab


# ------------------------------------------------------------------ the mirror
def mirror_matrix(C, bg):
    inv = np.array([C.idx[SB.key(M.conj().T)] for M in C.Vm])
    rows, cols, vals = [], [], []
    for e, (a, b) in enumerate(C.edges):
        ai, bi = int(inv[a]), int(inv[b])
        Adainv = SQ3.ad(C.Vm[a]).T                                    # Ad(a^-1)
        if ai < bi:
            f = C.eid[(ai, bi)]; Bk = Adainv
        else:
            f = C.eid[(bi, ai)]
            Bk = Adainv @ (-bg["adU"][f].T)                           # X(a^-1, b^-1) = -Ad(U(a^-1,b^-1)) X_st, U(a^-1,b^-1) = U_st^dagger
        for i in range(3):
            for j in range(3):
                rows.append(3 * e + i); cols.append(3 * f + j); vals.append(Bk[i, j])
    return sp.csr_matrix((vals, (rows, cols)), shape=(3 * C.nE, 3 * C.nE))


# ------------------------------------------------------------------ rigorous rounding bounds for the Hessian
def hessian_abs(C, bg, w_abs):
    """Componentwise magnitude assembly: the same sums as SB.Complex.hessian with |factors| and weights w_abs."""
    U = bg["U"]
    tri = np.array(C.tris)
    slots = []
    for (a, b) in ((0, 1), (1, 2), (2, 0)):
        ia, ib = tri[:, a], tri[:, b]
        fwd = ia < ib
        lo_, hi_ = np.where(fwd, ia, ib), np.where(fwd, ib, ia)
        e = np.array([C.eid[(int(p), int(q))] for p, q in zip(lo_, hi_)])
        slots.append((e, fwd))
    TA = [np.abs(t) for t in SB.TAU]
    V0, D1 = [], []
    for (e, fwd) in slots:
        Ua = np.abs(U[e])
        Uda = np.transpose(Ua, (0, 2, 1))
        V0.append(np.where(fwd[:, None, None], Ua, Uda))
        D1.append(np.stack([np.where(fwd[:, None, None], np.einsum("ab,tbc->tac", TA[i], Ua),
                                     np.einsum("tab,bc->tac", Uda, TA[i])) for i in range(3)], 1))
    Wabs = np.einsum("tab,tbc,tcd->tad", V0[0], V0[1], V0[2])
    diag = (w_abs / 8) * np.einsum("taa->t", Wabs)
    rows, cols, vals = [], [], []
    for k in range(3):
        e = slots[k][0]
        for i in range(3):
            rows.append(3 * e + i); cols.append(3 * e + i); vals.append(diag)
    for (k, l) in ((0, 1), (0, 2), (1, 2)):
        if (k, l) == (0, 1):
            v = np.einsum("tiab,tjbc,tca->tij", D1[0], D1[1], V0[2])
        elif (k, l) == (0, 2):
            v = np.einsum("tiab,tbc,tjca->tij", D1[0], V0[1], D1[2])
        else:
            v = np.einsum("tab,tibc,tjca->tij", V0[0], D1[1], D1[2])
        v = 0.5 * v * w_abs[:, None, None]
        ek, el = slots[k][0], slots[l][0]
        for i in range(3):
            for j in range(3):
                rows.append(3 * ek + i); cols.append(3 * el + j); vals.append(v[:, i, j])
                rows.append(3 * el + j); cols.append(3 * ek + i); vals.append(v[:, i, j])
    Habs = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(3 * C.nE, 3 * C.nE))
    return 0.5 * (Habs + Habs.T)


def norm2_bound(E):
    """||E||_2 <= sqrt(||E||_1 ||E||_inf) for a nonnegative (sparse or dense) matrix."""
    if sp.issparse(E):
        r = float(np.abs(E).sum(1).max()); c = float(np.abs(E).sum(0).max())
    else:
        r = float(np.abs(E).sum(1).max()); c = float(np.abs(E).sum(0).max())
    return math.sqrt(r * c) * (1 + 1e-12)


def chunked_tdot(X, Y, chunks=192):
    """X^T Y with the sum over rows split into chunks (error <= (gamma_{n/chunks} + gamma_chunks) |X|^T |Y|)."""
    n = X.shape[0]
    edges = np.linspace(0, n, chunks + 1).astype(int)
    out = np.zeros((X.shape[1], Y.shape[1]))
    for a, b in zip(edges[:-1], edges[1:]):
        out += X[a:b].T @ Y[a:b]
    return out, gam(int(math.ceil(n / chunks)) + 2) + gam(chunks + 2)


def site_proj(C, side, rho, X):
    X3 = X.reshape(C.n, 3, -1)
    chi = C.irr[rho]; d = C.dims[rho]
    Y = np.zeros_like(X3)
    for k in range(120):
        c = chi[C.cls[k]]
        if c == 0:
            continue
        vm = C.vmap[side][k]
        CX = X3 if side == "L" else np.einsum("ij,ejm->eim", C.adA[k], X3)
        Z = np.empty_like(X3); Z[vm] = CX
        Y += c * Z
    return (d / 120.0) * Y.reshape(X.shape)


def main(out, level):
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)   # noqa: E731
    C = SB.Complex(level)
    bg = C.background(S)
    content = (json.load(open(HERE / "lattice_content.json")) if level == 0 else json.load(open(HERE / "stageB_complex.json"))["content"])
    mL, mG = content["link"]["3x3"], content["gauge"].get("3x3", 0)
    log(f"level {level}: {C.n} points, {C.nE} links; 3x3 block: {mL} link copies, {mG} gauge copies")
    budget = {}
    # ---- exact points, weights by orbit, background U: interval enclosures and the deviations of the double copies
    pts, dev_P = exact_points(C)
    hull = ConvexHull(C.P)
    tets = [tuple(sorted(int(v) for v in s)) for s in hull.simplices]
    lab_e, lab_t = orbits(C, "e"), orbits(C, "t")
    dev_s1 = dev_s2 = 0.0
    for o in np.unique(lab_e):
        members = np.where(lab_e == o)[0]
        e = C.edges[members[0]]
        st = stars_iv(pts, [t for t in tets if e[0] in t and e[1] in t], e, None)["star1"]
        dev_s1 = max(dev_s1, float(np.abs(C.star1[members] - mid(st)).max()) + rad(st))
    for o in np.unique(lab_t):
        members = np.where(lab_t == o)[0]
        f = C.tris[members[0]]
        st = stars_iv(pts, [t for t in tets if set(f) <= set(t)], None, f)["star2"]
        dev_s2 = max(dev_s2, float(np.abs(C.star2[members] - mid(st)).max()) + rad(st))
    budget.update(points=dev_P, star1=dev_s1, star2=dev_s2, link_orbits=int(len(np.unique(lab_e))),
                  tri_orbits=int(len(np.unique(lab_t))))
    log(f"weights by orbit: |*1 - exact| <= {dev_s1:.1e}, |*2 - exact| <= {dev_s2:.1e}, points {dev_P:.1e}")
    dev_U = 0.0
    for e, (x, y) in enumerate(C.edges):
        px, py = pts[x], pts[y]
        # h = conj(x) * y (Hamilton product), U = (1 + h)/|1 + h|
        a0, b0, c0, d0 = px[0], -px[1], -px[2], -px[3]
        a1, b1, c1, d1 = py
        h = [a0 * a1 - b0 * b1 - c0 * c1 - d0 * d1, a0 * b1 + b0 * a1 + c0 * d1 - d0 * c1,
             a0 * c1 - b0 * d1 + c0 * a1 + d0 * b1, a0 * d1 + b0 * c1 - c0 * b1 + d0 * a1]
        q = [h[0] + 1, h[1], h[2], h[3]]
        n_ = iv.sqrt(sum(t * t for t in q))
        q = [t / n_ for t in q]
        Uq = [[(q[0], q[1]), (q[2], q[3])], [(-q[2], q[3]), (q[0], -q[1])]]     # q2m layout: [[a+ib, c+id], [-c+id, a-ib]]
        for r_ in range(2):
            for c_ in range(2):
                re_, im_ = Uq[r_][c_]
                z = bg["U"][e, r_, c_]
                dev_U = max(dev_U, abs(z.real - mid(re_)) + rad(re_) + abs(z.imag - mid(im_)) + rad(im_))
    budget["U"] = dev_U
    log(f"background U (s = 1/2): |U - exact| <= {dev_U:.1e} per entry")
    # ---- H, G, M1 and their rigorous error bounds
    H = C.hessian(bg)
    G = C.gauge_map(bg)
    M1 = C.M1
    w = C.w
    Habs = hessian_abs(C, bg, np.abs(w))
    # per entry: assembly rounding (complex products, accumulation over <= 64 terms) + propagation of |dU| (each of the
    # three factors perturbed by <= 2 dU per entry, factors' entries <= 1) + propagation of |dw| = 4 |d*2|
    H1 = hessian_abs(C, bg, np.ones_like(w))
    dU_rel = 3 * 2 * 2 * dev_U * 4                                      # generous: 3 factors, 2x2 sums, |tau| <= 1/2 ... x4
    EH = (gam(64) + dU_rel) * Habs + (4 * dev_s2) * H1
    dH = norm2_bound(EH) + gam(4) * norm2_bound(Habs)                   # + symmetrisation
    dG = (8 * dev_U + gam(16)) * math.sqrt(3 * 2) + gam(4)             # |d Ad(U)| <= 8 dU + rounding; <= 2 blocks per row
    dM = dev_s1
    Hn = norm2_bound(abs(H))
    budget.update(H_norm=Hn, dH=dH, dG=dG, dM1=dM)
    log(f"||H|| <= {Hn:.2f}; ||H - H_exact|| <= {dH:.1e}; ||G - G_exact|| <= {dG:.1e}; ||M1 - M1_exact|| <= {dM:.1e}")
    # ---- the mirror: controls
    Mir = mirror_matrix(C, bg)
    rng = np.random.default_rng(7)
    Xr = rng.standard_normal((3 * C.nE, 4))
    mir_ctrl = dict(involution=float(np.abs(Mir @ (Mir @ Xr) - Xr).max()),
                    commutes_H=float(np.abs(Mir @ (H @ Xr) - H @ (Mir @ Xr)).max() / np.abs(H @ Xr).max()),
                    commutes_M1=float(np.abs(Mir @ (M1[:, None] * Xr) - M1[:, None] * (Mir @ Xr)).max()))
    budget["mirror_controls"] = mir_ctrl
    log(f"mirror controls: {mir_ctrl}")
    # ---- the 3x3 block: link basis V and gauge basis W
    m = 9 * mL
    X = rng.standard_normal((3 * C.nE, m + 6))
    Y = C.apply_proj("L", "3", C.apply_proj("R", "3", X, bg["adU"]), bg["adU"])
    Uq_, sv, _ = np.linalg.svd(Y, full_matrices=False)
    assert sv[m - 1] > 1e-6 * sv[0] and sv[m] < 1e-8 * sv[0], (sv[m - 1], sv[m])
    V = Uq_[:, :m]
    PV = C.apply_proj("L", "3", C.apply_proj("R", "3", V, bg["adU"]), bg["adU"])
    rV = float(np.linalg.norm(V - PV, 2))
    # projector rounding: 2 x 120 applications, |chi| <= 3, blocks exact up to (8 dU + gamma) -> crude, generous
    dP = 2 * 9 * (8 * dev_U + gam(32)) + 2 * gam(240)
    dV = rV + 2 * dP                                                    # sin angle(span V, exact block) <= dV
    gm = 9 * mG
    Xs = rng.standard_normal((3 * C.n, gm + 6))
    Ys = site_proj(C, "L", "3", site_proj(C, "R", "3", Xs))
    Us_, svs, _ = np.linalg.svd(Ys, full_matrices=False)
    assert svs[gm - 1] > 1e-6 * svs[0] and svs[gm] < 1e-8 * svs[0]
    Wb = Us_[:, :gm]
    rW = float(np.linalg.norm(Wb - site_proj(C, "L", "3", site_proj(C, "R", "3", Wb)), 2))
    dW = rW + 2 * (2 * 9 * gam(32) + 2 * gam(240))
    budget.update(block_dim=m, gauge_dim=gm, dV=dV, dW=dW)
    log(f"block basis: {m} dims, sin angle to the exact block <= {dV:.1e}; gauge block {gm} dims, <= {dW:.1e}")
    # ---- reduced matrices and their error radii
    HV = H @ V
    A, gA = chunked_tdot(V, HV)
    MV = M1[:, None] * V
    Bm, gB = chunked_tdot(V, MV)
    GtMV = G.T @ MV
    Cr, gC = chunked_tdot(Wb, GtMV)
    A = 0.5 * (A + A.T); Bm = 0.5 * (Bm + Bm.T)
    absV = np.abs(V)
    AbsA, _ = chunked_tdot(absV, abs(H) @ absV)
    AbsB, _ = chunked_tdot(absV, M1[:, None] * absV)
    AbsC, _ = chunked_tdot(np.abs(Wb), abs(G.T) @ (M1[:, None] * absV))
    Hex = Hn + dH
    eA = (gA + gam(48)) * norm2_bound(AbsA) * 1.01 + dH + 2.0 * Hex * (math.sqrt(2) * dV) * 1.01
    eB = gB * norm2_bound(AbsB) * 1.01 + dM + 2.0 * float(M1.max() + dM) * (math.sqrt(2) * dV) * 1.01
    Gn = norm2_bound(abs(G))
    eC = gC * norm2_bound(AbsC) * 1.01 + (dG * float(M1.max()) + Gn * dM) + 2.0 * (Gn + dG) * float(M1.max() + dM) * math.sqrt(2) * (dV + dW) * 1.01
    budget.update(eA=eA, eB=eB, eC=eC)
    log(f"reduced error radii: A {eA:.1e}, B {eB:.1e}, C {eC:.1e}")
    sC = np.linalg.svd(Cr, compute_uv=False)
    assert sC[-1] > 10 * eC, "constraint not certified full rank"
    # ---- the constrained reduced problem: lines
    _, svA, VtA = np.linalg.svd(Cr, full_matrices=True)
    Z = VtA[gm:].T
    lam, Uv = sla.eigh(Z.T @ A @ Z, Z.T @ Bm @ Z)
    lines = [float(lam[k * 9:(k + 1) * 9].mean()) for k in range(len(lam) // 9)]
    log(f"block lines (computed): {[round(x, 6) for x in lines[:5]]} ...")

    # ---- (b) bordered inertia counts, certified
    def count(sigma):
        K = np.block([[A - sigma * Bm, Cr.T], [Cr, np.zeros((gm, gm))]])
        mu, Q = np.linalg.eigh(K)
        R = K @ Q - Q * mu
        eR = norm2_bound(np.abs(R)) + gam(len(K) + 2) * norm2_bound(np.abs(K)) * float(np.abs(Q).sum(0).max())
        eO = float(np.abs(Q.T @ Q - np.eye(len(K))).max()) * len(K)
        radius = (eR + norm2_bound(np.abs(K)) * eO) * (1 + eO) + eA + abs(sigma) * eB + 2 * eC
        gapz = float(np.abs(mu).min())
        ok = gapz > radius
        return dict(sigma=sigma, count=int((mu < 0).sum()) - gm, certified=bool(ok), min_abs_eig=gapz, radius=radius)
    counts = [count(sg) for sg in (6.0, 40.0, 79.0, 0.5 * (lines[0] + lines[1]))]
    for c_ in counts:
        log(f"count(sigma = {c_['sigma']:.6f}) = {c_['count']}  certified {c_['certified']}  (min |eig| {c_['min_abs_eig']:.2e} vs radius {c_['radius']:.2e})")

    # ---- (d) enclosures from full-space residuals (Kahan, M1 geometry) for the doublet's two lines
    full = V @ (Z @ Uv[:, :18])                                         # 18 full-space vectors, M1-orthonormal (approximately)
    GMG = (G.T @ (M1[:, None] * G.toarray())) if C.n <= 200 else (G.T @ sp.diags(M1) @ G).toarray()
    ev_GMG = np.linalg.eigvalsh(GMG)
    lmin_GMG = 0.5 * float(ev_GMG.min())                                  # safe lower bound (computed min >> its errors)
    assert ev_GMG.min() > 1e3 * (gam(len(GMG)) * float(np.abs(GMG).sum(1).max()) + 2 * Gn * dG * float(M1.max()) + Gn ** 2 * dM)
    encl = []
    Xlines = []
    for k in range(2):
        Xk = full[:, 9 * k:9 * (k + 1)]
        Gram = Xk.T @ (M1[:, None] * Xk)
        ev, evec = np.linalg.eigh(Gram)
        Xk = Xk @ evec @ np.diag(ev ** -0.5) @ evec.T                   # M1-orthonormal to rounding
        Theta = Xk.T @ (H @ Xk); Theta = 0.5 * (Theta + Theta.T)
        th, tv = np.linalg.eigh(Theta)
        R = H @ Xk - (M1[:, None] * Xk) @ Theta
        eta = float(np.linalg.norm(R / np.sqrt(M1)[:, None], 2))       # ||R||_{M1^-1, 2}
        # rounding of R: sparse rows (<= 48 terms) and the 9-term combination; propagated to the M1^-1 norm
        absR = abs(H) @ np.abs(Xk) + (M1[:, None] * np.abs(Xk)) @ np.abs(Theta)
        eta_rnd = gam(64) * float(np.linalg.norm(absR / np.sqrt(M1)[:, None], 2))
        orth = float(np.abs(Xk.T @ (M1[:, None] * Xk) - np.eye(9)).max()) * 9
        # distance of the vectors to the exact block slice: block basis, and the slice constraint residual
        slice_res = float(np.linalg.norm(G.T @ (M1[:, None] * Xk), 2))
        Xn2 = 1.0 / math.sqrt(float(M1.min()))                          # ||X||_2 for M1-orthonormal X
        slice_res += (dG * float(M1.max()) + Gn * dM) * Xn2 * 3            # exact G, M1 instead of the double copies
        dX = (math.sqrt(2) * dV * math.sqrt(float(M1.max())) * Xn2       # M1-distance to the exact block
              + slice_res / math.sqrt(lmin_GMG))                          # M1-distance to the exact slice
        # perturbation of the residual bound by exact-operator data and vector displacement (M1 geometry)
        Hscale = float(np.linalg.norm(H @ Xk / np.sqrt(M1)[:, None], 2)) + abs(th).max()
        eta_tot = (eta + eta_rnd + dH / float(M1.min()) * 1.01 + (abs(th).max() * dM / float(M1.min()))
                   + 2 * dX * (Hex / float(M1.min()) + abs(th).max()) + gam(64) * abs(th).max()) * (1 + orth) * 1.01
        encl.append(dict(rho=float(th.mean()), theta_spread=float(np.ptp(th)), eta=eta, eta_round=eta_rnd, dX=dX,
                         radius=eta_tot, interval=[float(th.min()) - eta_tot, float(th.max()) + eta_tot]))
        Xlines.append(Xk)
        log(f"line {k + 1}: rho {th.mean():.12f}, residual {eta:.2e}, certified radius {eta_tot:.2e}")
    disjoint = encl[0]["interval"][1] < encl[1]["interval"][0]
    smid = counts[3]["sigma"]
    assigned = bool(all(counts[i]["certified"] for i in (0, 1, 3)) and [counts[i]["count"] for i in (0, 1, 3)] == [0, 18, 9]
                    and encl[0]["interval"][0] > 6.0 and encl[0]["interval"][1] < smid < encl[1]["interval"][0]
                    and encl[1]["interval"][1] < 40.0)
    l1, l2 = encl[0]["interval"], encl[1]["interval"]
    cen = [0.5 * (l1[0] + l2[0]) - 6.0, 0.5 * (l1[1] + l2[1]) - 6.0]
    spl = [l2[0] - l1[1], l2[1] - l1[0]]

    # ---- (a) parities
    par = []
    for k in range(2):
        Xk = Xlines[k]
        eps = float(np.trace(Xk.T @ (M1[:, None] * (Mir @ Xk)))) / 3
        gap_k = (l2[0] - l1[1]) if k == 0 else (l2[0] - l1[1])
        sin_k = min(1.0, (encl[k]["radius"] + encl[k]["eta"]) / max(gap_k, 1e-300))
        par.append(dict(trace_over_3=eps, error_bound=6 * sin_k, parity=int(round(eps)),
                        certified=bool(abs(eps - round(eps)) + 6 * sin_k < 0.5 and abs(round(eps)) == 1)))
        log(f"line {k + 1}: mirror trace/3 = {eps:+.9f} (error <= {6 * sin_k:.1e})")

    # ---- (c) the angle to the transported smooth subspace
    grp = [g for g in ID.smooth_groups(S, (1, 1, 1)) if g["j"] == 2 and abs(g["r"] - 1) < 1e-9][0]
    T = SB.image(C, S, 2, grp["vecs"], bg)
    Zfull = V @ Z
    BZ = Zfull.T @ (M1[:, None] * Zfull)
    Ts = Zfull @ np.linalg.solve(BZ, Zfull.T @ (M1[:, None] * T))      # M1-orthogonal projection onto the block slice
    Gt = Ts.T @ (M1[:, None] * Ts)
    gw, gv = np.linalg.eigh(Gt)
    Tq = Ts @ gv[:, -18:] @ np.diag(gw[-18:] ** -0.5)
    Xp = np.hstack(Xlines)
    sv_ = np.linalg.svd(Xp.T @ (M1[:, None] * Tq), compute_uv=False)
    sin_comp = math.sqrt(max(0.0, 1 - float(sv_.min()) ** 2))
    # the next eigenvalue of the block above the pair: >= 79 if count(79) = 18 is certified, else >= 40 (count(40) = 18)
    next_lb = 79.0 if (counts[2]["certified"] and counts[2]["count"] == 18) else (40.0 if (counts[1]["certified"] and counts[1]["count"] == 18) else float("nan"))
    gap_pair = next_lb - l2[1]
    sin_pair = (max(encl[0]["radius"], encl[1]["radius"]) * math.sqrt(2)) / gap_pair
    dZ = eC / float(sC[-1])                                              # the computed slice of the block vs the exact one
    sin_img = 1e-12 + 2 * (dV + dZ) * math.sqrt(float(M1.max() / M1.min()))  # quadrature (Bernstein ~1e-45), rounding, block, slice
    sin_bound = sin_comp + sin_pair + sin_img + 1e-12
    log(f"angle: computed sin(theta_max) = {sin_comp:.6f}; certified bound {sin_bound:.6f}")

    res = dict(level=level, s=S, block=dict(link_copies=mL, gauge_copies=mG, lines=lines[:8]),
               budget=budget, counts=counts, enclosures=encl, disjoint=bool(disjoint), lines_assigned=assigned,
               centre_error=cen, split=spl, parities=par,
               angle=dict(sin_computed=sin_comp, sin_pair_to_exact=sin_pair, sin_image=sin_img, bound=sin_bound,
                          cosines=[float(x) for x in sv_]),
               seconds=time.time() - t0)
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(json.dumps(dict(counts=[(c_["sigma"], c_["count"], c_["certified"]) for c_ in counts], disjoint=disjoint, assigned=assigned,
                          centre_error=cen, split=spl, parities=[(p["parity"], p["certified"]) for p in par],
                          angle_bound=sin_bound), indent=1, default=float))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
