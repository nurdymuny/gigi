"""Route B, L1 step 2: the scheme's error against the exact Hessian on Whitney fields.
Registration: docs/research/lattice-routeB-L1-crime-registration-2026-12-17.md (a50a9ac0) and its Amendment 1.

For every tetrahedron t of a mesh, midpoint-radius enclosures (every rounding included) of
- the scheme's local blocks of variant (c), before assembly, from the certified builder with the pinned binary64 rule
  (routeB_m2c_cert.mr_metric_masses, routeB_m2_cert.mr_frames and mr_averages): S_t (energy, k_average + cw_average)
  and M_t (mass, m1_average);
- the exact forms on the Whitney field w(X) = sum_e X_e W_e carried to the sphere by radial projection: A_t (the
  Hessian energy |d_A w|^2 + <F, [w ^ w]>), N_t (|d_A w|^2 + |w|^2) and L_t (|w|^2), by tensor Gauss-Legendre in
  collapsed coordinates, with the rule's nodes and weights enclosed by interval Newton in exact rational arithmetic and
  the remainder bounded one coordinate at a time (telescoped, collapsed Jacobian included, the complexified
  denominator certified uniformly in the other two coordinates).
Then eps_t and mu_t are certified by verified inertia on eps N_t -+ (S_t - A_t) and mu L_t -+ (M_t - L_t), and the
worst cells get certified lower bounds from enclosed Rayleigh quotients.

usage:
  python3.11 routeB_L1_crime.py part MESH S LO HI OUT.npz      tetrahedra LO..HI-1 of MESH at s = S
  python3.11 routeB_L1_crime.py launch OUT_DIR JOBS             every part of the registered runs, JOBS at a time
  python3.11 routeB_L1_crime.py gates OUT.json                  W0, W1, W5 and the global sums for W3
  python3.11 routeB_L1_crime.py combine OUT_DIR GATES.json OUT.json
"""
import json
import math
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_L1 as L                       # noqa: E402
import routeB_L1_global as LG               # noqa: E402
import routeB_m2 as M2                      # noqa: E402
import routeB_m2_cert as CE                 # noqa: E402
import routeB_m2c as MC                     # noqa: E402
import routeB_m2c_cert as CC                # noqa: E402
import routeB_newchart as NC                # noqa: E402
import routeB_R1 as R1                      # noqa: E402
import stageD_level2 as L2                  # noqa: E402
import stageD_square1 as D                  # noqa: E402
import stageD_square1b as Q                 # noqa: E402

from routeB_m2_cert import MR, ein, div, sqrt, UR, SAFE  # noqa: E402

PAIRS, TRIPLES = M2.PAIRS, M2.TRIPLES
MESHES = ("0", "1", "2w", "1m", "2wm")
N_RULE = {"0": 12, "1": 8, "1m": 8, "2w": 6, "2wm": 7}        # Amendment 1 (registered 8, 8, 8, 5, 5)
PUSHES = (1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1.0)
TOP = 12                                                       # cells per part given a Rayleigh-quotient lower bound
W3_SEED = 20261217

EPS3 = np.zeros((3, 3, 3))
for _i, _j, _k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
    EPS3[_i, _j, _k], EPS3[_i, _k, _j] = 1.0, -1.0
EPS4 = np.zeros((4, 4, 4, 4))
for _p in M2.PERMS:
    EPS4[_p] = M2.perm_sign(_p)

# theta~(x, v) = coords(qm(x)^dag qm(v)), bilinear with exact integer coefficients (TH[i, alpha, beta])
_E4 = np.eye(4)
TH = np.array([[L.coords(np.conj(L.qm(_E4[a])).T @ L.qm(_E4[b])) for b in range(4)] for a in range(4)]).transpose(2, 0, 1)
assert set(np.unique(TH)) <= {-2.0, 0.0, 2.0}
KAPPA = math.sqrt(3) * 2.0              # |theta~(x, v)| <= KAPPA |x| |v|: each TH_i is 2 x a signed permutation, Cauchy-Schwarz

DLX = MC.DL                                                    # d lambda_v in collapsed-free xi coordinates, exact integers
DP = np.array([2 * np.cross(DLX[i], DLX[j]) for i, j in PAIRS])   # dual vectors of dW_p, exact integers
B0 = np.einsum("pc,kj->ckpj", DP, np.eye(3))                    # (3, 3, 6, 3): [c, k, p, j]


def mr_zero(shape):
    return MR(np.zeros(shape))


def sym(A):
    """The symmetric part of a batch of square MR matrices (exact blocks are symmetric, or only their form is used)."""
    m = 0.5 * (A.m + np.swapaxes(A.m, -1, -2))
    r = (0.5 * (A.r + np.swapaxes(A.r, -1, -2)) + UR * np.abs(m)) * SAFE
    return MR(m, r)


def up(fr):
    return CC.up(fr)


# ------------------------------------------------------------------ the rule: Gauss-Legendre by interval Newton
def legendre(N):
    P0, P1 = [Fraction(1)], [Fraction(0), Fraction(1)]
    for n in range(1, N):
        xP = [Fraction(0)] + P1
        Pm = P0 + [Fraction(0)] * (len(xP) - len(P0))
        P0, P1 = P1, [((2 * n + 1) * a - n * b) / (n + 1) for a, b in zip(xP, Pm)]
    return P1


def peval(c, x):
    acc = Fraction(0)
    for a in reversed(c):
        acc = acc * x + a
    return acc


def pival(c, lo, hi):
    """Interval Horner in exact rationals: an enclosure of {p(x) : lo <= x <= hi}."""
    a_lo = a_hi = Fraction(0)
    for a in reversed(c):
        pr = (a_lo * lo, a_lo * hi, a_hi * lo, a_hi * hi)
        a_lo, a_hi = min(pr) + a, max(pr) + a
    return a_lo, a_hi


def outward(lo, hi, bits=140):
    s = 2 ** bits
    return Fraction(math.floor(lo * s), s), Fraction(math.ceil(hi * s), s)


def gauss_rule(N):
    """Nodes and weights of the N-point Gauss-Legendre rule on [0, 1] as MR balls, every node proved by interval Newton
    (unique root of P_N in its interval) in exact rational arithmetic; weights 1 / ((1 - x^2) P_N'(x)^2) enclosed."""
    from scipy.special import roots_legendre
    c = legendre(N)
    dc = [k * c[k] for k in range(1, len(c))]
    xf, _ = roots_legendre(N)
    nodes, weights = [], []
    for x0 in xf:
        lo, hi = outward(Fraction(float(x0)) - Fraction(1, 10 ** 12), Fraction(float(x0)) + Fraction(1, 10 ** 12))
        proved = False
        for _ in range(12):
            m = (lo + hi) / 2
            d_lo, d_hi = pival(dc, lo, hi)
            assert d_lo > 0 or d_hi < 0, "P_N' changes sign on the node interval"
            pm = peval(c, m)
            n1, n2 = sorted((m - pm / d_lo, m - pm / d_hi))
            if lo < n1 and n2 < hi:
                proved = True
            lo, hi = outward(max(lo, n1), min(hi, n2))
            if hi - lo < Fraction(1, 2 ** 120):
                break
        assert proved, "interval Newton did not prove the node"
        d_lo, d_hi = pival(dc, lo, hi)
        sq = sorted((d_lo * d_lo, d_hi * d_hi))
        x2 = sorted((lo * lo, hi * hi))
        if lo < 0 < hi:
            x2[0] = Fraction(0)
        w_lo, w_hi = 1 / ((1 - x2[0]) * sq[1]), 1 / ((1 - x2[1]) * sq[0])   # on [0, 1]: half of 2 / ((1 - x^2) P'^2)
        nodes.append(((lo + 1) / 2, (hi + 1) / 2))
        weights.append((w_lo, w_hi))

    def ball(iv_):
        a, b = iv_
        cm = (a + b) / 2
        m = float(cm)
        return m, up(max(abs(b - Fraction(m)), abs(Fraction(m) - a)))
    u = [ball(v) for v in nodes]
    w = [ball(v) for v in weights]
    tot_lo = sum(v[0] for v in weights); tot_hi = sum(v[1] for v in weights)
    assert tot_lo <= 1 <= tot_hi, "weights do not sum to 1"
    return MR([a for a, _ in u], [r for _, r in u]), MR([a for a, _ in w], [r for _, r in w])


# ------------------------------------------------------------------ meshes, exact inputs, backgrounds
def mesh_for(name):
    """The mesh object and its sorted tetrahedra (the same constructions as the count and mass receipts)."""
    if name == "0":
        from scipy.spatial import ConvexHull
        C = L2.SB.Complex(0)
        C.tets = np.unique(np.sort(ConvexHull(C.P).simplices, axis=1), axis=0)
    elif name in ("1", "2w"):
        C, _ = L.mesh(name)
    else:
        C, _, _ = R1.make_mesh(name.split("m")[0], True)
    return C, M2.tets_of(C)


def exact_points(name, C):
    """Interval enclosures of the exact vertices and dev_P >= |binary64 point - exact point| (componentwise).
    Levels 0, 1 and V2w: the pinned construction's exact points (as stageD_level2.build). Moved meshes: the binary64
    points are the exact geometry (dev_P = 0); the intervals are their radial projections, for the transports."""
    if name in ("0", "1"):
        pts, dev = D.exact_points(C)
    elif name == "2w":
        pts1, _ = D.exact_points(C.C1)
        pts = list(pts1)
        for (i, j) in C.C1.edges:
            ti, tj = L2.ptype(i), L2.ptype(j)
            if ti == tj:
                v = [pts1[i][k] + pts1[j][k] for k in range(4)]
            else:
                (a_, ta), (b_, tb) = sorted(((i, ti), (j, tj)), key=lambda z: "VEC".index(z[1]))
                al = L2.iv.mpf(L2.ALPHA_V2W[(ta, tb)])
                v = [(1 - al) * pts1[a_][k] + al * pts1[b_][k] for k in range(4)]
            n_ = L2.iv.sqrt(sum(x * x for x in v))
            pts.append([x / n_ for x in v])
        dev = max(abs(C.P[i, k] - D.mid(pts[i][k])) + D.rad(pts[i][k]) for i in range(C.n) for k in range(4))
    else:
        pts = []
        for p in C.P:
            v = [L2.iv.mpf(float(t)) for t in p]
            n_ = L2.iv.sqrt(sum(t * t for t in v))
            pts.append([t / n_ for t in v])
        dev = 0.0
    return pts, float(dev)


