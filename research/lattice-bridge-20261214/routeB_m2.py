"""Route B, milestone M2 (registration: docs/research/lattice-routeB-registration-2026-12-15.md, amendment 1): the
twisted Whitney-Wilson Hessian at the restricted midpoint s = 1/2.

Conventions, read off stageB_measure. A link field X_e on e = (x, y), x < y, perturbs U_e -> exp(X_e) U_e and lives
at x; the same perturbation read on the reversed link lives at y and is -Ad(U_yx) X_e. For a triangle with base point a
and loop a -> b -> c -> a the linearised holonomy at a is
    L X = X_{a->b} + Ad(U_ab) X_{b->c} - Ad(W0) X_{a->c},      W0 = U_ab U_bc U_ca.
At s = 0 the Wilson Hessian is exactly sum_t *2(t) |L_t X|^2, with mass *1.

The twist (amendment 1, fixed before any s = 1/2 spectrum): in each tetrahedron and for each of the 24 orderings of its
vertices, every edge field is read at the edge's first vertex in that ordering, and every face field (the linearised
holonomy) at the face's first vertex with the face's loop in that order; all are carried along one link to the
ordering's first vertex; the scalar Whitney masses pair them; the 24 results are averaged. The Wilson curl-curl part is
made canonical the same way, by averaging |L X|^2 over each triangle's three base points.
    M1W  = twisted Whitney 1-form mass                     KW = twisted Whitney curl-curl
    KDEC = sum_t *2(t) mean_a |L^(a)_t X|^2                R  = H - KDEC (curvature coupling and cos corrections)
    variant (a): HW = KW + R, with mass M1W.
usage: python3.11 routeB_m2.py LEVEL       (runs the checks: s = 0 identities, brute force on single tetrahedra,
                                            equivariance, local gauge covariance, positivity of M1W)
"""
import itertools
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp
from scipy.sparse.linalg import eigsh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageB_measure as SB                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402

PAIRS = list(itertools.combinations(range(4), 2))
TRIPLES = list(itertools.combinations(range(4), 3))
PERMS = list(itertools.permutations(range(4)))


def perm_sign(seq):
    s = 1
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if seq[i] > seq[j]:
                s = -s
    return s


def tet_geometry(P, T):
    """Barycentric gradients (nT, 4, 3) in an orthonormal frame of each flat tetrahedron's affine hull, and volumes."""
    X = P[T]
    A = X[:, 1:] - X[:, :1]
    Q, _ = np.linalg.qr(np.transpose(A, (0, 2, 1)))
    Y = np.einsum("tva,tak->tvk", X - X[:, :1], Q)
    Mx = np.concatenate([Y, np.ones(Y.shape[:2] + (1,))], axis=2)
    coef = np.linalg.inv(Mx)
    g = np.transpose(coef[:, :3, :], (0, 2, 1))
    vol = np.abs(np.linalg.det(Y[:, 1:] - Y[:, :1])) / 6
    return g, vol


def whitney_batch(P, T):
    """Scalar Whitney 1- and 2-form mass matrices for a batch of flat tetrahedra: (nT, 6, 6) and (nT, 4, 4)."""
    g, vol = tet_geometry(P, T)
    Lm = vol[:, None, None] * (np.ones((4, 4)) + np.eye(4))[None] / 20
    G = np.einsum("tak,tbk->tab", g, g)
    M1 = np.zeros((len(T), 6, 6))
    for p, (i, j) in enumerate(PAIRS):
        for q, (k, l) in enumerate(PAIRS):
            M1[:, p, q] = Lm[:, i, k] * G[:, j, l] - Lm[:, i, l] * G[:, j, k] - Lm[:, j, k] * G[:, i, l] + Lm[:, j, l] * G[:, i, k]
    cr = {(i, j): np.cross(g[:, i], g[:, j]) for i in range(4) for j in range(4) if i != j}

    def terms(i, j, k):
        return [(i, cr[(j, k)]), (j, cr[(k, i)]), (k, cr[(i, j)])]
    M2 = np.zeros((len(T), 4, 4))
    for p, f in enumerate(TRIPLES):
        for q, h in enumerate(TRIPLES):
            M2[:, p, q] = 4 * sum(Lm[:, a, b] * np.einsum("tk,tk->t", u, v) for a, u in terms(*f) for b, v in terms(*h))
    return M1, M2


