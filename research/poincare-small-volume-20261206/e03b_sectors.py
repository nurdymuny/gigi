"""E0.3 second order: the Yang-Mills energy on 2I\\S^3_t with sectors 0, 12, 20 and 24 (each surviving once on the
quotient), and its exact gradient by the adjoint form.

y = [M_theta (9) | psi_12 (3*3*13) | psi_20 (3*3*21) | psi_24 (3*3*25)] = 540 real coordinates by default; any list of
sectors with one invariant each (e.g. js=(12, 20, 24, 30): 819 coordinates, with n_xi=122, n_u=31, exact to degree 120).
a_i^c(x) = sum_j sum_r psi_j[i,c,r] h_j,r(x), h_j orthonormal real functions built from the 2I-invariant vector of V_j.
Quadrature: Hopf product rule with 98 x 98 trapezoid points and 25 Gauss-Legendre nodes in u = sin^2(eta); exact for
polynomials of degree <= 96, which bounds |F|^2 for fields up to spin 12 (sector 24).
Gradient: dE = < sum_pairs F_ij . dF_ij >, with
  dF_ij = E_i da_j - E_j da_i + A_i x da_j + da_i x A_j - sum_k c_ijk da_k,
so dE = < G_a . da > + < sum_k G_da[k] . E_k da >, projected onto each sector's basis functions.
"""
import numpy as np

import e03_potential as P
import stage1_ops as OPS

PAIRS = [(0, 1), (0, 2), (1, 2)]


