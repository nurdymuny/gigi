"""Stage 1 operators: the builder's vector operator H + G G^* and ghost operator G^* G in sector j, at the
circle-symmetric background diag(a,b,b), assembled sparsely and split into U(1) charge blocks.

Same formulas as scripts/ricci_su3_test2_family.hessian_and_gauge. The spin representation is relabelled cyclically so
that the circle generator (frame axis 0) is diagonal on V_j; this is unitarily equivalent, so the spectra agree. The
charge Q = L_frame + s_g L_colour + s_v J_z commutes with both operators; its signs are fitted and checked.
"""
import math
from functools import lru_cache

import numpy as np
import scipy.sparse as sps

EPS = np.zeros((3, 3, 3))
for i, j, k in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
    EPS[i, j, k] = 1
    EPS[j, i, k] = -1
C = 2 * EPS                                   # frame brackets [e_i, e_j] = 2 eps_ijk e_k
F = EPS                                       # gauge structure constants (gauge basis e_a / 2)
J1 = np.array([[0, 0, 0], [0, 0, -1], [0, 1, 0]], float)


@lru_cache(maxsize=None)
def spin(j):
    """rho(e_0) = -2i J_z, rho(e_1) = -2i J_x, rho(e_2) = -2i J_y on V_j: [rho_a, rho_b] = 2 eps_abc rho_c."""
    s = j / 2
    m = np.arange(s, -s - 1, -1)
    d = len(m)
    Jz = np.diag(m).astype(complex)
    Jp = np.zeros((d, d), complex)
    for k in range(1, d):
        Jp[k - 1, k] = math.sqrt(s * (s + 1) - m[k] * (m[k] + 1))
    Jx, Jy = (Jp + Jp.conj().T) / 2, (Jp - Jp.conj().T) / (2j)
    rho = [sps.csr_matrix(-2j * X) for X in (Jz, Jx, Jy)]
    return rho, m


def adm(v):
    return np.einsum("a,acb->bc", v, F)


def background(a, b, t):
    return [2 * a * np.eye(3)[0] / math.sqrt(t), 2 * b * np.eye(3)[1], 2 * b * np.eye(3)[2]]


def operators(j, t, a, b):
    """(A, Gh): sparse vector operator H + G G^* (3rd x 3rd) and ghost operator G^* G (rd x rd)."""
    return operators_M(j, t, np.diag([a, b, b]).astype(float))


def background_M(Mth, t):
    """Builder rows 2 M_i / sqrt(g_i) for a general 3 x 3 theta-coefficient matrix (rows: frame, columns: colour)."""
    s = np.sqrt(np.array([t, 1.0, 1.0]))
    return [2 * np.asarray(Mth[i], float) / s[i] for i in range(3)]


def operators_M(j, t, Mth, with_G=False):
    """(A, Gh) at a general background M (theta coefficients); with_G=True also returns the gauge map G."""
    rho, _ = spin(j) if j > 0 else ([sps.csr_matrix((1, 1), dtype=complex)] * 3, None)
    d = j + 1
    r = 3
    g = np.array([t, 1.0, 1.0])
    s = np.sqrt(g)
    c = C * s[None, None, :] / (s[:, None, None] * s[None, :, None])
    M = background_M(Mth, t)
    Ir, Id = sps.identity(r, format="csr"), sps.identity(d, format="csr")
    n = r * d
    In = sps.identity(n, format="csr")
    deriv = [sps.kron(Ir, rho[i] / s[i], format="csr") for i in range(3)]
    ad = [sps.kron(sps.csr_matrix(adm(M[i])), Id, format="csr") for i in range(3)]
    L = [deriv[i] + ad[i] for i in range(3)]
    H = sps.csr_matrix((3 * n, 3 * n), dtype=complex)
    for (i, jj) in [(0, 1), (0, 2), (1, 2)]:
        blocks = [None, None, None]
        blocks[jj] = L[i]
        blocks[i] = -L[jj]
        for k in range(3):
            if c[i, jj, k] != 0:
                blocks[k] = -c[i, jj, k] * In
        D = sps.hstack([blk if blk is not None else sps.csr_matrix((n, n)) for blk in blocks], format="csr")
        H = H + D.conj().T @ D
    for (i, jj) in [(0, 1), (0, 2), (1, 2)]:
        Fij = adm(M[i]) @ M[jj] - sum(c[i, jj, k] * M[k] for k in range(3))
        if np.abs(Fij).max() == 0:
            continue
        P = np.einsum("a,bca->bc", Fij, F)
        blk = sps.kron(sps.csr_matrix(P), Id, format="csr")
        Z = [[None] * 3 for _ in range(3)]
        Z[i][jj] = blk
        Z[jj][i] = blk.T
        for x in range(3):
            if Z[x][x] is None:
                Z[x][x] = sps.csr_matrix((n, n))
        H = H + sps.bmat(Z, format="csr")
    H = 0.5 * (H + H.conj().T)
    G = sps.vstack(L, format="csr")
    A = H + G @ G.conj().T
    Gh = G.conj().T @ G
    if with_G:
        return A.tocsr(), Gh.tocsr(), G.tocsr()
    return A.tocsr(), Gh.tocsr()


# charge basis: diagonalise i*J1 on frame and colour, J_z already diagonal on V_j
_w, _U = np.linalg.eigh(1j * J1)
QF = np.round(_w).astype(int)                  # -1, 0, 1
U3 = _U


@lru_cache(maxsize=None)
def charge_basis(j, sg, sv):
    _, m = spin(j) if j > 0 else (None, np.array([0.0]))
    d = j + 1
    Wv = sps.kron(sps.kron(sps.csr_matrix(U3), sps.csr_matrix(U3)), sps.identity(d), format="csr")   # frame x colour x V
    Ws = sps.kron(sps.csr_matrix(U3), sps.identity(d), format="csr")                                  # colour x V
    qv = (2 * QF[:, None, None] + 2 * sg * QF[None, :, None] + sv * (2 * m)[None, None, :]).ravel()
    qs = (2 * sg * QF[:, None] + sv * (2 * m)[None, :]).ravel()
    return Wv, Ws, np.round(qv).astype(int), np.round(qs).astype(int)


def block_eigs(Mx, W, q):
    B = (W.conj().T @ Mx @ W).tocsr()
    out = []
    for val in np.unique(q):
        idx = np.nonzero(q == val)[0]
        sub = B[idx][:, idx].toarray()
        out.append(np.linalg.eigvalsh(0.5 * (sub + sub.conj().T)))
    return np.concatenate(out)


def fit_signs(j=4, t=1.7, a=0.6, b=0.3):
    """Signs (sg, sv) with every charge block exactly decoupled, for both operators."""
    A, Gh = operators(j, t, a, b)
    good = []
    for sg in (1, -1):
        for sv in (1, -1):
            Wv, Ws, qv, qs = charge_basis(j, sg, sv)
            Bv = (Wv.conj().T @ A @ Wv).toarray()
            Bs = (Ws.conj().T @ Gh @ Ws).toarray()
            off = max(np.abs(Bv[qv[:, None] != qv[None, :]]).max(), np.abs(Bs[qs[:, None] != qs[None, :]]).max())
            if off < 1e-12:
                good.append((sg, sv))
    assert len(good) >= 1, "no charge decoupling"
    return good[0]


def spectra(j, t, a, b, signs):
    A, Gh = operators(j, t, a, b)
    Wv, Ws, qv, qs = charge_basis(j, *signs)
    return block_eigs(A, Wv, qv), block_eigs(Gh, Ws, qs)
