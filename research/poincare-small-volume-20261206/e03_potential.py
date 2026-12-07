"""E0.3: the Yang-Mills energy on the enlarged slow space, by exact quadrature on S^3.

Fields on 2I\\S^3_t: A_i = M_i + a_i(x), i = frame index (orthonormal frame, builder units: gauge vectors in the basis
e/2, M_i = 2 M_theta[i] / sqrt(g_i)), with a in sector 12 written through the 2I-invariant vector u of V_12:
    a_i^c(x) = sum_r psi_{i c r} h_r(x),   h_r(x) = Re < u, R(x) w_r >,
R the spin-6 representation (rho(e_k) = -2i J_k, stage1_ops conventions), {h_r} orthonormal in the Haar average.
Energy density (builder normalisation): E_avg = < (1/2) sum_{i<j} |F_ij|^2 >, with
    F_ij = E_i A_j - E_j A_i + A_i x A_j - c_ij^k A_k,  E_k h = Re < u, R(x) rho_k w > / s_k,  c = 2 eps s_k/(s_i s_j).
Quadrature: Hopf coordinates z1 = cos(eta) e^{i xi1}, z2 = sin(eta) e^{i xi2}, u = sin^2 eta; trapezoid in xi (50 points
each) and Gauss-Legendre in u (13 points). The integrand is a polynomial of degree <= 48 in (z, zbar), so this is exact.
"""
import json
import math
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.linalg import expm

import stage1_ops as OPS

PHI = (1 + 5 ** 0.5) / 2
EPS = np.zeros((3, 3, 3))
for i, j, k in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
    EPS[i, j, k] = 1
    EPS[j, i, k] = -1


def quadrature(n_xi=50, n_u=13):
    xi = 2 * np.pi * np.arange(n_xi) / n_xi
    gu, gw = np.polynomial.legendre.leggauss(n_u)
    u = 0.5 * (gu + 1)
    w = 0.5 * gw
    X1, X2, U = np.meshgrid(xi, xi, u, indexing="ij")
    W = np.broadcast_to(w, X1.shape) / (n_xi * n_xi)
    c, s = np.sqrt(1 - U), np.sqrt(U)
    q = np.stack([c * np.cos(X1), c * np.sin(X1), s * np.cos(X2), s * np.sin(X2)], -1).reshape(-1, 4)
    return q, W.reshape(-1)


def rho(j):
    r, _ = OPS.spin(j)
    return [np.asarray(x.todense()) for x in r]


def rep(q, R):
    """Spin representation of the unit quaternion q = q0 + q1 i + q2 j + q3 k, i,j,k = e_0, e_1, e_2."""
    q0 = max(-1.0, min(1.0, q[0]))
    phi = math.acos(q0)
    v = np.asarray(q[1:])
    nv = np.linalg.norm(v)
    if nv < 1e-15:
        th = np.zeros(3) if q0 > 0 else np.array([math.pi, 0, 0])
    else:
        th = phi * v / nv
    return expm(th[0] * R[0] + th[1] * R[1] + th[2] * R[2])


def group_2i(root):
    d = json.loads((root / "docs/papers/berger-poincare/model-2i.json").read_text())
    return [np.array([(a + b * PHI) / 2 for a, b in qq]) for qq in d["quaternions"]]


class Sector12:
    def __init__(self, root, n_xi=50, n_u=13):
        self.R = rho(12)
        G = group_2i(root)
        # invariant vector u: common fixed vector of R(gamma), gamma in 2I
        Avg = sum(rep(g, self.R) for g in G) / len(G)
        w, V = np.linalg.eig(Avg)
        k = int(np.argmin(np.abs(w - 1)))
        assert abs(w[k] - 1) < 1e-9 and np.sum(np.abs(w - 1) < 1e-6) == 1, "expected one invariant"
        self.u = V[:, k] / np.linalg.norm(V[:, k])
        for g in G:
            assert np.linalg.norm(rep(g, self.R).conj().T @ self.u - self.u) < 1e-9
        self.q, self.W = quadrature(n_xi, n_u)
        Rx = np.stack([rep(qq, self.R) for qq in self.q])                # (N,13,13)
        self.g = np.einsum("m,nmk->nk", self.u.conj(), Rx)                 # g_k(x) = <u, R(x) e_k>
        # real function space {Re(g w)} : 26 real parameters, 13-dimensional image
        P = np.concatenate([np.eye(13), 1j * np.eye(13)], 1)               # columns: w = e_n, i e_n
        vals = np.real(self.g @ P)                                         # (N,26)
        Gram = vals.T @ (self.W[:, None] * vals)
        ev, EV = np.linalg.eigh(Gram)
        keep = ev > 1e-10 * ev.max()
        assert keep.sum() == 13, keep.sum()
        Wr = P @ (EV[:, keep] / np.sqrt(ev[keep]))                         # complex coefficient vectors w_r (13,13)
        self.wr = Wr
        self.h = np.real(self.g @ Wr)                                      # (N,13) orthonormal real functions
        self.dh = [np.real(self.g @ (self.R[k] @ Wr)) for k in range(3)]   # E_k h before 1/s_k

    def check_orthonormal(self):
        return float(np.abs(self.h.T @ (self.W[:, None] * self.h) - np.eye(13)).max())