def tets_of(C):
    if getattr(C, "tets", None) is None:
        from scipy.spatial import ConvexHull
        C.tets = np.unique(np.sort(ConvexHull(C.P).simplices, axis=1), axis=0)
    return np.sort(np.array(C.tets), axis=1)


def local_frames(C, adU, T):
    """Global link ids of each tetrahedron's six edges, and A[t, x, y] = Ad(U_{t_x t_y}) (identity for x = y)."""
    eidx = np.array([[C.eid[(int(t[i]), int(t[j]))] for i, j in PAIRS] for t in T])
    A = np.broadcast_to(np.eye(3), (len(T), 4, 4, 3, 3)).copy()
    for p, (i, j) in enumerate(PAIRS):
        A[:, i, j] = adU[eidx[:, p]]
        A[:, j, i] = np.transpose(adU[eidx[:, p]], (0, 2, 1))
    return eidx, A


def xdir(A, x, y):
    """X_{x->y} as a 3x3 map from the stored field of the edge {x, y} (stored at its lower vertex)."""
    return np.broadcast_to(np.eye(3), (A.shape[0], 3, 3)) if x < y else -A[:, x, y]


def face_blocks(A, order):
    """The linearised holonomy at order[0] for the loop order[0] -> order[1] -> order[2] -> order[0], as 3x3 blocks on
    the stored fields of the face's three edges: {(lo, hi): block}."""
    a, b, c = order
    return {(min(a, b), max(a, b)): xdir(A, a, b),
            (min(b, c), max(b, c)): A[:, a, b] @ xdir(A, b, c),
            (min(a, c), max(a, c)): -(A[:, a, b] @ A[:, b, c] @ A[:, c, a]) @ xdir(A, a, c)}


def m1_average(M1t, A):
    acc = np.zeros((len(M1t), 6, 6, 3, 3))
    for sig in PERMS:
        b = sig[0]; r = {v: k for k, v in enumerate(sig)}
        R = np.empty((len(M1t), 6, 3, 3))
        for p, (i, j) in enumerate(PAIRS):
            R[:, p] = A[:, b, i] if r[i] < r[j] else A[:, b, j] @ A[:, j, i]
        acc += np.einsum("tpq,tpai,tqaj->tpqij", M1t, R, R, optimize=True)
    return acc / 24


def k_average(M2t, A):
    acc = np.zeros((len(M2t), 6, 6, 3, 3))
    for sig in PERMS:
        base = sig[0]; r = {v: k for k, v in enumerate(sig)}
        Cm = np.zeros((len(M2t), 4, 6, 3, 3))
        for f, tri in enumerate(TRIPLES):
            order = tuple(sorted(tri, key=lambda v: r[v]))
            s_f = perm_sign(order)
            carry = A[:, base, order[0]]
            for (x, y), blk in face_blocks(A, order).items():
                Cm[:, f, PAIRS.index((x, y))] = s_f * (carry @ blk)
        acc += np.einsum("tfg,tfpai,tgqaj->tpqij", M2t, Cm, Cm, optimize=True)
    return acc / 24


C3 = np.zeros((4, 4, 4))                          # int_T l_a l_b l_c dV / vol = (multiplicity factorials) / 120
for _a, _b, _c in itertools.product(range(4), repeat=3):
    C3[_a, _b, _c] = np.prod([math.factorial(int(k)) for k in np.bincount([_a, _b, _c], minlength=4)]) / 120.0


def curvature_integrals(g, vol):
    """I[t, f, p, q] = int_T W_f . (W_p x W_q) dV, exact (the integrand is cubic in the barycentric coordinates)."""
    G = np.einsum("tak,tbk->tab", g, g)

    def bc(x, y, z, w):                           # (g_x x g_y) . (g_z x g_w), Binet-Cauchy
        return G[:, x, z] * G[:, y, w] - G[:, x, w] * G[:, y, z]
    I = np.zeros((len(g), 4, 6, 6))
    for f, (i, j, k) in enumerate(TRIPLES):
        for p, (a1, a2) in enumerate(PAIRS):
            for q, (b1, b2) in enumerate(PAIRS):
                terms = [(a1, b1, a2, b2, 1.0), (a1, b2, a2, b1, -1.0), (a2, b1, a1, b2, -1.0), (a2, b2, a1, b1, 1.0)]
                tot = 0.0
                for a, b, c in ((i, j, k), (j, k, i), (k, i, j)):
                    for m, n, y, z, sg in terms:
                        tot = tot + sg * C3[a, m, n] * bc(b, c, y, z)
                I[:, f, p, q] = 2 * vol * tot
    return I