class Sectors:
    def __init__(self, root, js=(12, 20, 24), n_xi=98, n_u=25, chunk=20000):
        self.js = js
        self.q, self.W = P.quadrature(n_xi, n_u)
        G = P.group_2i(root)
        self.h, self.dh, self.dim, self.u, self.wr, self.g = {}, {}, {}, {}, {}, {}
        for j in js:
            R = P.rho(j)
            Avg = sum(P.rep(g, R) for g in G) / len(G)
            w, V = np.linalg.eig(Avg)
            k = int(np.argmin(np.abs(w - 1)))
            assert abs(w[k] - 1) < 1e-9 and np.sum(np.abs(w - 1) < 1e-6) == 1, ("invariant count", j)
            u = V[:, k] / np.linalg.norm(V[:, k])
            g = np.empty((len(self.W), j + 1), dtype=complex)
            for lo in range(0, len(self.W), chunk):       # chunked: the full stack is N x (j+1)^2 complex
                Rx = np.stack([P.rep(qq, R) for qq in self.q[lo:lo + chunk]])
                g[lo:lo + chunk] = np.einsum("m,nmk->nk", u.conj(), Rx)
            d = j + 1
            Pm = np.concatenate([np.eye(d), 1j * np.eye(d)], 1)
            vals = np.real(g @ Pm)
            Gram = vals.T @ (self.W[:, None] * vals)
            ev, EV = np.linalg.eigh(Gram)
            keep = ev > 1e-10 * ev.max()
            assert keep.sum() == d, (j, keep.sum())
            Wr = Pm @ (EV[:, keep] / np.sqrt(ev[keep]))
            self.u[j], self.wr[j], self.g[j] = u, Wr, g
            self.h[j] = np.real(g @ Wr)
            self.dh[j] = [np.real(g @ (R[k_] @ Wr)) for k_ in range(3)]
            self.dim[j] = 9 * d
        self.offsets = {}
        off = 9
        for j in js:
            self.offsets[j] = off
            off += self.dim[j]
        self.n = off

    def orthonormality(self):
        return max(float(np.abs(self.h[j].T @ (self.W[:, None] * self.h[j]) - np.eye(j + 1)).max()) for j in self.js)

    def split(self, y):
        M = np.asarray(y[:9]).reshape(3, 3)
        psi = {j: np.asarray(y[self.offsets[j]:self.offsets[j] + self.dim[j]]).reshape(3, 3, j + 1) for j in self.js}
        return M, psi

    def fields(self, y, t):
        s = np.sqrt(np.array([t, 1.0, 1.0]))
        M, psi = self.split(y)
        A = np.broadcast_to(2 * M / s[:, None], (len(self.W), 3, 3)).copy()
        dA = np.zeros((len(self.W), 3, 3, 3))
        for j in self.js:
            A += np.einsum("nr,icr->nic", self.h[j], psi[j])
            for k in range(3):
                dA[:, k] += np.einsum("nr,icr->nic", self.dh[j][k], psi[j]) / s[k]
        return A, dA, s

    def energy_grad(self, y, t=1.0):
        A, dA, s = self.fields(y, t)
        N = len(self.W)
        Ga = np.zeros((N, 3, 3))
        Gda = np.zeros((N, 3, 3, 3))
        E = 0.0
        for (i, j) in PAIRS:
            F = dA[:, i, j] - dA[:, j, i] + np.cross(A[:, i], A[:, j])
            for k in range(3):
                if P.EPS[i, j, k]:
                    F = F - 2 * P.EPS[i, j, k] * s[k] / (s[i] * s[j]) * A[:, k]
            E += 0.5 * float((self.W * (F * F).sum(-1)).sum())
            Fw = F * self.W[:, None]
            Ga[:, j] += np.cross(Fw, A[:, i])
            Ga[:, i] += np.cross(A[:, j], Fw)
            for k in range(3):
                if P.EPS[i, j, k]:
                    Ga[:, k] -= 2 * P.EPS[i, j, k] * s[k] / (s[i] * s[j]) * Fw
            Gda[:, i, j] += Fw
            Gda[:, j, i] -= Fw
        g = np.zeros(self.n)
        g[:9] = (Ga.sum(0) * (2 / s)[:, None]).ravel()
        for jj in self.js:
            gj = np.einsum("nic,nr->icr", Ga, self.h[jj])
            for k in range(3):
                gj += np.einsum("nic,nr->icr", Gda[:, k], self.dh[jj][k]) / s[k]
            g[self.offsets[jj]:self.offsets[jj] + self.dim[jj]] = gj.ravel()
        return E, g

    def hessian_sector(self, j, Mth, t, chunk=8000):
        """Exact Hessian in sector j's coordinates at a homogeneous background (control against the builder)."""
        s = np.sqrt(np.array([t, 1.0, 1.0]))
        M = 2 * np.asarray(Mth) / s[:, None]
        f = np.zeros((3, 3, 3))
        for (i, k) in PAIRS:
            v = np.cross(M[i], M[k])
            for q in range(3):
                if P.EPS[i, k, q]:
                    v = v - 2 * P.EPS[i, k, q] * s[q] / (s[i] * s[k]) * M[q]
            f[i, k], f[k, i] = v, -v
        d = j + 1
        idx = [(i, c, r) for i in range(3) for c in range(3) for r in range(d)]
        n = len(idx)
        H = np.zeros((n, n))
        for lo in range(0, len(self.W), chunk):
            hi = min(len(self.W), lo + chunk)
            w = self.W[lo:hi]
            Lin = np.zeros((n, hi - lo, 3, 3))
            for x, (ia, ca, r) in enumerate(idx):
                a = np.zeros((hi - lo, 3, 3)); a[:, ia, ca] = self.h[j][lo:hi, r]
                da = np.zeros((hi - lo, 3, 3, 3))
                for k in range(3):
                    da[:, k, ia, ca] = self.dh[j][k][lo:hi, r] / s[k]
                for p, (i, k2) in enumerate(PAIRS):
                    v = da[:, i, k2] - da[:, k2, i] + np.cross(M[i][None], a[:, k2]) + np.cross(a[:, i], M[k2][None])
                    for q in range(3):
                        if P.EPS[i, k2, q]:
                            v = v - 2 * P.EPS[i, k2, q] * s[q] / (s[i] * s[k2]) * a[:, q]
                    Lin[x, :, p] = v
            H += np.einsum("anpc,n,bnpc->ab", Lin, w, Lin)
        E3 = np.eye(3)
        for x, (ia, ca, ra) in enumerate(idx):
            for z, (ib, cb, rb) in enumerate(idx):
                if ra == rb:
                    H[x, z] += f[ia, ib] @ np.cross(E3[ca], E3[cb])
        return 0.5 * (H + H.T)