def background(Mth, t):
    s = np.sqrt(np.array([t, 1.0, 1.0]))
    return np.array([2 * np.asarray(Mth[i], float) / s[i] for i in range(3)])  # (frame, colour)


def field(S, psi, t):
    """a[N,i,c] and its frame derivatives da[N,k,i,c] for psi[i,c,r]."""
    s = np.sqrt(np.array([t, 1.0, 1.0]))
    a = np.einsum("nr,icr->nic", S.h, psi)
    da = np.stack([np.einsum("nr,icr->nic", S.dh[k], psi) / s[k] for k in range(3)], 1)
    return a, da


def curvature(S, Mth, psi, t):
    s = np.sqrt(np.array([t, 1.0, 1.0]))
    M = background(Mth, t)
    a, da = field(S, psi, t)
    A = M[None] + a                                                       # (N,i,c)
    F = {}
    for (i, j) in [(0, 1), (0, 2), (1, 2)]:
        val = da[:, i, j] - da[:, j, i] + np.cross(A[:, i], A[:, j])
        for k in range(3):
            if EPS[i, j, k]:
                val = val - 2 * EPS[i, j, k] * s[k] / (s[i] * s[j]) * A[:, k]
        F[(i, j)] = val
    return F


def energy(S, Mth, psi, t):
    F = curvature(S, Mth, psi, t)
    dens = 0.5 * sum((F[p] ** 2).sum(-1) for p in F)
    return float((S.W * dens).sum())


def basis_index():
    return [(i, c, r) for i in range(3) for c in range(3) for r in range(13)]


def hessian_sector12(S, Mth, t):
    """Exact Hessian of E_avg in the 117 orthonormal sector-12 coordinates at psi = 0."""
    s = np.sqrt(np.array([t, 1.0, 1.0]))
    M = background(Mth, t)
    F0 = {}
    for (i, j) in [(0, 1), (0, 2), (1, 2)]:
        v = np.cross(M[i], M[j])
        for k in range(3):
            if EPS[i, j, k]:
                v = v - 2 * EPS[i, j, k] * s[k] / (s[i] * s[j]) * M[k]
        F0[(i, j)] = v
    f = np.zeros((3, 3, 3))
    for (i, j), v in F0.items():
        f[i, j], f[j, i] = v, -v
    idx = basis_index()
    pairs = [(0, 1), (0, 2), (1, 2)]
    Lin = np.zeros((len(idx), len(S.W), 3, 3))
    E3 = np.eye(3)
    for n, (ia, ca, r) in enumerate(idx):
        a = np.zeros((len(S.W), 3, 3))
        a[:, ia, ca] = S.h[:, r]
        da = np.zeros((len(S.W), 3, 3, 3))
        for k in range(3):
            da[:, k, ia, ca] = S.dh[k][:, r] / s[k]
        for p, (i, j) in enumerate(pairs):
            v = da[:, i, j] - da[:, j, i] + np.cross(M[i][None], a[:, j]) + np.cross(a[:, i], M[j][None])
            for k in range(3):
                if EPS[i, j, k]:
                    v = v - 2 * EPS[i, j, k] * s[k] / (s[i] * s[j]) * a[:, k]
            Lin[n, :, p] = v
    Hs = np.einsum("anpc,n,bnpc->ab", Lin, S.W, Lin)
    for x, (ia, ca, ra) in enumerate(idx):
        for y, (ib, cb, rb) in enumerate(idx):
            if ra == rb:
                Hs[x, y] += f[ia, ib] @ np.cross(E3[ca], E3[cb])
    return 0.5 * (Hs + Hs.T)