def su2_log_coords(W):
    """TAU-basis coordinates of log W for a batch of SU(2) matrices (rotation angle below pi)."""
    P = 0.5 * (W - np.conj(np.transpose(W, (0, 2, 1))))
    c = np.stack([(-2 * np.einsum("ab,tba->t", SB.TAU[i], P)).real for i in range(3)], 1)
    sin_phi = 0.5 * np.linalg.norm(c, axis=1)
    cos_phi = 0.5 * np.einsum("taa->t", W).real
    phi = np.arctan2(sin_phi, cos_phi)
    safe = np.where(sin_phi > 0, sin_phi, 1.0)
    return c * np.where(sin_phi > 0, phi / safe, 1.0)[:, None]


def cross_mat(v):
    O = np.zeros(v.shape[:-1] + (3, 3))
    O[..., 0, 1] = -v[..., 2]; O[..., 0, 2] = v[..., 1]; O[..., 1, 0] = v[..., 2]
    O[..., 1, 2] = -v[..., 0]; O[..., 2, 0] = -v[..., 1]; O[..., 2, 1] = v[..., 0]
    return O


def local_U(U, eidx):
    Ul = np.zeros((len(eidx), 4, 4, 2, 2), complex)
    for x in range(4):
        Ul[:, x, x] = np.eye(2)
    for p, (i, j) in enumerate(PAIRS):
        Ul[:, i, j] = U[eidx[:, p]]
        Ul[:, j, i] = np.conj(np.transpose(U[eidx[:, p]], (0, 2, 1)))
    return Ul


def cw_average(I, A, Ul):
    """The Whitney curvature coupling sum_{f,p,q} I_fpq F_f . (X_p x X_q), every quantity read and carried per ordering
    as in m1_average and k_average (F_f = log of the face holonomy at its first vertex), averaged over the 24 orderings."""
    acc = np.zeros((len(I), 6, 6, 3, 3))
    for sig in PERMS:
        base = sig[0]; r = {v: k for k, v in enumerate(sig)}
        R = np.empty((len(I), 6, 3, 3))
        for p, (i, j) in enumerate(PAIRS):
            R[:, p] = A[:, base, i] if r[i] < r[j] else A[:, base, j] @ A[:, j, i]
        Fx = np.zeros((len(I), 4, 3, 3))
        for f, tri in enumerate(TRIPLES):
            a, b, c = sorted(tri, key=lambda v: r[v])
            W0 = Ul[:, a, b] @ Ul[:, b, c] @ Ul[:, c, a]
            Fx[:, f] = cross_mat(perm_sign((a, b, c)) * np.einsum("tij,tj->ti", A[:, base, a], su2_log_coords(W0)))
        S = -np.einsum("tfpq,tfij->tpqij", I, Fx)                 # F . (u x v) = -u^T [F]_x v
        acc += np.einsum("tpai,tpqab,tqbj->tpqij", R, S, R, optimize=True)
    return acc / 24


def kdec_blocks(C, adU):
    """Per triangle: *2(t) times the mean over the three base points of L^(a)T L^(a), on the stored fields of its edges."""
    tri = np.array(C.tris)
    LOC = [(0, 1), (1, 2), (0, 2)]
    e = np.array([[C.eid[(int(t[i]), int(t[j]))] for i, j in LOC] for t in tri])
    A = np.broadcast_to(np.eye(3), (len(tri), 3, 3, 3, 3)).copy()
    for p, (i, j) in enumerate(LOC):
        A[:, i, j] = adU[e[:, p]]
        A[:, j, i] = np.transpose(adU[e[:, p]], (0, 2, 1))
    acc = np.zeros((len(tri), 3, 3, 3, 3))
    for order in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        Lm = np.zeros((len(tri), 3, 3, 3))
        for (x, y), blk in face_blocks(A, order).items():
            Lm[:, LOC.index((x, y))] = blk
        acc += np.einsum("tpai,tqaj->tpqij", Lm, Lm)
    return e, acc * (C.star2 / 3)[:, None, None, None, None]


