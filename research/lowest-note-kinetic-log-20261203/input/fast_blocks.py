"""fast_blocks.py

Sector blocks of the Yang-Mills Hessian on the Berger sphere S^3_t at a homogeneous background, with eigenvectors.

Conventions. sigma^k are the left-invariant one-forms of S^3 = SU(2) with d sigma^1 = -2 sigma^2 ^ sigma^3 (cyclic); the orthonormal coframe is
theta = (sqrt t sigma^1, sigma^2, sigma^3). The background is A = M_ka theta^k T_a with [T_a, T_b] = eps_abc T_c and T_a orthonormal, so the
Maurer-Cartan form is M = 2 diag(1/sqrt t, 1, 1). The energy is E = (1/2) |F|^2, B = *F has components B_ia = -c_i M_ia + cof(M)_ia with
c = (2 sqrt t, 2/sqrt t, 2/sqrt t), and the Hessian form is Q(a) = |curl_A a|^2 + <B, *[a ^ a]>.

A fluctuation in left sector j has coefficient functions in the matrix elements of spin j/2; the left-invariant frame fields act on the
right index through K_k = -2 i J_k, [K_i, K_j] = 2 eps_ijk K_k. The block acts on C^3 (form) x C^3 (colour) x C^(j+1) and occurs j + 1 times.
The slice is the orthogonal complement of the gauge directions D_A lambda.
"""
import math
import numpy as np

EPS = np.zeros((3, 3, 3))
for _i, _j, _k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)): EPS[_i, _j, _k] = 1.0; EPS[_i, _k, _j] = -1.0


def spin(j):
    """Spin matrices (J_1, J_2, J_3) of spin j/2, dimension j + 1."""
    d = j + 1; s = j/2.0; m = s - np.arange(d); Jz = np.diag(m).astype(complex); Jp = np.zeros((d, d), complex)
    for a in range(1, d): Jp[a - 1, a] = math.sqrt(s*(s + 1) - m[a]*(m[a] + 1))
    return (Jp + Jp.conj().T)/2, (Jp - Jp.conj().T)/(2j), Jz


def frame(t, j):
    """The orthonormal frame fields e_k = X_k / (sqrt t, 1, 1) on the sector, and c = (2 sqrt t, 2/sqrt t, 2/sqrt t)."""
    J = spin(j); sc = (math.sqrt(t), 1.0, 1.0); return [-2j*J[k]/sc[k] for k in range(3)], np.array([2*math.sqrt(t), 2/math.sqrt(t), 2/math.sqrt(t)])


def magnetic(M, t):
    """B_ia = -c_i M_ia + cof(M)_ia and the energy density |B|^2 / 2."""
    M = np.asarray(M, float); c = np.array([2*math.sqrt(t), 2/math.sqrt(t), 2/math.sqrt(t)])
    cof = 0.5*np.einsum("ijk,abc,ja,kb->ic", EPS, EPS, M, M); B = -c[:, None]*M + cof; return B, 0.5*float((B*B).sum())


def curl(M, t, j):
    """Matrix of curl_A on C^3 (form) x C^3 (colour) x C^(j+1): (curl_A a)_ia = eps_ijk (e_j a_ka + eps_abc M_jb a_kc) - c_i a_ia."""
    M = np.asarray(M, float); e, c = frame(t, j); d = j + 1; I3 = np.eye(3); Id = np.eye(d)
    L = -np.kron(np.kron(np.diag(c), I3), Id).astype(complex)
    for k in range(3):
        L += np.kron(np.kron(EPS[:, k, :], I3), e[k])
        for b in range(3):
            if M[k, b] != 0.0: L += M[k, b]*np.kron(np.kron(EPS[:, k, :], EPS[:, b, :]), Id)
    return L


def hessian(M, t, j):
    """The full Hessian block (9(j+1) square, Hermitian)."""
    L = curl(M, t, j); B, _ = magnetic(M, t); G9 = np.einsum("ic,ijk,abc->jakb", B, EPS, EPS).reshape(9, 9); H = L.conj().T @ L + np.kron(G9, np.eye(j + 1)); return 0.5*(H + H.conj().T)


def gauge(M, t, j):
    """Gauge directions: (D_A lambda)_ka = e_k lambda_a + eps_abc M_kb lambda_c, as a 9(j+1) x 3(j+1) matrix."""
    M = np.asarray(M, float); e, _ = frame(t, j); d = j + 1; G = np.zeros((9*d, 3*d), complex)
    for k in range(3):
        u = np.zeros((3, 1)); u[k, 0] = 1.0; G += np.kron(np.kron(u, np.eye(3)), e[k])
        for b in range(3):
            if M[k, b] != 0.0: G += M[k, b]*np.kron(np.kron(u, EPS[:, b, :]), np.eye(d))
    return G


def slice_basis(M, t, j, tol=1e-9):
    """Orthonormal basis of the slice (columns)."""
    G = gauge(M, t, j); U, s, _ = np.linalg.svd(G, full_matrices=True); rank = int((s > tol*max(1.0, s.max() if len(s) else 1.0)).sum()); return U[:, rank:]


def slice_modes(M, t, j):
    """Eigenvalues mu (ascending) and eigenvectors (columns, in the full 9(j+1) space) of the Hessian compressed to the slice."""
    N = slice_basis(M, t, j); H = N.conj().T @ hessian(M, t, j) @ N; mu, V = np.linalg.eigh(0.5*(H + H.conj().T)); return mu, N @ V