def prep(out_path, names=MESHES):
    """dev_P and dev_U for every mesh at s = 1/2 (and s = 0 on levels 0 and 1, where U = I exactly)."""
    t0 = time.time()
    res = json.load(open(out_path)) if Path(out_path).exists() else {}
    for name in names:
        C, T = mesh_for(name)
        pts, dev_P = exact_points(name, C)
        bg = C.background(0.5)
        dev_U = Q.dev_from_intervals(bg["U"], Q.u0_intervals(C, pts))
        bg0 = C.background(0.0)
        exact_I = bool(np.all(bg0["U"] == np.eye(2)) and np.all(bg0["adU"] == np.eye(3)))
        res[name] = dict(dev_P=dev_P, dev_U=float(dev_U), dev_U_s0=0.0 if exact_I else None, tets=int(len(T)),
                         edges=int(C.nE), vertices=int(C.n))
        print(f"[{time.time() - t0:7.1f}s] {name}: {res[name]}", flush=True)
        json.dump(res, open(out_path, "w"), indent=1)


# ------------------------------------------------------------------ the reference: geometry and integrand blocks
def geometry(Pm, dev_P, T):
    X = MR(Pm[T], dev_P)
    X0 = MR(np.broadcast_to(X.m[:, :1], X.m[:, 1:].shape), np.broadcast_to(X.r[:, :1], X.m[:, 1:].shape))
    E = X[:, 1:] - X0                                                       # (n, 3, 4)
    Gam = ein("tka,tla->tkl", E, E)
    Gi, det = CC.inv3(Gam)
    sdG = sqrt(det)
    D4 = ein("abcd,ta,tb,tc,td->t", MR(EPS4), X[:, 0], X[:, 1], X[:, 2], X[:, 3])   # cone determinant det[X0..X3]
    sign_ok = np.abs(D4.m) > D4.r
    sdd = MR(np.abs(D4.m), D4.r)                                              # sqrt(det Gamma) d_t = |det[X0..X3]|
    d = div(sdd, sdG)                                                         # distance from 0 to the 3-plane
    one = MR(np.ones(len(T)))
    inv_d2 = div(one, ein("t,t->t", d, d))
    return dict(X=X, E=E, Gam=Gam, Gi=Gi, sdG=sdG, D4=D4, sign_ok=sign_ok, sdd=sdd, d=d, inv_d2=inv_d2, one=one)


def point_forms(lam):
    """Tetrahedron-independent data at one point (barycentric lam, an MR (4,)): Whitney forms W_p (6, 3) in xi
    coordinates and their xi cross products Wx (6, 6, 3)."""
    Wp = CE.stack([ein(",a->a", lam[i], MR(DLX[j])) - ein(",a->a", lam[j], MR(DLX[i])) for i, j in PAIRS], 0)
    Wx = ein("dab,pa,qb->pqd", MR(EPS3), Wp, Wp)
    return Wp, Wx


def point_blocks(geo, lam, Wp, Wx, s):
    """Integrand blocks at one point for a batch of tetrahedra, before the weight and the common factor:
    K = B^T (Q (x) I) B and Cv (curvature) in units of 1 / sdd, Lw = W^T H W, and 1 / r2^2 (volume, in units of sdd)."""
    X, E, Gam, Gi = geo["X"], geo["E"], geo["Gam"], geo["Gi"]
    n = X.m.shape[0]
    x = ein("v,tva->ta", lam, X)
    r2 = ein("ta,ta->t", x, x)
    ir2 = div(geo["one"], r2)
    c = ein("tka,ta->tk", E, x)
    Th = ein("iab,ta,tkb->tki", MR(TH), x, E)                                 # theta~[t, a, i] = r2 theta(d_a y)
    v = ein("tkl,tl->tk", Gi, c)
    H = ein("t,tkl->tkl", ein("t,t->t", geo["sdd"], ir2), Gi + ein("t,tk,tl->tkl", geo["inv_d2"], v, v))
    Lw = ein("pa,tab,qb->tpq", Wp, H, Wp)
    Qm = ein("t,tkl->tkl", r2, Gam) - ein("tk,tl->tkl", c, c)
    Bm = MR(np.broadcast_to(B0, (n,) + B0.shape))
    if s != 0:
        assert s == 0.5
        Cr = ein("kij,tai->takj", MR(EPS3), Th)
        B1 = ein("cab,pb,takj->tckpj", MR(EPS3), Wp, Cr)
        Bm = Bm + ein("t,tckpj->tckpj", ir2.div_int(2), B1)
    QB = ein("tcd,tdkpj->tckpj", Qm, Bm)
    K = ein("tckpj,tckql->tpjql", Bm, QB)
    K = MR(K.m.reshape(n, 18, 18), K.r.reshape(n, 18, 18))
    ir4 = ein("t,t->t", ir2, ir2)
    if s != 0:                                                                # (s^2 - s) / 2 = -1/8 at s = 1/2
        Psi = (-ein("t,cab,ijk,taj,tbk->tci", ir4, MR(EPS3), MR(EPS3), Th, Th)).div_int(8)
        Y = ein("tcd,tci->tdi", Qm, Psi)
        Z = ein("tdi,ijk->tdjk", Y, MR(EPS3))
        Cv = ein("tdjk,pqd->tpjqk", Z, Wx)
        Cv = MR(Cv.m.reshape(n, 18, 18), Cv.r.reshape(n, 18, 18))
    else:
        Cv = mr_zero((n, 18, 18))
    return dict(K=K, Cv=Cv, Lw=Lw, ir4=ir4, x=x, r2=r2, Th=Th, Qm=Qm, B=Bm)


def collapsed(u1, u2, u3):
    """Barycentric coordinates (MR (4,)) and the collapsed Jacobian at u in [0, 1]^3 (MR scalars)."""
    one = MR(np.array(1.0))
    a, b, c = one - u1, one - u2, one - u3
    lam = CE.stack([CE.mul(CE.mul(a, b), c), u1, CE.mul(u2, a), CE.mul(CE.mul(u3, a), b)], 0)
    J = CE.mul(CE.mul(a, a), b)
    return lam, J


def remainder(geo, N, s):
    """Per tetrahedron, the bound sum_k 4 M_k / ((1 - 1/rho_k) rho_k^(2N)) for each integrand (K, Cv, L, volume),
    with rho_k from the uniform denominator certificate Re(x.x) >= d^2/2 on the filled ellipse in u_k, the other two
    coordinates real in [0, 1]. Returns (rem dict, diagnostics)."""
    E, X = geo["E"], geo["X"]
    n = X.m.shape[0]
    hi = lambda a: np.abs(a.m) + a.r                                          # noqa: E731
    d_lo = np.maximum(geo["d"].m - geo["d"].r, 0) * (1 - 1e-15)
    assert np.all(d_lo > 0)
    edge = {}
    for i in range(4):
        for j in range(i + 1, 4):
            e = X[:, j] - X[:, i]
            edge[(i, j)] = np.sqrt((hi(e) ** 2).sum(-1)) * (1 + 1e-15)
    hk = [np.maximum.reduce([edge[(0, 1)], edge[(1, 2)], edge[(1, 3)]]),        # |E d xi / d u_1| at the corners
          np.maximum(edge[(0, 2)], edge[(2, 3)]), edge[(0, 3)]]
    EF = np.sqrt((hi(E) ** 2).sum((1, 2))) * (1 + 1e-15)                      # ||E||_F
    GiF = np.sqrt((hi(geo["Gi"]) ** 2).sum((1, 2))) * (1 + 1e-15)             # >= ||Gamma^-1||_2
    sdd_hi = (geo["sdd"].m + geo["sdd"].r) * (1 + 1e-15)
    sdd_lo = (geo["sdd"].m - geo["sdd"].r) * (1 - 1e-15)
    sdd_lo = np.maximum(sdd_lo, 1e-300)
    Dbar = float(np.sqrt((DP ** 2).sum(1)).max())
    s_abs, c_abs = abs(s), abs(s * s - s)
    rem = {k: np.zeros(n) for k in ("K", "Cv", "L", "vol")}
    diag = dict(rho=np.zeros((n, 3)), Xbar=np.zeros((n, 3)))
    for k in range(3):
        b_max = d_lo / (math.sqrt(2) * hk[k]) * (1 - 1e-12)
        rho = (2 * b_max + np.sqrt(4 * b_max ** 2 + 1)) * (1 - 1e-12)
        a_hi = (rho + 1 / rho) / 4 * (1 + 1e-14)
        b_hi = (rho - 1 / rho) / 4 * (1 + 1e-14)
        assert np.all(b_hi * math.sqrt(2) * hk[k] <= d_lo), "ellipse taller than the denominator certificate allows"
        Rlo = d_lo ** 2 / 2 * (1 - 1e-14)
        lo_u = (0.5 - a_hi) - 4 * UR * (0.5 + a_hi)
        hi_u = (0.5 + a_hi) * (1 + 4 * UR)
        xr = np.zeros(n)
        for ur in (lo_u, hi_u):
            for o1 in (0.0, 1.0):
                for o2 in (0.0, 1.0):
                    uu = [None, None, None]
                    uu[k] = ur
                    others = [j for j in range(3) if j != k]
                    uu[others[0]], uu[others[1]] = np.full(n, o1), np.full(n, o2)
                    u1, u2, u3 = (MR(np.asarray(z, float)) for z in uu)
                    a1 = MR(np.ones(n)) - u1; a2 = MR(np.ones(n)) - u2; a3 = MR(np.ones(n)) - u3
                    lam = CE.stack([CE.mul(CE.mul(a1, a2), a3), u1, CE.mul(u2, a1), CE.mul(CE.mul(u3, a1), a2)], 1)
                    x = ein("tv,tva->ta", lam, X)
                    xr = np.maximum(xr, np.sqrt((hi(x) ** 2).sum(-1)))
        Xb = (xr * (1 + 1e-14) + b_hi * hk[k]) * (1 + 1e-14)
        mu = (0.5 + a_hi + b_hi) * (1 + 1e-14)
        jk = mu ** 2 if k == 0 else (mu if k == 1 else np.ones(n))
        om = mu * (math.sqrt(3) + 1)
        Th1 = KAPPA * Xb * EF
        beta = Dbar + s_abs * math.sqrt(2) / Rlo * Th1 * om
        Qn = 2 * Xb ** 2 * EF ** 2
        MK = jk * Qn * beta ** 2 / sdd_lo
        MC_ = jk * Qn * (c_abs * math.sqrt(2) * Th1 ** 2 / Rlo ** 2) * om ** 2 / sdd_lo
        ML = jk * GiF * om ** 2 * (1 + Xb ** 2 / d_lo ** 2) * sdd_hi * math.sqrt(2) / Rlo
        MV = jk * sdd_hi * math.sqrt(2) / Rlo ** 2
        fac = 4 / ((1 - 1 / rho) * np.exp(2 * N * np.log(rho)) * (1 - 1e-12))
        for key, M in (("K", MK), ("Cv", MC_), ("L", ML), ("vol", MV)):
            rem[key] += fac * M * (1 + 1e-9)
        diag["rho"][:, k] = rho; diag["Xbar"][:, k] = Xb
    return rem, diag