def assemble(blocks, idx, n):
    r = 3 * idx[:, :, None, None, None] + np.arange(3)[None, None, None, :, None]
    c = 3 * idx[:, None, :, None, None] + np.arange(3)[None, None, None, None, :]
    r, c = np.broadcast_arrays(r, c)
    M = sp.csr_matrix((blocks.ravel(), (r.ravel(), c.ravel())), shape=(3 * n, 3 * n))
    return 0.5 * (M + M.T)


def build(C, bg, chunk=12000):
    T = tets_of(C)
    n3 = 3 * C.nE
    M1W = sp.csr_matrix((n3, n3)); KW = sp.csr_matrix((n3, n3)); CW = sp.csr_matrix((n3, n3))
    for c0 in range(0, len(T), chunk):
        Tc = T[c0:c0 + chunk]
        M1t, M2t = whitney_batch(C.P, Tc)
        eidx, A = local_frames(C, bg["adU"], Tc)
        M1W = M1W + assemble(m1_average(M1t, A), eidx, C.nE)
        KW = KW + assemble(k_average(M2t, A), eidx, C.nE)
        g, vol = tet_geometry(C.P, Tc)
        CW = CW + assemble(cw_average(curvature_integrals(g, vol), A, local_U(bg["U"], eidx)), eidx, C.nE)
    e3, kb = kdec_blocks(C, bg["adU"])
    KDEC = assemble(kb, e3, C.nE)
    H = C.hessian(bg)
    R = (H - KDEC).tocsr()
    return dict(M1W=M1W.tocsr(), KW=KW.tocsr(), CW=CW.tocsr(), KDEC=KDEC.tocsr(), H=H, R=R, HW=(KW + R).tocsr(),
                HWb=(KW + CW).tocsr(), T=T)


# ------------------------------------------------------------------ checks
def coords(Xm):
    return np.array([(-2 * np.trace(SB.TAU[i] @ Xm)).real for i in range(3)])


def mat(xi):
    return np.einsum("i,iab->ab", xi, SB.TAU)


def brute_tet(C, bg, t, X6):
    """Independent single-tetrahedron evaluation of the averaged quadratic forms, from SU(2) matrices and central
    differences of the actual holonomies (no Ad matrices, no shared index logic)."""
    U = bg["U"]
    M1t, M2t = whitney_batch(C.P, t[None])
    M1t, M2t = M1t[0], M2t[0]

    def link(x, y, eps):                      # perturbed U_{t_x -> t_y}
        lo, hi = min(x, y), max(x, y)
        e = C.eid[(int(t[lo]), int(t[hi]))]
        Ue = sla.expm(eps * mat(X6[PAIRS.index((lo, hi))])) @ U[e]
        return Ue if x < y else Ue.conj().T

    def deriv(fun):
        h = 1e-6
        return (fun(h) - fun(-h)) / (2 * h)
    q1 = q2 = 0.0
    for sig in PERMS:
        base = sig[0]; r = {v: k for k, v in enumerate(sig)}
        c1 = []
        for (i, j) in PAIRS:
            n, o = (i, j) if r[i] < r[j] else (j, i)
            fld = deriv(lambda e: link(n, o, e) @ link(n, o, 0.0).conj().T)          # field read at n, loop n -> o
            sgn = 1.0 if n == i else -1.0
            Cb = np.eye(2) if base == n else link(base, n, 0.0)
            c1.append(sgn * coords(Cb @ fld @ Cb.conj().T))
        c2 = []
        for tri in TRIPLES:
            a, b, c = sorted(tri, key=lambda v: r[v])
            W0 = link(a, b, 0.0) @ link(b, c, 0.0) @ link(c, a, 0.0)
            fld = deriv(lambda e: link(a, b, e) @ link(b, c, e) @ link(c, a, e) @ W0.conj().T)
            Cb = np.eye(2) if base == a else link(base, a, 0.0)
            c2.append(perm_sign((a, b, c)) * coords(Cb @ fld @ Cb.conj().T))
        c1, c2 = np.array(c1), np.array(c2)
        q1 += float(np.einsum("pq,pa,qa->", M1t, c1, c1)); q2 += float(np.einsum("pq,pa,qa->", M2t, c2, c2))
    return q1 / 24, q2 / 24


