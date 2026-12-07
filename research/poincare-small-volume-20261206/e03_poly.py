"""E0.3: the truncated classical potential V_S(z) on the 18-dimensional slow space z = (M, psi), as an exact quartic
polynomial. F(z) = sum_a z_a F_a(x) + sum_{a<=b} z_a z_b F_ab(x) (no constant term); V = < (1/2) sum_{i<j} |F_ij|^2 >.
Coefficients are Gram matrices of the F_a and F_ab, computed by the exact quadrature of e03_potential.py.
z[0:9] = M_theta (row-major, frame i, colour c); z[9:18] = coordinates in the orthonormal soft basis (the 9-fold
sector-12 multiplet at t = 1, eigenvalue 144 - 44 lambda of the Hessian on M = lambda * 1)."""
import itertools
import math

import numpy as np

import e03_potential as P

PAIRS = [(0, 1), (0, 2), (1, 2)]


def build(S, soft, t, chunk=1500):
    s = np.sqrt(np.array([t, 1.0, 1.0]))
    N = len(S.W)
    n = 18
    quad = [(a, b) for a in range(n) for b in range(a, n)]
    G2 = np.zeros((n, n))
    G3 = np.zeros((n, len(quad)))
    G4 = np.zeros((len(quad), len(quad)))
    for lo in range(0, N, chunk):
        hi = min(N, lo + chunk)
        w = S.W[lo:hi]
        m = hi - lo
        A = np.zeros((n, m, 3, 3))
        dA = np.zeros((n, m, 3, 3, 3))
        for a in range(9):
            i, c = divmod(a, 3)
            A[a, :, i, c] = 2.0 / s[i]
        for k in range(9):
            psi = soft[:, k].reshape(3, 3, 13)
            A[9 + k] = np.einsum("nr,icr->nic", S.h[lo:hi], psi)
            for q in range(3):
                dA[9 + k, :, q] = np.einsum("nr,icr->nic", S.dh[q][lo:hi], psi) / s[q]
        FL = np.zeros((n, m, 3, 3))
        for p, (i, j) in enumerate(PAIRS):
            v = dA[:, :, i, j] - dA[:, :, j, i]
            for k in range(3):
                if P.EPS[i, j, k]:
                    v = v - 2 * P.EPS[i, j, k] * s[k] / (s[i] * s[j]) * A[:, :, k]
            FL[:, :, p] = v
        FQ = np.zeros((len(quad), m, 3, 3))
        for q_, (a, b) in enumerate(quad):
            for p, (i, j) in enumerate(PAIRS):
                v = np.cross(A[a, :, i], A[b, :, j])
                if a != b:
                    v = v + np.cross(A[b, :, i], A[a, :, j])
                FQ[q_, :, p] = v
        FLw = FL * w[None, :, None, None]
        G2 += np.einsum("amxy,bmxy->ab", FLw, FL)
        G3 += np.einsum("amxy,qmxy->aq", FLw, FQ)
        G4 += np.einsum("pmxy,qmxy->pq", FQ * w[None, :, None, None], FQ)
    return dict(G2=G2, G3=G3, G4=G4, quad=quad)


class Poly:
    def __init__(self, T):
        self.G2, self.G3, self.G4, self.quad = T["G2"], T["G3"], T["G4"], T["quad"]
        self.qa = np.array([a for a, b in self.quad])
        self.qb = np.array([b for a, b in self.quad])

    def mono(self, z):
        return z[self.qa] * z[self.qb]

    def value(self, z):
        m = self.mono(z)
        return 0.5 * z @ self.G2 @ z + z @ self.G3 @ m + 0.5 * m @ self.G4 @ m

    def grad(self, z):
        m = self.mono(z)
        n = len(z)
        # d m_q / d z_c = z_b [a=c] + z_a [b=c]
        Dm = np.zeros((len(m), n))
        Dm[np.arange(len(m)), self.qa] += z[self.qb]
        Dm[np.arange(len(m)), self.qb] += z[self.qa]
        return self.G2 @ z + self.G3 @ m + Dm.T @ (self.G3.T @ z) + Dm.T @ (self.G4 @ m)

    def hess(self, z, h=1e-6):
        n = len(z)
        H = np.zeros((n, n))
        for c in range(n):
            e = np.zeros(n)
            e[c] = h
            H[:, c] = (self.grad(z + e) - self.grad(z - e)) / (2 * h)
        return 0.5 * (H + H.T)