def rule_points(N, rule):
    """Tetrahedron-independent data at every point of the tensor rule: (weight x collapsed Jacobian, lam, W_p, Wx)."""
    u, w = rule
    pts = []
    for i in range(N):
        for j in range(N):
            for k in range(N):
                lam, J = collapsed(u[i], u[j], u[k])
                wt = CE.mul(CE.mul(CE.mul(w[i], w[j]), w[k]), J)
                Wp, Wx = point_forms(lam)
                pts.append((wt, lam, Wp, Wx))
    return pts


def reference_blocks(Pm, dev_P, T, s, N, pts):
    """A_t, N_t, L_t (18 x 18) and the pulled-back volume of every tetrahedron, as MR enclosures."""
    geo = geometry(Pm, dev_P, T)
    n = len(T)
    K = mr_zero((n, 18, 18)); Cv = mr_zero((n, 18, 18)); Lw = mr_zero((n, 6, 6)); vol = mr_zero(n)
    for wt, lam, Wp, Wx in pts:
        pb = point_blocks(geo, lam, Wp, Wx, s)
        K = K + ein(",tab->tab", wt, pb["K"])
        if s != 0:
            Cv = Cv + ein(",tab->tab", wt, pb["Cv"])
        Lw = Lw + ein(",tab->tab", wt, pb["Lw"])
        vol = vol + ein(",t->t", wt, pb["ir4"])
    isdd = div(geo["one"], geo["sdd"])
    K = ein("t,tab->tab", isdd, K)
    Cv = ein("t,tab->tab", isdd, Cv)
    vol = ein("t,t->t", geo["sdd"], vol)
    rem, diag = remainder(geo, N, s)
    K = MR(K.m, K.r + rem["K"][:, None, None])
    Cv = MR(Cv.m, Cv.r + (rem["Cv"][:, None, None] if s != 0 else 0.0))
    Lw = MR(Lw.m, Lw.r + rem["L"][:, None, None])
    vol = MR(vol.m, vol.r + rem["vol"])
    L3 = MR(np.einsum("tpq,ij->tpiqj", Lw.m, np.eye(3)).reshape(n, 18, 18),
            np.einsum("tpq,ij->tpiqj", Lw.r, np.eye(3)).reshape(n, 18, 18))
    A = sym(K + Cv)
    Nn = sym(K + L3)
    Lm = sym(L3)
    return dict(A=A, N=Nn, L=Lm, vol=vol, geo=geo, rem=rem, diag=diag, K=sym(K))


# ------------------------------------------------------------------ the scheme's local blocks (certified builder)
def scheme_blocks(C, bg, Pm, dev_P, dev_U, T, forms):
    rA = (4 * dev_U + 2 * dev_U ** 2 + 2 * CE.gam(20) * (1 + 4 * dev_U)) * SAFE
    M1t, M2t, It, _ = CC.mr_metric_masses(Pm, dev_P, T, forms)
    eidx, A = CE.mr_frames(C, bg["adU"], rA, T)
    Ul = M2.local_U(bg["U"], eidx)
    trmin = min(float((0.5 * np.einsum("taa->t", Ul[:, a, b] @ Ul[:, b, c] @ Ul[:, c, a]).real).min()) for a, b, c in TRIPLES)
    assert trmin > 0.5, trmin
    B1, BK, BC = CE.mr_averages(M1t, M2t, It, A)
    n = len(T)

    def to18(B):
        return MR(np.transpose(B.m, (0, 1, 3, 2, 4)).reshape(n, 18, 18), np.transpose(B.r, (0, 1, 3, 2, 4)).reshape(n, 18, 18))
    return sym(to18(BK + BC)), sym(to18(B1)), eidx


# ------------------------------------------------------------------ the certificate
def certify_pair(Dm, Dr, Nm, Nr, cand, nmin):
    """The first eps on the ladder eps_k = cand (1 + PUSHES[k]) + base 2^k with eps N -+ D positive definite for every
    member of the enclosures (verified inertia on the midpoints; every radius and the rounding of forming the matrices
    in epsK). base = 2 epsK(cand) / lambda_min(N), the floating room the radii need."""
    est = NC.nb(cand * Nr + Dr) + 3 * UR * NC.nb(cand * np.abs(Nm) + np.abs(Dm))
    base = 2 * est / max(nmin, 1e-300)
    for k, push in enumerate(PUSHES):
        eps = cand * (1 + push) + base * 2 ** k
        ok = True
        for sg in (1.0, -1.0):
            K = eps * Nm - sg * Dm
            K = 0.5 * (K + K.T)
            epsK = (NC.nb(eps * Nr + Dr) + 3 * UR * NC.nb(eps * np.abs(Nm) + np.abs(Dm))) * (1 + 1e-10)
            r = NC.verified_inertia(K, epsK)
            if not (r["certified"] and r["neg"] == 0):
                ok = False
                break
        if ok:
            return eps, k
    return math.inf, None


def pencil(Dm, Nm):
    """Floating eigenvalues and eigenvectors of the pencils (D_t, N_t) for a batch, via Cholesky of N_t."""
    Lc = np.linalg.cholesky(Nm)
    Li = np.linalg.inv(Lc)
    Cm = Li @ Dm @ np.swapaxes(Li, -1, -2)
    ev, V = np.linalg.eigh(0.5 * (Cm + np.swapaxes(Cm, -1, -2)))
    return ev, np.swapaxes(Li, -1, -2) @ V


def rq_lower(Dm, Dr, Nm, Nr, v):
    """A certified lower bound of |v^T D v| / v^T N v over the enclosures (v exact binary64)."""
    num = ein("a,ab,b->", MR(v), MR(Dm, Dr), MR(v))
    den = ein("a,ab,b->", MR(v), MR(Nm, Nr), MR(v))
    lo = (abs(float(num.m)) - float(num.r)) / (float(den.m) + float(den.r))
    return max(lo, 0.0) * (1 - 1e-12)


def certify_chunk(S, M, ref):
    n = S.m.shape[0]
    A, Nn, Lm = ref["A"], ref["N"], ref["L"]
    DmE = S.m - A.m; DrE = (S.r + A.r + UR * np.abs(DmE)) * SAFE
    DmM = M.m - Lm.m; DrM = (M.r + Lm.r + UR * np.abs(DmM)) * SAFE
    out = dict(eps=np.full(n, np.inf), eps_f=np.zeros(n), push_E=np.full(n, np.nan), mu=np.full(n, np.inf),
               mu_f=np.zeros(n), push_M=np.full(n, np.nan))
    evE, VE = pencil(DmE, Nn.m)
    evM, VM = pencil(DmM, Lm.m)
    out["eps_f"] = np.abs(evE).max(1); out["mu_f"] = np.abs(evM).max(1)
    nminE = np.linalg.eigvalsh(Nn.m)[:, 0]
    nminM = np.linalg.eigvalsh(Lm.m)[:, 0]
    for t in range(n):
        e, pE = certify_pair(DmE[t], DrE[t], Nn.m[t], Nn.r[t], out["eps_f"][t], nminE[t])
        out["eps"][t] = e; out["push_E"][t] = np.nan if pE is None else pE
        m_, pM = certify_pair(DmM[t], DrM[t], Lm.m[t], Lm.r[t], out["mu_f"][t], nminM[t])
        out["mu"][t] = m_; out["push_M"][t] = np.nan if pM is None else pM
    low = {}
    for key, ev, V, Dm, Dr, Bm, Br in (("E", evE, VE, DmE, DrE, Nn.m, Nn.r), ("M", evM, VM, DmM, DrM, Lm.m, Lm.r)):
        f = np.abs(ev).max(1)
        cand = []
        for t in np.argsort(-f)[:TOP]:
            col = int(np.argmax(np.abs(ev[t])))
            cand.append((rq_lower(Dm[t], Dr[t], Bm[t], Br[t], V[t][:, col]), int(t)))
        low[key] = max(cand)
    ratio = lambda Z: (Z.r.max((1, 2)) / np.abs(Z.m).max((1, 2)))           # noqa: E731
    out.update(lowE=low["E"][0], lowE_t=low["E"][1], lowM=low["M"][0], lowM_t=low["M"][1],
               w2_A=ratio(A), w2_N=ratio(Nn), w2_L=ratio(Lm), w2_S=ratio(S), w2_M=ratio(M))
    return out


# ------------------------------------------------------------------ one part
def run_part(name, s, lo, hi, out_path, prep_path, chunk=1000):
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)       # noqa: E731
    C, T = mesh_for(name)
    pr = json.load(open(prep_path))[name]
    dev_P = pr["dev_P"]
    dev_U = pr["dev_U"] if s != 0 else pr["dev_U_s0"]
    assert dev_U is not None
    bg = C.background(s)
    hi = min(hi, len(T))
    N = N_RULE[name]
    rule = gauss_rule(N)
    pts = rule_points(N, rule)
    forms = CC.exact_forms()
    log(f"mesh {name}, s = {s}: tets {lo}..{hi - 1} of {len(T)}; dev_P {dev_P:.1e}, dev_U {dev_U:.1e}; rule N = {N}")
    rng = np.random.default_rng(W3_SEED + MESHES.index(name))
    Xg = rng.standard_normal(3 * C.nE)
    E_ = np.array(C.edges)
    harc = np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E_[:, 0]], C.P[E_[:, 1]]), -1, 1))
    acc = {k: [] for k in ("eps", "eps_f", "push_E", "mu", "mu_f", "push_M", "w2_A", "w2_N", "w2_L", "w2_S", "w2_M",
                           "h", "D4m", "D4r", "sign_ok", "vol_m", "vol_r", "rem_K", "rem_L", "rho_min")}
    lows = dict(E=[], M=[])
    sums = dict(S=0.0, M=0.0)
    for c0 in range(lo, hi, chunk):
        Tc = T[c0:min(c0 + chunk, hi)]
        S, M, eidx = scheme_blocks(C, bg, C.P, dev_P, dev_U, Tc, forms)
        ref = reference_blocks(C.P, dev_P, Tc, s, N, pts)
        cert = certify_chunk(S, M, ref)
        for k in ("eps", "eps_f", "push_E", "mu", "mu_f", "push_M", "w2_A", "w2_N", "w2_L", "w2_S", "w2_M"):
            acc[k].append(cert[k])
        lows["E"].append((cert["lowE"], c0 + cert["lowE_t"])); lows["M"].append((cert["lowM"], c0 + cert["lowM_t"]))
        acc["h"].append(harc[eidx].max(1))
        g = ref["geo"]
        acc["D4m"].append(g["D4"].m); acc["D4r"].append(g["D4"].r); acc["sign_ok"].append(g["sign_ok"])
        acc["vol_m"].append(ref["vol"].m); acc["vol_r"].append(ref["vol"].r)
        acc["rem_K"].append(ref["rem"]["K"] / np.abs(ref["K"].m).max((1, 2)))
        acc["rem_L"].append(ref["rem"]["L"] / np.abs(ref["L"].m).max((1, 2)))
        acc["rho_min"].append(ref["diag"]["rho"].min(1))
        Xt = Xg.reshape(-1, 3)[eidx].reshape(len(Tc), 18)
        sums["S"] += float(np.einsum("ta,tab,tb->", Xt, S.m, Xt)); sums["M"] += float(np.einsum("ta,tab,tb->", Xt, M.m, Xt))
        log(f"  tets {c0 + len(Tc)}/{hi}: eps max {np.max(cert['eps']):.4e} (floating {cert['eps_f'].max():.4e}), mu max "
            f"{np.max(cert['mu']):.4e}; unresolved E {int(np.isinf(cert['eps']).sum())}, M {int(np.isinf(cert['mu']).sum())}; "
            f"W2 A {cert['w2_A'].max():.1e} N {cert['w2_N'].max():.1e} L {cert['w2_L'].max():.1e}")
    out = {k: np.concatenate(v) for k, v in acc.items()}
    out["lowE"] = np.array(max(lows["E"])); out["lowM"] = np.array(max(lows["M"]))
    out["sumS"] = np.array(sums["S"]); out["sumM"] = np.array(sums["M"])
    out["meta"] = np.array(json.dumps(dict(mesh=name, s=s, lo=lo, hi=hi, N=N, dev_P=dev_P, dev_U=dev_U,
                                           seconds=time.time() - t0)))
    np.savez(out_path, **out)
    log(f"done: {out_path}")