def brute_cw(C, bg, t, X6):
    """Independent single-tetrahedron evaluation of the averaged curvature coupling: explicit Whitney forms at the
    five points of the degree-3 rule (-4/5 at the centroid, 9/20 at (1/2, 1/6, 1/6, 1/6)), SU(2) matrices, logm."""
    U = bg["U"]
    g, vol = tet_geometry(C.P, t[None]); g, vol = g[0], vol[0]
    pts = [np.full(4, 0.25)] + [np.where(np.arange(4) == k, 0.5, 1 / 6) for k in range(4)]
    wts = [-0.8] + [0.45] * 4

    def link(x, y):
        lo, hi = min(x, y), max(x, y)
        Ue = U[C.eid[(int(t[lo]), int(t[hi]))]]
        return Ue if x < y else Ue.conj().T

    def adm(Um, xi):
        return coords(Um @ mat(xi) @ Um.conj().T)
    total = 0.0
    for sig in PERMS:
        base = sig[0]; r = {v: k for k, v in enumerate(sig)}
        Xs = []
        for (i, j) in PAIRS:
            x0 = X6[PAIRS.index((i, j))]
            n = i if r[i] < r[j] else j
            fld = x0 if n == i else -adm(link(j, i), x0)
            Cb = np.eye(2) if base == n else link(base, n)
            Xs.append((1.0 if n == i else -1.0) * adm(Cb, fld))
        Fs = []
        for tri in TRIPLES:
            a, b, c = sorted(tri, key=lambda v: r[v])
            xi = coords(sla.logm(link(a, b) @ link(b, c) @ link(c, a)))
            Cb = np.eye(2) if base == a else link(base, a)
            Fs.append(perm_sign((a, b, c)) * adm(Cb, xi))
        val = 0.0
        for lam, wq in zip(pts, wts):
            Wp = [lam[i] * g[j] - lam[j] * g[i] for (i, j) in PAIRS]
            Wf = [2 * (lam[i] * np.cross(g[j], g[k]) + lam[j] * np.cross(g[k], g[i]) + lam[k] * np.cross(g[i], g[j]))
                  for (i, j, k) in TRIPLES]
            FW = sum(np.outer(Fs[f], Wf[f]) for f in range(4))
            aa = sum(np.outer(np.cross(Xs[p], Xs[q]), np.cross(Wp[p], Wp[q])) for p in range(6) for q in range(6))
            val += wq * float(np.sum(FW * aa))
        total += val * vol
    return total / 24


def random_su2(rng, n):
    q = rng.standard_normal((n, 4)); q /= np.linalg.norm(q, axis=1)[:, None]
    a, b = q[:, 0] + 1j * q[:, 1], q[:, 2] + 1j * q[:, 3]
    return np.stack([np.stack([a, b], -1), np.stack([-b.conj(), a.conj()], -1)], -2)