# ------------------------------------------------------------------ gates W0, W1, W5 and the global sums for W3
def tet_float(C, t):
    X = C.P[t]
    E = X[1:] - X[0]
    Gam = E @ E.T
    U, Sv, Vt = np.linalg.svd(E)
    nrm = Vt[-1]
    return X, E, np.linalg.inv(Gam), nrm


def whitney_xi(X6, lam):
    """w_a (TAU) in xi coordinates for local edge values X6 (6, 3) at barycentric lam (..., 4): (..., 3, 3) [a, k]."""
    W = np.stack([lam[..., i, None] * DLX[j] - lam[..., j, None] * DLX[i] for i, j in PAIRS], -2)   # (..., 6, 3)
    return np.einsum("...pa,pk->...ak", W, X6)


def tet_field(C, t, X6):
    """The Whitney field of one tetrahedron as a function fld(y, v) on the sphere (radial projection), TAU coordinates."""
    X, E, Gi, nrm = tet_float(C, t)
    nX0 = float(nrm @ X[0])

    def fld(y, v):
        ny = y @ nrm
        tt = nX0 / ny
        x = tt[..., None] * y
        xi = np.einsum("ab,bc,...c->...a", Gi, E, x - X[0])
        lam = np.concatenate([1 - xi.sum(-1, keepdims=True), xi], -1)
        dxi = tt[..., None] * np.einsum("ab,bc,...c->...a", Gi, E, v - ((v @ nrm) / ny)[..., None] * y)
        return np.einsum("...a,...ak->...k", dxi, whitney_xi(X6, lam))
    return fld


def gate_w0(C, T, rng, nfaces=3000):
    """W0: tangential traces of w from the two tetrahedra on sampled shared faces (random global X)."""
    faces = {}
    for ti, tet in enumerate(T):
        for o in range(4):
            faces.setdefault(tuple(int(v) for v in np.delete(tet, o)), []).append(ti)
    assert all(len(v) == 2 for v in faces.values()), "a face not shared by exactly two tetrahedra"
    keys = list(faces)
    pick = rng.choice(len(keys), size=min(nfaces, len(keys)), replace=False)
    Xg = rng.standard_normal((C.nE, 3))
    worst = scale = 0.0
    for kf in pick:
        f = keys[kf]
        mu = rng.dirichlet(np.ones(3))
        vals = []
        for ti in faces[f]:
            tet = [int(v) for v in T[ti]]
            X, E, Gi, _ = tet_float(C, tet)
            X6 = Xg[[C.eid[(tet[i], tet[j])] for i, j in PAIRS]]
            lam = np.zeros(4)
            for k_, v in enumerate(f):
                lam[tet.index(v)] = mu[k_]
            w = whitney_xi(X6, lam)
            out = []
            for a, b in ((0, 1), (0, 2)):
                v4 = C.P[f[b]] - C.P[f[a]]
                vx = Gi @ E @ v4
                out.append(vx @ w)
            vals.append(np.array(out))
        worst = max(worst, float(np.abs(vals[0] - vals[1]).max())); scale = max(scale, float(np.abs(vals[0]).max()))
    return worst / scale, len(pick)


def gate_w1(C, T, rng, n=40):
    """W1: the reference's d_A w (point_blocks' B) against tiny-loop linearised holonomy, random points of level 1."""
    L.S = 0.5
    worst = 0.0
    for t in rng.choice(len(T), size=n, replace=False):
        tet = [int(v) for v in T[t]]
        X6 = rng.standard_normal((6, 3))
        lamv = rng.dirichlet(np.ones(4))
        geo = geometry(C.P, 0.0, np.array([tet]))
        lam = MR(lamv)
        Wp, Wx = point_forms(lam)
        pb = point_blocks(geo, lam, Wp, Wx, 0.5)
        Phi = np.einsum("ckpj,pj->ck", pb["B"].m[0], X6)                     # dual vector (c) of d_A w, TAU (k)
        Xt, E, _, _ = tet_float(C, tet)
        x = lamv @ Xt
        fld = tet_field(C, tet, X6)
        got = []
        for a, b, c_ in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            _, Dt = L.dAa(fld, x[None], (x + E[a])[None], (x + E[b])[None], np.zeros((1, 1)), np.zeros((1, 1)))
            got.append((Dt.reshape(-1, 3)[0], Phi[c_]))
        worst = max(worst, max(float(np.abs(g - r).max() / np.abs(r).max()) for g, r in got))
    return worst


def rk4_transport(p, q, fld, eps, steps=16):
    """Transport of A + eps w along the geodesic p -> q (unit 4-vectors), dT/dt = T (A + eps w)(gamma'), as N0."""
    P, Qm = L.qm(p), L.qm(q)
    th, u = L.geodesic(P, Qm)

    def rhs(t, T_):
        Et = L.expu(th, u, t)
        g = L.mq(P @ Et); dg = L.mq(P @ Et @ u * th)
        A = 0.5 * np.conj(L.qm(g)).T @ L.qm(dg)
        if eps:
            A = A + eps * np.einsum("i,iab->ab", fld(g, dg), L.TAU)
        return T_ @ A
    T_ = np.eye(2, dtype=complex); h = 1.0 / steps
    for k in range(steps):
        t = k * h
        k1 = rhs(t, T_); k2 = rhs(t + h / 2, T_ + h / 2 * k1); k3 = rhs(t + h / 2, T_ + h / 2 * k2); k4 = rhs(t + h, T_ + h * k3)
        T_ = T_ + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return T_


def loop_curvature(fld, eps):
    def fn(y, y1, y2):
        W = rk4_transport(y, y1, fld, eps) @ rk4_transport(y1, y2, fld, eps) @ rk4_transport(y2, y, fld, eps)
        Pm = 0.5 * (W - np.conj(W.T))
        c = L.coords(Pm)
        sn = 0.5 * np.linalg.norm(c); co = 0.5 * np.trace(W).real
        return c * (np.arctan2(sn, co) / sn if sn > 0 else 1.0)
    return fn


def density_general(geo, lamv, w_xi, dw_xi, s):
    """The reference's Hessian density (per unit volume) for a general 1-form given in xi coordinates: w_xi (3 a, 3 k)
    and dw_xi (3 a, 3 b, 3 k) = d_a w_b - d_b w_a; returns (|d_A w|^2, <F, [w ^ w]>, |F|^2) at the point."""
    X = geo["X"].m[0]; E = geo["E"].m[0]; Gam = geo["Gam"].m[0]; sdd = float(geo["sdd"].m[0])
    x = lamv @ X
    r2 = float(x @ x)
    c = E @ x
    Th = np.einsum("iab,a,kb->ki", TH, x, E)
    Qm = r2 * Gam - np.outer(c, c)
    Phi = 0.5 * np.einsum("cab,abk->ck", EPS3, dw_xi) + s / r2 * np.einsum("cab,ijk,ai,bj->ck", EPS3, EPS3.transpose(1, 2, 0), Th, w_xi)
    Psi = (s * s - s) / 2 / r2 ** 2 * np.einsum("cab,ijk,aj,bk->ci", EPS3, EPS3, Th, Th)
    Om = np.einsum("dab,ijk,aj,bk->di", EPS3, EPS3, w_xi, w_xi)
    to_density = r2 ** 2 / sdd ** 2
    curl = float(np.einsum("ck,cd,dk->", Phi, Qm, Phi)) * to_density
    curv = float(np.einsum("ck,cd,dk->", Psi, Qm, Om)) * to_density
    FF = float(np.einsum("ck,cd,dk->", Psi, Qm, Psi)) * to_density
    return curl, curv, FF


def gate_w5(C, T, rng, n=20):
    """W5: (a) second eps-difference of the tiny-loop curvature of A + eps w against 2 w(e_i) x w(e_j); (b) half the
    second eps-derivative of the tiny-loop sum |F(e_i, e_j)|^2 against the reference density; (c) |F|^2; (d) the
    Whitney blocks against the general density on Whitney fields."""
    L.S = 0.5
    P3 = ((0, 1), (0, 2), (1, 2))
    wa = wb = wc = wd = 0.0
    for t in rng.choice(len(T), size=n, replace=False):
        tet = [int(v) for v in T[t]]
        lamv = rng.dirichlet(np.ones(4))
        Xt, E, Gi, _ = tet_float(C, tet)
        x = lamv @ Xt; y = x / np.linalg.norm(x)
        e = LG.frame(y)
        Cw = rng.standard_normal((3, 3))
        fld = lambda g, dg, Cw=Cw: np.einsum("...k,ki->...i", np.einsum("...ka,...a->...k", LG.frame(g), dg), Cw)   # noqa: E731
        F = {}
        for eps in (0.0, 0.5, -0.5, 0.25, -0.25):
            fn = loop_curvature(fld, eps)
            F[eps] = [LG.two_form(lambda p_, q_, r_: fn(p_, q_, r_), y, e[i], e[j]) for i, j in P3]
        for idx, (i, j) in enumerate(P3):
            sec = (F[0.5][idx] - 2 * F[0.0][idx] + F[-0.5][idx]) / 0.25
            ref = 2 * np.cross(Cw[i], Cw[j])
            wa = max(wa, float(np.abs(sec - ref).max() / np.abs(ref).max()))
        G = {k: sum(float(f @ f) for f in v) for k, v in F.items()}
        D1 = (G[0.5] - 2 * G[0.0] + G[-0.5]) / 0.25
        D2 = (G[0.25] - 2 * G[0.0] + G[-0.25]) / 0.0625
        truth = 0.5 * (4 * D2 - D1) / 3
        geo = geometry(C.P, 0.0, np.array([tet]))

        def w_of(xx):
            yy = xx / np.linalg.norm(xx)
            dy = (E - np.outer(E @ yy, yy)) / np.linalg.norm(xx)          # d_a y (3, 4)
            return np.einsum("ka,ba,ki->bi", LG.frame(yy), dy, Cw)        # w(d_a y) (3 a, 3 k)
        w_xi = w_of(x)
        hstep = 1e-5
        dw = np.zeros((3, 3, 3))
        der = [(w_of(x + hstep * E[a]) - w_of(x - hstep * E[a])) / (2 * hstep) for a in range(3)]
        for a in range(3):
            for b in range(3):
                dw[a, b] = der[a][b] - der[b][a]
        curl, curv, FF = density_general(geo, lamv, w_xi, dw, 0.5)
        wb = max(wb, abs(truth - (curl + curv)) / abs(curl + curv))
        wc = max(wc, abs(G[0.0] - FF) / FF)
        X6 = rng.standard_normal((6, 3))
        lam = MR(lamv)
        Wp, Wx = point_forms(lam)
        pb = point_blocks(geo, lam, Wp, Wx, 0.5)
        Xv = X6.ravel()
        sdd = float(geo["sdd"].m[0]); r2 = float(pb["r2"].m[0])
        kq = float(Xv @ pb["K"].m[0] @ Xv) * r2 ** 2 / sdd ** 2
        cq = float(Xv @ pb["Cv"].m[0] @ Xv) * r2 ** 2 / sdd ** 2
        Wxi = whitney_xi(X6, lamv)
        dWx = np.einsum("pc,pk->ck", DP, X6)                                  # dual of dw
        dwx = np.einsum("abc,ck->abk", EPS3, dWx)
        c2, v2, _ = density_general(geo, lamv, Wxi, dwx, 0.5)
        wd = max(wd, abs(kq - c2) / abs(c2), abs(cq - v2) / max(abs(v2), 1e-300))
    return dict(second_difference=wa, hessian_density=wb, curvature_density=wc, block_consistency=wd)


def gates(out_path):
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)       # noqa: E731
    res = dict(W0={}, W3={})
    rng = np.random.default_rng(20261217)
    for name in MESHES:
        C, T = mesh_for(name)
        w0, nf = gate_w0(C, T, rng)
        res["W0"][name] = dict(rel=w0, faces=nf)
        log(f"W0 {name}: {nf} faces, worst relative trace difference {w0:.2e}")
        for s in ((0.5, 0.0) if name in ("0", "1") else (0.5,)):
            bg = C.background(s)
            O = MC.build_c(C, bg)
            Xg = np.random.default_rng(W3_SEED + MESHES.index(name)).standard_normal(3 * C.nE)
            res["W3"][f"{name}_s{'0' if s == 0 else 'h'}"] = dict(S=float(Xg @ (O["KW"] @ Xg + O["CW"] @ Xg)), M=float(Xg @ (O["M1W"] @ Xg)))
            log(f"W3 global sums {name} s={s}: {res['W3'][f'{name}_s' + ('0' if s == 0 else 'h')]}")
        json.dump(res, open(out_path, "w"), indent=1)
    C, T = mesh_for("1")
    res["W1"] = gate_w1(C, T, rng)
    log(f"W1: worst relative difference {res['W1']:.2e}")
    res["W5"] = gate_w5(C, T, rng)
    log(f"W5: {res['W5']}")
    json.dump(res, open(out_path, "w"), indent=1)


def gates_part(out_path, names, w1w5, seed):
    """The same gates as `gates`, for some meshes only (W0, W3) and optionally W1 and W5, with a recorded seed; used to
    finish the gates in parallel once the parts had freed the machine."""
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)       # noqa: E731
    res = dict(seed=seed, W0={}, W3={})
    rng = np.random.default_rng(seed)
    for name in names:
        C, T = mesh_for(name)
        w0, nf = gate_w0(C, T, rng)
        res["W0"][name] = dict(rel=w0, faces=nf)
        log(f"W0 {name}: {nf} faces, worst relative trace difference {w0:.2e}")
        bg = C.background(0.5)
        O = MC.build_c(C, bg)
        Xg = np.random.default_rng(W3_SEED + MESHES.index(name)).standard_normal(3 * C.nE)
        res["W3"][f"{name}_sh"] = dict(S=float(Xg @ (O["KW"] @ Xg + O["CW"] @ Xg)), M=float(Xg @ (O["M1W"] @ Xg)))
        log(f"W3 global sums {name} s=0.5: {res['W3'][f'{name}_sh']}")
        json.dump(res, open(out_path, "w"), indent=1)
    if w1w5:
        C, T = mesh_for("1")
        res["W1"] = gate_w1(C, T, rng)
        log(f"W1: worst relative difference {res['W1']:.2e}")
        res["W5"] = gate_w5(C, T, rng)
        log(f"W5: {res['W5']}")
    json.dump(res, open(out_path, "w"), indent=1)


def merge_gates(out_path, base_path, *part_paths):
    """One gates file from the sequential run (seed 20261217; W0 and W3 for the meshes it reached) and the parallel
    parts (their own seeds), with the provenance of every item."""
    base = json.load(open(base_path))
    res = dict(W0=dict(base["W0"]), W3=dict(base["W3"]), provenance={})
    for k in base["W0"]:
        res["provenance"][f"W0 {k}"] = f"{Path(base_path).name}, seed 20261217"
    for k in base["W3"]:
        res["provenance"][f"W3 {k}"] = Path(base_path).name
    for pp in part_paths:
        part = json.load(open(pp))
        for k, v in part["W0"].items():
            res["W0"][k] = v; res["provenance"][f"W0 {k}"] = f"{Path(pp).name}, seed {part['seed']}"
        for k, v in part["W3"].items():
            res["W3"][k] = v; res["provenance"][f"W3 {k}"] = Path(pp).name
        for k in ("W1", "W5"):
            if k in part:
                res[k] = part[k]; res["provenance"][k] = f"{Path(pp).name}, seed {part['seed']}"
    json.dump(res, open(out_path, "w"), indent=1)
    print(json.dumps(res["provenance"], indent=1))


# ------------------------------------------------------------------ step 2b: the midpoint-read lift
# Registration docs/research/lattice-routeB-L1-crime2b-registration-2026-12-17.md (f4a4a290). Y_e = Ad(V_e)^T X_e with
# V_e the background at s/2 (the transport along the arc to its midpoint); exact blocks T^T A T, T^T N T, T^T L T.
def half_intervals(C, pts):
    """V_e = exp((1/4) log(x^-1 y)) per link, for s = 1/2: the half-angle formula (1 + q)/|1 + q| applied twice to
    h = x^-1 y, as 2x2 complex intervals in the layout of stageD_square1b.u0_intervals."""
    out = []
    for (x, y) in C.edges:
        px, py = pts[x], pts[y]
        a0, b0, c0, d0 = px[0], -px[1], -px[2], -px[3]
        a1, b1, c1, d1 = py
        h = [a0 * a1 - b0 * b1 - c0 * c1 - d0 * d1, a0 * b1 + b0 * a1 + c0 * d1 - d0 * c1,
             a0 * c1 - b0 * d1 + c0 * a1 + d0 * b1, a0 * d1 + b0 * c1 - c0 * b1 + d0 * a1]
        q = [h[0] + 1, h[1], h[2], h[3]]
        n_ = L2.iv.sqrt(sum(t * t for t in q)); q = [t / n_ for t in q]
        v = [q[0] + 1, q[1], q[2], q[3]]
        n2 = L2.iv.sqrt(sum(t * t for t in v)); v = [t / n2 for t in v]
        out.append([[(v[0], v[1]), (v[2], v[3])], [(-v[2], v[3]), (v[0], -v[1])]])
    return out


def prep2b(out_path, step2_prep):
    """dev_V (the floating half transports against their exact enclosures) for every mesh, with step 2's inputs."""
    base = json.load(open(step2_prep))
    t0 = time.time()
    for name in MESHES:
        C, T = mesh_for(name)
        pts, dev_P = exact_points(name, C)
        assert abs(dev_P - base[name]["dev_P"]) <= 1e-30
        bgV = C.background(0.25)
        base[name]["dev_V"] = float(Q.dev_from_intervals(bgV["U"], half_intervals(C, pts)))
        print(f"[{time.time() - t0:7.1f}s] {name}: dev_V {base[name]['dev_V']:.3e}", flush=True)
        json.dump(base, open(out_path, "w"), indent=1)


def ad_radius(dev):
    """The certified builder's entrywise bound on |Ad(V_exact) - ad_batch(V_float)| for |V_exact - V_float| <= dev."""
    return (4 * dev + 2 * dev ** 2 + 2 * CE.gam(20) * (1 + 4 * dev)) * SAFE


def lift_blocks(adV, eidx, rV):
    """Tb[t, p] = Ad(V_e)^T for the cell's six edges (MR, radius rV): Y_p = Tb[t, p] X_p."""
    m = np.transpose(adV[eidx], (0, 1, 3, 2))
    return MR(m, np.full(m.shape, rV))


def transform(Tb, B):
    """T^T B T for block-diagonal T (blocks Tb), on (n, 18, 18) MR matrices, symmetrised."""
    n = B.m.shape[0]
    B5 = MR(B.m.reshape(n, 6, 3, 6, 3), B.r.reshape(n, 6, 3, 6, 3))
    O = ein("tpki,tpkql,tqlj->tpiqj", Tb, B5, Tb)
    return sym(MR(O.m.reshape(n, 18, 18), O.r.reshape(n, 18, 18)))