if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:6.1f}s] {s}", flush=True)       # noqa: E731
    level = sys.argv[1] if len(sys.argv) > 1 else "1"
    C = SB.Complex(int(level)) if level in ("0", "1") else L2.ComplexV2(L2.ALPHA_V2W)
    T = tets_of(C)
    cnt = np.zeros(len(C.tris), int)
    fidx = {tuple(int(v) for v in f): k for k, f in enumerate(C.tris)}
    for t in T:
        for i, j, k in TRIPLES:
            cnt[fidx[(int(t[i]), int(t[j]), int(t[k]))]] += 1
    log(f"level {level}: {C.n} points, {C.nE} links, {len(C.tris)} triangles, {len(T)} tetrahedra (E - V = {C.nE - C.n}); "
        f"every triangle in exactly two tetrahedra: {bool((cnt == 2).all())}")
    rng = np.random.default_rng(7)
    # (1) s = 0: the twisted objects reduce to the scalar Whitney ones and the Wilson Hessian
    bg0 = C.background(0.0)
    O0 = build(C, bg0)
    import routeB_m1 as B1
    D0, D1, M1s, M2s, _ = B1.assemble(C)
    I3 = sp.eye(3)
    r = lambda X, Y: abs(X - Y).max() / abs(Y).max()                           # noqa: E731
    log(f"s = 0: |CW| {abs(O0['CW']).max():.1e}; |M1W - M1 (x) I3| {r(O0['M1W'], sp.kron(M1s, I3)):.1e}; |KW - D1^T M2 D1 (x) I3| "
        f"{r(O0['KW'], sp.kron(D1.T @ M2s @ D1, I3)):.1e}; |KDEC - H| {r(O0['KDEC'], O0['H']):.1e}; |R| / |H| "
        f"{abs(O0['R']).max() / abs(O0['H']).max():.1e}")
    # (2) s = 1/2: brute force on single tetrahedra
    bg = C.background(0.5)
    O = build(C, bg)
    worst = worst_c = 0.0
    for ti in rng.choice(len(T), 6, replace=False):
        t = T[ti]
        X6 = rng.standard_normal((6, 3))
        eidx, A = local_frames(C, bg["adU"], t[None])
        M1t, M2t = whitney_batch(C.P, t[None])
        b1 = m1_average(M1t, A)[0]; b2 = k_average(M2t, A)[0]
        v1 = float(np.einsum("pqij,pi,qj->", b1, X6, X6)); v2 = float(np.einsum("pqij,pi,qj->", b2, X6, X6))
        w1, w2 = brute_tet(C, bg, t, X6)
        worst = max(worst, abs(v1 - w1) / abs(w1), abs(v2 - w2) / abs(w2))
        g_, vol_ = tet_geometry(C.P, t[None])
        b3 = cw_average(curvature_integrals(g_, vol_), A, local_U(bg["U"], eidx))[0]
        v3 = float(np.einsum("pqij,pi,qj->", b3, X6, X6)); w3 = brute_cw(C, bg, t, X6)
        worst_c = max(worst_c, abs(v3 - w3) / abs(w3))
    log(f"s = 1/2: vectorised vs brute force (matrices, central differences of holonomies) on 6 tetrahedra: {worst:.1e}; "
        f"curvature coupling vs quadrature (explicit Whitney forms, logm): {worst_c:.1e}")
    # (3) equivariance under the left and right actions
    X = rng.standard_normal((3 * C.nE, 2))
    eq = {}
    for name in ("M1W", "KW", "CW", "KDEC", "R", "HW", "HWb"):
        Mx = O[name]; ref = X.T @ (Mx @ X); w_ = 0.0
        for side in ("L", "R"):
            for k in (7, 33, 91):
                gX = C.apply_rep(k, side, X.reshape(C.nE, 3, -1), bg["adU"]).reshape(X.shape)
                w_ = max(w_, float(abs(gX.T @ (Mx @ gX) - ref).max() / abs(ref).max()))
        eq[name] = w_
    log("s = 1/2: equivariance (six group elements) " + ", ".join(f"{k} {v:.1e}" for k, v in eq.items()))
    # (4) local gauge covariance: U_e -> g_x U_e g_y^-1, X_e -> Ad(g_x) X_e
    g = random_su2(rng, C.n)
    E = np.array(C.edges)
    Ug = np.einsum("eab,ebc,edc->ead", g[E[:, 0]], bg["U"], g[E[:, 1]].conj())
    bgg = dict(U=Ug, adU=SB.ad_batch(Ug))
    Og = build(C, bgg)
    adg = SB.ad_batch(g)
    Xg = np.einsum("eij,ejm->eim", adg[E[:, 0]], X.reshape(C.nE, 3, -1)).reshape(X.shape)
    gc = {name: float(abs(Xg.T @ (Og[name] @ Xg) - X.T @ (O[name] @ X)).max() / abs(X.T @ (O[name] @ X)).max())
          for name in ("M1W", "KW", "CW", "KDEC", "H", "HW", "HWb")}
    log("s = 1/2: gauge covariance (random g at every vertex) " + ", ".join(f"{k} {v:.1e}" for k, v in gc.items()))
    # (5) symmetry and positivity of M1W; sizes
    sym = max(float(abs(O[k] - O[k].T).max()) for k in ("M1W", "KW", "HW"))
    lmin = float(eigsh(O["M1W"], k=1, sigma=0, which="LM", return_eigenvectors=False)[0]) if C.nE < 20000 else float("nan")
    log(f"s = 1/2: symmetry {sym:.1e}; smallest eigenvalue of M1W {lmin:.4e} (diagonal *1 ranges "
        f"[{C.star1.min():.4e}, {C.star1.max():.4e}]); |R| / |H| {abs(O['R']).max() / abs(O['H']).max():.2e}; "
        f"nnz: M1W {O['M1W'].nnz}, HW {O['HW'].nnz}, H {O['H'].nnz}")