def run_part2b(name, lo, hi, out_path, prep_path, chunk=1000):
    """Step 2b: the pinned and the midpoint-read lift, certified in the same run, at s = 1/2."""
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)       # noqa: E731
    s = 0.5
    C, T = mesh_for(name)
    pr = json.load(open(prep_path))[name]
    dev_P, dev_U, dev_V = pr["dev_P"], pr["dev_U"], pr["dev_V"]
    bg = C.background(s)
    adV = C.background(s / 2)["adU"]
    rV = ad_radius(dev_V)
    hi = min(hi, len(T))
    N = N_RULE[name]
    pts = rule_points(N, gauss_rule(N))
    forms = CC.exact_forms()
    log(f"2b mesh {name}: tets {lo}..{hi - 1} of {len(T)}; dev_P {dev_P:.1e}, dev_U {dev_U:.1e}, dev_V {dev_V:.1e}; N = {N}")
    rng = np.random.default_rng(W3_SEED + MESHES.index(name))
    Xg = rng.standard_normal(3 * C.nE)
    E_ = np.array(C.edges)
    harc = np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E_[:, 0]], C.P[E_[:, 1]]), -1, 1))
    keys = ("eps", "eps_f", "push_E", "mu", "mu_f", "push_M", "w2_A", "w2_N", "w2_L", "w2_S", "w2_M")
    acc = {f"{lift}_{k}": [] for lift in ("pin", "mid") for k in keys}
    acc.update(h=[], D4m=[], D4r=[], sign_ok=[], vol_m=[], vol_r=[])
    lows = {f"{lift}_{k}": [] for lift in ("pin", "mid") for k in ("E", "M")}
    sums = dict(S=0.0, M=0.0)
    for c0 in range(lo, hi, chunk):
        Tc = T[c0:min(c0 + chunk, hi)]
        S, M, eidx = scheme_blocks(C, bg, C.P, dev_P, dev_U, Tc, forms)
        ref = reference_blocks(C.P, dev_P, Tc, s, N, pts)
        Tb = lift_blocks(adV, eidx, rV)
        ref_mid = dict(A=transform(Tb, ref["A"]), N=transform(Tb, ref["N"]), L=transform(Tb, ref["L"]))
        for lift, R_ in (("pin", ref), ("mid", ref_mid)):
            cert = certify_chunk(S, M, R_)
            for k in keys:
                acc[f"{lift}_{k}"].append(cert[k])
            lows[f"{lift}_E"].append((cert["lowE"], c0 + cert["lowE_t"])); lows[f"{lift}_M"].append((cert["lowM"], c0 + cert["lowM_t"]))
        acc["h"].append(harc[eidx].max(1))
        g = ref["geo"]
        acc["D4m"].append(g["D4"].m); acc["D4r"].append(g["D4"].r); acc["sign_ok"].append(g["sign_ok"])
        acc["vol_m"].append(ref["vol"].m); acc["vol_r"].append(ref["vol"].r)
        Xt = Xg.reshape(-1, 3)[eidx].reshape(len(Tc), 18)
        sums["S"] += float(np.einsum("ta,tab,tb->", Xt, S.m, Xt)); sums["M"] += float(np.einsum("ta,tab,tb->", Xt, M.m, Xt))
        log(f"  tets {c0 + len(Tc)}/{hi}: pinned eps max {np.max(acc['pin_eps'][-1]):.4e}, mu max {np.max(acc['pin_mu'][-1]):.4e}; "
            f"midpoint eps max {np.max(acc['mid_eps'][-1]):.4e}, mu max {np.max(acc['mid_mu'][-1]):.4e}")
    out = {k: np.concatenate(v) for k, v in acc.items()}
    for k, v in lows.items():
        out[f"low_{k}"] = np.array(max(v))
    out["sumS"] = np.array(sums["S"]); out["sumM"] = np.array(sums["M"])
    out["meta"] = np.array(json.dumps(dict(mesh=name, s=s, lo=lo, hi=hi, N=N, dev_P=dev_P, dev_U=dev_U, dev_V=dev_V, rV=rV,
                                           seconds=time.time() - t0)))
    np.savez(out_path, **out)
    log(f"done: {out_path}")


def launch2b(out_dir, jobs):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    ntet = {"0": 600, "1": 10800, "1m": 10800, "2w": 84000, "2wm": 84000}
    tasks = []
    for name, s, parts in PLAN:
        if s == 0:
            continue
        step = -(-ntet[name] // parts)
        for p in range(parts):
            lo_, hi_ = p * step, min((p + 1) * step, ntet[name])
            tag = f"{name}_2b_{p:03d}"
            if (out_dir / f"{tag}.npz").exists():
                continue
            tasks.append((tag, [sys.executable, "-s", "-B", str(Path(__file__)), "part2b", name, str(lo_), str(hi_),
                                str(out_dir / f"{tag}.npz"), str(out_dir / "prep2b.json")]))
    running = []
    t0 = time.time()
    while tasks or running:
        while tasks and len(running) < jobs:
            tag, cmd = tasks.pop(0)
            fh = open(out_dir / f"{tag}.log", "w")
            running.append((tag, subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT), fh))
        time.sleep(5)
        still = []
        for tag, pr, fh in running:
            if pr.poll() is None:
                still.append((tag, pr, fh))
            else:
                fh.close()
                print(f"[{time.time() - t0:7.1f}s] {tag} exit {pr.returncode}; {len(tasks)} queued", flush=True)
        running = still


# ------------------------------------------------------------------ step 2b: lift gates and the defect diagnostic
def gate_L1(C, rng, n=200):
    """L1: RK4 transport of A = s theta along the arc from x_e to its midpoint against V_e (background at s/2)."""
    V = C.background(0.25)["U"]
    E_ = np.array(C.edges)
    worst = 0.0
    for e in rng.choice(len(E_), size=min(n, len(E_)), replace=False):
        x, y = C.P[E_[e, 0]], C.P[E_[e, 1]]
        x = x / np.linalg.norm(x); y = y / np.linalg.norm(y)
        m = (x + y) / np.linalg.norm(x + y)
        T_ = rk4_transport(x, m, None, 0.0, steps=64)
        worst = max(worst, float(np.abs(T_ - V[e]).max() / np.abs(V[e]).max()))
    return worst


def gate_L2(C):
    """L2: on every edge, the reversed reading carried to the midpoint (half transport computed independently for the
    reversed arc) equals minus the midpoint coefficient."""
    rng = np.random.default_rng(11)
    E_ = np.array(C.edges)
    adU = C.background(0.5)["adU"]; adV = C.background(0.25)["adU"]
    X = rng.standard_normal((len(E_), 3))
    Y = np.einsum("eki,ek->ei", adV, X)                                     # Ad(V)^T X
    Pn = C.P / np.linalg.norm(C.P, axis=1)[:, None]
    th, u = L.geodesic(L.qm(Pn[E_[:, 1]]), L.qm(Pn[E_[:, 0]]))              # the reversed arc y -> x
    Vr = L.expu(th, u, 0.25)
    adVr = L.ad(Vr)
    Xrev = -np.einsum("eki,ek->ei", adU, X)                                 # -Ad(U_xy)^T X: the reading at y
    Yrev = np.einsum("eki,ek->ei", adVr, Xrev)                              # Ad(V_rev)^T X_rev
    return float(np.abs(Yrev + Y).max() / np.abs(Y).max())


def gate_L3(C, T, rng, nfaces=3000):
    """L3: tangential traces of the midpoint-lifted field on sampled shared faces, each cell with its own T_t."""
    adV = C.background(0.25)["adU"]
    faces = {}
    for ti, tet in enumerate(T):
        for o in range(4):
            faces.setdefault(tuple(int(v) for v in np.delete(tet, o)), []).append(ti)
    keys = list(faces)
    pick = rng.choice(len(keys), size=min(nfaces, len(keys)), replace=False)
    Xg = rng.standard_normal((C.nE, 3))
    worst = scale = tie = 0.0
    for kf in pick:
        f = keys[kf]
        mu = rng.dirichlet(np.ones(3))
        vals = []
        for ti in faces[f]:
            tet = [int(v) for v in T[ti]]
            X, E, Gi, _ = tet_float(C, tet)
            eidx = np.array([[C.eid[(tet[i], tet[j])] for i, j in PAIRS]])
            Tb = lift_blocks(adV, eidx, 0.0).m[0]                            # the runner's construction
            Bq = rng.standard_normal((18, 18)); Bq = Bq + Bq.T
            Xq = rng.standard_normal(18); Yq = np.einsum("pki,pi->pk", Tb, Xq.reshape(6, 3)).ravel()
            Tq = transform(lift_blocks(adV, eidx, 0.0), MR(Bq[None])).m[0]
            tie = max(tie, abs(float(Yq @ Bq @ Yq) - float(Xq @ Tq @ Xq)) / abs(float(Yq @ Bq @ Yq)))
            assert np.allclose(np.einsum("pki,pi->pk", Tb, Xq.reshape(6, 3)), np.einsum("pki,pk->pi", adV[eidx[0]], Xq.reshape(6, 3)))
            X6 = Xg[eidx[0]]
            Y6 = np.einsum("pki,pi->pk", Tb, X6)
            lam = np.zeros(4)
            for k_, v in enumerate(f):
                lam[tet.index(v)] = mu[k_]
            w = whitney_xi(Y6, lam)
            out = []
            for a, b in ((0, 1), (0, 2)):
                vx = Gi @ E @ (C.P[f[b]] - C.P[f[a]])
                out.append(vx @ w)
            vals.append(np.array(out))
        worst = max(worst, float(np.abs(vals[0] - vals[1]).max())); scale = max(scale, float(np.abs(vals[0]).max()))
    return worst / scale, len(pick), tie


def diag_D1(C, T, rng, n=2000):
    """D1 (not scored): |I_h(w(X))_e - X_e| / |X_e| on sampled edges for both lifts, by Duhamel quadrature along the edge."""
    L.S = 0.5
    adV = C.background(0.25)["adU"]
    cell_of = {}
    for ti, tet in enumerate(T):
        for i, j in PAIRS:
            cell_of.setdefault((int(tet[i]), int(tet[j])), (ti, PAIRS.index((i, j))))
    E_ = np.array(C.edges)
    pick = rng.choice(len(E_), size=min(n, len(E_)), replace=False)
    out = dict(pinned=[], midpoint=[], h=[])
    for e in pick:
        a, b = int(E_[e, 0]), int(E_[e, 1])
        ti, p = cell_of[(a, b)]
        tet = [int(v) for v in T[ti]]
        eidx = np.array([[C.eid[(tet[i], tet[j])] for i, j in PAIRS]])
        X6 = rng.standard_normal((6, 3))
        Tb = lift_blocks(adV, eidx, 0.0).m[0]
        x, y = C.P[a] / np.linalg.norm(C.P[a]), C.P[b] / np.linalg.norm(C.P[b])
        for lift, Y6 in (("pinned", X6), ("midpoint", np.einsum("pki,pi->pk", Tb, X6))):
            fld = tet_field(C, tet, Y6)
            I_ = L.duhamel(fld, x[None], y[None])[0]
            out[lift].append(float(np.linalg.norm(I_ - X6[p]) / np.linalg.norm(X6[p])))
        out["h"].append(float(np.arccos(np.clip(x @ y, -1, 1))))
    return {k: dict(max=float(np.max(v)), median=float(np.median(v)), max_over_h=float(np.max(np.array(v) / np.array(out["h"]))),
                    max_over_h2=float(np.max(np.array(v) / np.array(out["h"]) ** 2))) for k, v in out.items() if k != "h"} | dict(h_max=float(np.max(out["h"])))


def gates2b(out_path):
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)       # noqa: E731
    res = dict(L1={}, L2={}, L3={}, D1={})
    rng = np.random.default_rng(20261221)
    for name in MESHES:
        C, T = mesh_for(name)
        res["L1"][name] = gate_L1(C, rng)
        res["L2"][name] = gate_L2(C)
        l3, nf, tie = gate_L3(C, T, rng)
        res["L3"][name] = dict(rel=l3, faces=nf, transform_tie=tie)
        log(f"{name}: L1 {res['L1'][name]:.2e}, L2 {res['L2'][name]:.2e}, L3 {l3:.2e} over {nf} faces (transform tie {tie:.1e})")
        json.dump(res, open(out_path, "w"), indent=1)
        res["D1"][name] = diag_D1(C, T, rng)
        log(f"{name}: D1 {res['D1'][name]}")
        json.dump(res, open(out_path, "w"), indent=1)


def combine2b(out_dir, gates2b_path, step2_path, step2_gates_path, out_path):
    out_dir = Path(out_dir)
    G = json.load(open(gates2b_path)); S2 = json.load(open(step2_path))["runs"]; G2 = json.load(open(step2_gates_path))
    res = dict(registration="f4a4a290", runs={})
    sig12 = lambda x: f"{float(x):.11e}"                                     # noqa: E731
    for name in MESHES:
        files = sorted(out_dir.glob(f"{name}_2b_*.npz"))
        Z = [np.load(f) for f in files]
        metas = [json.loads(str(z["meta"])) for z in Z]
        order = np.argsort([m["lo"] for m in metas])
        Z = [Z[i] for i in order]; metas = [metas[i] for i in order]
        C, T = mesh_for(name)
        cover = [(m["lo"], m["hi"]) for m in metas]
        assert cover[0][0] == 0 and cover[-1][1] == len(T) and all(cover[i][1] == cover[i + 1][0] for i in range(len(cover) - 1)), cover
        cat = lambda k: np.concatenate([z[k] for z in Z])                    # noqa: E731
        h = cat("h")
        run = dict(mesh=name, N=metas[0]["N"], tets=int(len(T)), parts=len(Z), seconds=sum(m["seconds"] for m in metas),
                   dev_V=metas[0]["dev_V"], rV=metas[0]["rV"], h_max=float(h.max()))
        q = lambda a: [float(np.quantile(a, x)) for x in (0.5, 0.9, 0.99, 0.999)]   # noqa: E731
        for lift in ("pin", "mid"):
            eps, mu = cat(f"{lift}_eps"), cat(f"{lift}_mu")
            rE, rM = np.isfinite(eps), np.isfinite(mu)
            lowE = max((float(z[f"low_{lift}_E"][0]), int(z[f"low_{lift}_E"][1])) for z in Z)
            lowM = max((float(z[f"low_{lift}_M"][0]), int(z[f"low_{lift}_M"][1])) for z in Z)
            run[lift] = dict(unresolved_E=int((~rE).sum()), unresolved_M=int((~rM).sum()),
                             eps_upper=float(eps[rE].max()), eps_lower=lowE[0], eps_lower_cell=lowE[1], argmax_eps=int(np.argmax(np.where(rE, eps, -1))),
                             mu_upper=float(mu[rM].max()), mu_lower=lowM[0], mu_lower_cell=lowM[1],
                             eps_float_max=float(cat(f"{lift}_eps_f").max()), mu_float_max=float(cat(f"{lift}_mu_f").max()),
                             eps_quantiles=q(eps[rE]), mu_quantiles=q(mu[rM]),
                             eps_over_h=float((eps[rE] / h[rE]).max()), mu_over_h=float((mu[rM] / h[rM]).max()),
                             rungs_E=dict(zip(*[x.tolist() for x in np.unique(cat(f"{lift}_push_E")[rE], return_counts=True)])),
                             rungs_M=dict(zip(*[x.tolist() for x in np.unique(cat(f"{lift}_push_M")[rM], return_counts=True)])),
                             W2=dict(A=float(cat(f"{lift}_w2_A").max()), N=float(cat(f"{lift}_w2_N").max()), L=float(cat(f"{lift}_w2_L").max())))
        s2 = S2[f"{name}_sh"]
        run["L4"] = {k: dict(step2=s2[k], step2b=run["pin"][k], equal_12=sig12(s2[k]) == sig12(run["pin"][k]))
                     for k in ("eps_lower", "eps_upper", "mu_lower", "mu_upper")}
        sign_ok = cat("sign_ok").astype(bool)
        osign = coherent_orientation(T) * np.sign(cat("D4m"))
        vm, vr = cat("vol_m"), cat("vol_r")
        vol_mid = float(vm.sum()); vol_rad = float(vr.sum()) + len(vm) * UR * float(np.abs(vm).sum()) * 1.01
        run["W0a"] = dict(cone_signs_certified=bool(sign_ok.all()), same_oriented_sign=bool(np.all(osign == osign[0])),
                          volume=[vol_mid - vol_rad, vol_mid + vol_rad], contains_2pi2=bool(vol_mid - vol_rad <= 2 * math.pi ** 2 <= vol_mid + vol_rad))
        w3 = G2["W3"][f"{name}_sh"]
        sumS = sum(float(z["sumS"]) for z in Z); sumM = sum(float(z["sumM"]) for z in Z)
        run["W3"] = dict(rel_S=abs(sumS - w3["S"]) / abs(w3["S"]), rel_M=abs(sumM - w3["M"]) / abs(w3["M"]))
        run["A"] = dict(midpoint_upper=run["mid"]["eps_upper"], half_pinned_lower=0.5 * run["pin"]["eps_lower"],
                        met=run["mid"]["eps_upper"] <= 0.5 * run["pin"]["eps_lower"],
                        ratio_upper_to_pinned_lower=run["mid"]["eps_upper"] / run["pin"]["eps_lower"])
        res["runs"][name] = run
        print(f"{name}: pinned eps [{run['pin']['eps_lower']:.6g}, {run['pin']['eps_upper']:.6g}] mu [{run['pin']['mu_lower']:.6g}, "
              f"{run['pin']['mu_upper']:.6g}]; midpoint eps [{run['mid']['eps_lower']:.6g}, {run['mid']['eps_upper']:.6g}] mu "
              f"[{run['mid']['mu_lower']:.6g}, {run['mid']['mu_upper']:.6g}]; A {run['A']['met']} (ratio {run['A']['ratio_upper_to_pinned_lower']:.4g}); "
              f"L4 {all(v['equal_12'] for v in run['L4'].values())}; W2 mid {run['mid']['W2']}; W0a {run['W0a']['contains_2pi2']}; W3 {run['W3']}", flush=True)
    R = res["runs"]
    L1_ok = all(v <= 1e-10 for v in G["L1"].values())
    L2_ok = all(v <= 1e-13 for v in G["L2"].values())
    L3_ok = all(v["rel"] <= 1e-12 for v in G["L3"].values())
    L4_ok = all(all(v["equal_12"] for v in r["L4"].values()) for r in R.values())
    W0a_ok = all(r["W0a"]["cone_signs_certified"] and r["W0a"]["same_oriented_sign"] and r["W0a"]["contains_2pi2"] for r in R.values())
    W2_ok = all(max(r[l]["W2"].values()) <= 1e-4 for r in R.values() for l in ("pin", "mid"))
    W3_ok = all(r["W3"]["rel_S"] <= 1e-10 and r["W3"]["rel_M"] <= 1e-10 for r in R.values())
    A_ok = all(r["A"]["met"] for r in R.values())
    BE = 1.6 * R["2w"]["mid"]["eps_upper"] <= R["1"]["mid"]["eps_lower"]
    BM = 1.6 * R["2w"]["mid"]["mu_upper"] <= R["1"]["mid"]["mu_lower"]
    Cok = all(r[l]["unresolved_E"] == 0 and r[l]["unresolved_M"] == 0 for r in R.values() for l in ("pin", "mid"))
    res["gates"] = dict(L1=L1_ok, L2=L2_ok, L3=L3_ok, L4=L4_ok, W0a=W0a_ok, W2=W2_ok, W3=W3_ok, lift_gates_pass=L1_ok and L2_ok and L3_ok)
    res["tests"] = dict(A=A_ok, A_by_mesh={m: R[m]["A"]["met"] for m in MESHES}, B_energy=BE, B_mass=BM, B=BE and BM, C=Cok)
    res["reported"] = dict(moved_refinement_energy=dict(ratio=R["1m"]["mid"]["eps_lower"] / R["2wm"]["mid"]["eps_upper"]),
                           moved_refinement_mass=dict(ratio=R["1m"]["mid"]["mu_lower"] / R["2wm"]["mid"]["mu_upper"]),
                           symmetric_refinement_energy=dict(ratio=R["1"]["mid"]["eps_lower"] / R["2w"]["mid"]["eps_upper"]),
                           symmetric_refinement_mass=dict(ratio=R["1"]["mid"]["mu_lower"] / R["2w"]["mid"]["mu_upper"]))
    res["gate_values"] = G
    json.dump(res, open(out_path, "w"), indent=1)
    print(json.dumps(dict(gates=res["gates"], tests=res["tests"], reported=res["reported"]), indent=1))


# ------------------------------------------------------------------ Amendment 1: rule sizes from the a-priori remainder
def plan(out_path, cands=(5, 6, 7, 8, 10, 12, 14)):
    """For every tetrahedron of every mesh, the remainder bound of each integrand at each candidate N, relative to a
    floating scale of that block (its integrand at the centroid over 6); no block is integrated and no scheme block
    is touched. The chosen N per mesh is the smallest candidate, at least the registered one, with every ratio <= 1e-6."""
    registered = {"0": 8, "1": 8, "1m": 8, "2w": 5, "2wm": 5}
    res = {}
    lam_c = MR(np.full(4, 0.25))
    Wp, Wx = point_forms(lam_c)
    for name in MESHES:
        C, T = mesh_for(name)
        worst = {N: 0.0 for N in cands}
        for c0 in range(0, len(T), 4000):
            Tc = T[c0:c0 + 4000]
            geo = geometry(C.P, 0.0, Tc)
            pb = point_blocks(geo, lam_c, Wp, Wx, 0.5)
            sdd = geo["sdd"].m
            scale = {"K": np.abs(pb["K"].m).max((1, 2)) / sdd / 6, "Cv": np.abs(pb["K"].m).max((1, 2)) / sdd / 6,
                     "L": np.abs(pb["Lw"].m).max((1, 2)) / 6, "vol": pb["ir4"].m * sdd / 6}
            for N in cands:
                rem, _ = remainder(geo, N, 0.5)
                worst[N] = max(worst[N], max(float((rem[k] / scale[k]).max()) for k in rem))
        ok = [N for N in cands if N >= registered[name] and worst[N] <= 1e-6]
        res[name] = dict(registered=registered[name], worst_ratio={str(N): worst[N] for N in cands}, chosen=min(ok) if ok else None)
        print(name, res[name], flush=True)
    json.dump(res, open(out_path, "w"), indent=1)


# ------------------------------------------------------------------ combine the parts
def coherent_orientation(T):
    """sigma_t in {+1, -1} with sigma_t (-1)^i opposite on the two sides of every face (the face opposite local vertex
    i of the sorted tuple); raises if the complex is not orientable this way."""
    faces = {}
    for ti, tet in enumerate(T):
        for o in range(4):
            faces.setdefault(tuple(int(v) for v in np.delete(tet, o)), []).append((ti, o))
    nbr = [[] for _ in range(len(T))]
    for f, lst in faces.items():
        assert len(lst) == 2
        (a, ia), (b, ib) = lst
        nbr[a].append((b, ia, ib)); nbr[b].append((a, ib, ia))
    sig = np.zeros(len(T), int)
    sig[0] = 1
    stack = [0]
    while stack:
        a = stack.pop()
        for b, ia, ib in nbr[a]:
            want = -sig[a] * (-1) ** (ia + ib)
            if sig[b] == 0:
                sig[b] = want; stack.append(b)
            else:
                assert sig[b] == want, "not coherently orientable"
    assert np.all(sig != 0)
    return sig


def combine(out_dir, gates_path, out_path):
    out_dir = Path(out_dir)
    G = json.load(open(gates_path))
    res = dict(registration="a50a9ac0", amendment1="c417e805", runs={})
    for name, s, parts in PLAN:
        tag = f"{name}_s{'0' if s == 0 else 'h'}"
        files = sorted(out_dir.glob(f"{tag}_*.npz"))
        Z = [np.load(f) for f in files]
        metas = [json.loads(str(z["meta"])) for z in Z]
        order = np.argsort([m["lo"] for m in metas])
        Z = [Z[i] for i in order]; metas = [metas[i] for i in order]
        C, T = mesh_for(name)
        cover = [(m["lo"], m["hi"]) for m in metas]
        assert cover[0][0] == 0 and cover[-1][1] == len(T) and all(cover[i][1] == cover[i + 1][0] for i in range(len(cover) - 1)), cover
        cat = lambda k: np.concatenate([z[k] for z in Z])                    # noqa: E731
        eps, mu, h = cat("eps"), cat("mu"), cat("h")
        resolved_E, resolved_M = np.isfinite(eps), np.isfinite(mu)
        lowE = max((float(z["lowE"][0]), int(z["lowE"][1])) for z in Z)
        lowM = max((float(z["lowM"][0]), int(z["lowM"][1])) for z in Z)
        sign_ok = cat("sign_ok").astype(bool)
        sig = coherent_orientation(T)
        osign = sig * np.sign(cat("D4m"))
        vm, vr = cat("vol_m"), cat("vol_r")
        vol_mid = float(vm.sum()); vol_rad = float(vr.sum()) + len(vm) * UR * float(np.abs(vm).sum()) * 1.01
        two_pi2 = 2 * math.pi ** 2
        w3 = G["W3"].get(tag)
        sumS = sum(float(z["sumS"]) for z in Z); sumM = sum(float(z["sumM"]) for z in Z)
        q = lambda a: [float(np.quantile(a, x)) for x in (0.5, 0.9, 0.99, 0.999)]   # noqa: E731
        run = dict(mesh=name, s=s, N=metas[0]["N"], tets=int(len(T)), parts=len(Z), seconds=sum(m["seconds"] for m in metas),
                   dev_P=metas[0]["dev_P"], dev_U=metas[0]["dev_U"],
                   unresolved_E=int((~resolved_E).sum()), unresolved_M=int((~resolved_M).sum()),
                   eps_upper=float(eps[resolved_E].max()), eps_lower=lowE[0], eps_lower_cell=lowE[1],
                   mu_upper=float(mu[resolved_M].max()), mu_lower=lowM[0], mu_lower_cell=lowM[1],
                   eps_float_max=float(cat("eps_f").max()), mu_float_max=float(cat("mu_f").max()),
                   eps_quantiles=q(eps[resolved_E]), mu_quantiles=q(mu[resolved_M]),
                   eps_over_h=float((eps[resolved_E] / h[resolved_E]).max()), mu_over_h=float((mu[resolved_M] / h[resolved_M]).max()),
                   h_max=float(h.max()), argmax_eps=int(np.argmax(np.where(resolved_E, eps, -1))),
                   push_E=dict(zip(*[x.tolist() for x in np.unique(cat("push_E")[resolved_E], return_counts=True)])),
                   push_M=dict(zip(*[x.tolist() for x in np.unique(cat("push_M")[resolved_M], return_counts=True)])),
                   W2=dict(A=float(cat("w2_A").max()), N=float(cat("w2_N").max()), L=float(cat("w2_L").max()),
                           scheme_S=float(cat("w2_S").max()), scheme_M=float(cat("w2_M").max()),
                           remainder_K=float(cat("rem_K").max()), remainder_L=float(cat("rem_L").max())),
                   rho_min=float(cat("rho_min").min()),
                   W0a=dict(cone_signs_certified=bool(sign_ok.all()), same_oriented_sign=bool(np.all(osign == osign[0])),
                            volume=[vol_mid - vol_rad, vol_mid + vol_rad], contains_2pi2=bool(vol_mid - vol_rad <= two_pi2 <= vol_mid + vol_rad)),
                   W3=dict(parts_S=sumS, global_S=w3["S"], rel_S=abs(sumS - w3["S"]) / abs(w3["S"]),
                           parts_M=sumM, global_M=w3["M"], rel_M=abs(sumM - w3["M"]) / abs(w3["M"])) if w3 else None)
        res["runs"][tag] = run
        print(f"{tag}: {run['tets']} tets, unresolved {run['unresolved_E']}/{run['unresolved_M']}; eps [{run['eps_lower']:.6g}, "
              f"{run['eps_upper']:.6g}], mu [{run['mu_lower']:.6g}, {run['mu_upper']:.6g}]; W2 {run['W2']}; W0a {run['W0a']}; "
              f"W3 {run['W3']}", flush=True)
    R = res["runs"]
    sh = {m: R[f"{m}_sh"] for m in MESHES}
    W2_ok = all(max(r["W2"]["A"], r["W2"]["N"], r["W2"]["L"]) <= 1e-4 for r in R.values())
    W0a_ok = all(r["W0a"]["cone_signs_certified"] and r["W0a"]["same_oriented_sign"] and r["W0a"]["contains_2pi2"] for r in R.values())
    W3_ok = all(r["W3"] is not None and r["W3"]["rel_S"] <= 1e-10 and r["W3"]["rel_M"] <= 1e-10 for r in R.values())
    W4_ok = all(R[f"{m}_s0"]["eps_upper"] <= 1e-6 and R[f"{m}_s0"]["mu_upper"] <= 1e-6 for m in ("0", "1"))
    W0_ok = all(v["rel"] <= 1e-12 for v in G["W0"].values())
    W1_ok = G["W1"] <= 1e-7
    W5_ok = all(v <= 1e-4 for k, v in G["W5"].items() if k != "block_consistency")
    resolved = all(r["unresolved_E"] == 0 and r["unresolved_M"] == 0 for r in sh.values())
    R1 = W0_ok and W0a_ok and W5_ok and resolved
    R2E = 1.6 * sh["2w"]["eps_upper"] <= sh["1"]["eps_lower"]
    R2M = 1.6 * sh["2w"]["mu_upper"] <= sh["1"]["mu_lower"]
    R3 = all(sh[mv][k + "_lower"] > sh[m][k + "_upper"] for m, mv in (("1", "1m"), ("2w", "2wm")) for k in ("eps", "mu"))
    res["gates"] = dict(W0=W0_ok, W0a=W0a_ok, W1=W1_ok, W2=W2_ok, W3=W3_ok, W4=W4_ok, W5=W5_ok, all_resolved=resolved)
    res["predictions"] = dict(R1=R1, R2_energy=R2E, R2_mass=R2M, R2=R2E and R2M, R3=R3)
    res["target1_mass_below_1"] = {m: sh[m]["mu_upper"] < 1 for m in MESHES}
    res["gate_values"] = G
    json.dump(res, open(out_path, "w"), indent=1)
    print(json.dumps(dict(gates=res["gates"], predictions=res["predictions"]), indent=1))


# ------------------------------------------------------------------ the launcher
PLAN = [("0", 0.5, 1), ("1", 0.5, 8), ("1m", 0.5, 8), ("2w", 0.5, 40), ("2wm", 0.5, 40), ("0", 0.0, 1), ("1", 0.0, 8)]


def launch(out_dir, jobs):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    ntet = {"0": 600, "1": 10800, "1m": 10800, "2w": 84000, "2wm": 84000}
    tasks = []
    for name, s, parts in PLAN:
        step = -(-ntet[name] // parts)
        for p in range(parts):
            lo_, hi_ = p * step, min((p + 1) * step, ntet[name])
            tag = f"{name}_s{'0' if s == 0 else 'h'}_{p:03d}"
            if (out_dir / f"{tag}.npz").exists():
                continue
            tasks.append((tag, [sys.executable, "-s", "-B", str(Path(__file__)), "part", name, str(s), str(lo_), str(hi_),
                                str(out_dir / f"{tag}.npz"), str(out_dir / "prep.json")]))
    running = []
    t0 = time.time()
    while tasks or running:
        while tasks and len(running) < jobs:
            tag, cmd = tasks.pop(0)
            fh = open(out_dir / f"{tag}.log", "w")
            running.append((tag, subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT), fh))
        time.sleep(5)
        still = []
        for tag, pr, fh in running:
            if pr.poll() is None:
                still.append((tag, pr, fh))
            else:
                fh.close()
                print(f"[{time.time() - t0:7.1f}s] {tag} exit {pr.returncode}; {len(tasks)} queued", flush=True)
        running = still


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "part":
        run_part(sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7])
    elif cmd == "combine":
        combine(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "plan":
        plan(sys.argv[2])
    elif cmd == "prep2b":
        prep2b(sys.argv[2], sys.argv[3])
    elif cmd == "part2b":
        run_part2b(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6])
    elif cmd == "launch2b":
        launch2b(sys.argv[2], int(sys.argv[3]))
    elif cmd == "combine2b":
        combine2b(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6])
    elif cmd == "gates2b":
        gates2b(sys.argv[2])
    elif cmd == "merge_gates":
        merge_gates(sys.argv[2], sys.argv[3], *sys.argv[4:])
    elif cmd == "gates_part":
        gates_part(sys.argv[2], [x for x in sys.argv[3].split(",") if x], sys.argv[4] == "1", int(sys.argv[5]))
    elif cmd == "gates":
        gates(sys.argv[2])
    elif cmd == "prep":
        prep(sys.argv[2], tuple(sys.argv[3].split(",")) if len(sys.argv) > 3 else MESHES)
    elif cmd == "launch":
        launch(sys.argv[2], int(sys.argv[3]))
