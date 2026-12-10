"""F3 (registered in docs/research/poincare-floer-F3-prereg-2026-12-10.md, 9f6b8d27, before this code was written):
spectral flow of K_a = [[0, d_a^*], [d_a, *d_a]] from alpha (Maurer-Cartan) to beta (y819_descended.npy) on the
Poincare sphere 2I \\ SU(2), round metric, in the basis of 2I-invariant fields of every surviving sector j <= J_K.

Construction
- Basis: for each surviving sector j, the j+1 real orthonormal functions h_{j,r} built exactly as e03b_sectors
  (Re <u, R(x) w>), with R = e03_potential.rho(j) (the conventions of the builder and of F2), evaluated by the
  factorisation R(q) = exp(a R0) exp(eta R1) exp(b R0) of the Hopf-coordinate quadrature points (checked against
  e03_potential.rep). Sector 0: the constant 1.
- Frame derivatives E_k act inside each sector: E_k h = h C_k, C_k = <h, E_k h> (exact under the rule).
- D_i = E_i + A_i x . ; A_i x b in colour space is sum_a eps_{c a c'} A_i^a, integrated against the basis:
  G_{ia}[n, n'] = sum_x W A_i^a h_n h_n' with a Hopf product rule exact to degree >= 2 J_K + 30.
- K: (f, b) -> (-sum_i D_i b_i, (D_k f + sum_ij eps_ijk D_i b_j - 2 b_k)_k). Real symmetric in this basis.
- beta's field is evaluated by the original e03b_sectors code on its own rule (exact to degree 120) and projected onto
  this basis there (exact: degree <= 30), so the result does not depend on that code's internal basis choice.
- SF(alpha -> beta) = N_neg(K_alpha) - N_neg(K_beta) at J_K in {36, 44, 50}; crossings along the straight segment
  A(s) = (1-s) A_alpha + s A_beta are located. Secondary: theta -> beta with Floer's rule (theta kernel positive).
Controls K1-K4 as registered. Writes f3_spectral_flow.json.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PV = HERE.parent / "poincare-small-volume-20261206"
sys.path.insert(0, str(PV))
sys.path.insert(0, str(HERE))
import e03_potential as P  # noqa: E402
import f2_spectral_flow as F2  # noqa: E402

ROOT = HERE.parents[1]
EPS = P.EPS
SURV = [j for j, m in enumerate(F2.molien(60)) if m]


def hopf_rule(n_xi, n_u):
    q, W = P.quadrature(n_xi, n_u)
    xi = 2 * np.pi * np.arange(n_xi) / n_xi
    gu, _ = np.polynomial.legendre.leggauss(n_u)
    u = 0.5 * (gu + 1)
    X1, X2, U = np.meshgrid(xi, xi, u, indexing="ij")
    return q, W, X1.ravel(), X2.ravel(), np.arange(n_u)[None, None, :].repeat(n_xi, 0).repeat(n_xi, 1).ravel(), u


class Sector:
    """The 2I-invariant real basis of sector j, evaluated fast on a Hopf rule."""

    def __init__(self, j, G2I):
        self.j, self.d = j, j + 1
        R = P.rho(j)
        self.R = R
        Avg = sum(P.rep(g, R) for g in G2I) / len(G2I)
        w, V = np.linalg.eig(Avg)
        k = int(np.argmin(np.abs(w - 1)))
        assert abs(w[k] - 1) < 1e-9 and np.sum(np.abs(w - 1) < 1e-6) == 1, ("invariant count", j)
        self.u = V[:, k] / np.linalg.norm(V[:, k])
        lam, Vr = np.linalg.eigh(1j * R[0])               # R0 = Vr diag(-i lam) Vr^H
        self.lam, self.Vr = lam, Vr

    def g(self, X1, X2, iu, u):
        """g(x) = u^H R(q(x)) for all points; q = exp(a e0) exp(eta e1) exp(b e0), a = (X1+X2)/2, b = (X1-X2)/2."""
        eta = np.arcsin(np.sqrt(u))
        Emid = [self.Vr.conj().T @ P.expm(e * self.R[1]) @ self.Vr for e in eta]
        p = self.u.conj() @ self.Vr
        a, b = 0.5 * (X1 + X2), 0.5 * (X1 - X2)
        P1 = p[None, :] * np.exp(-1j * np.outer(a, self.lam))
        P2 = np.empty_like(P1)
        for k, E in enumerate(Emid):
            m = iu == k
            P2[m] = P1[m] @ E
        P3 = P2 * np.exp(-1j * np.outer(b, self.lam))
        return P3 @ self.Vr.conj().T

    def fit(self, gvals, W):
        d = self.d
        Pm = np.concatenate([np.eye(d), 1j * np.eye(d)], 1)
        vals = np.real(gvals @ Pm)
        Gram = vals.T @ (W[:, None] * vals)
        ev, EV = np.linalg.eigh(Gram)
        keep = ev > 1e-10 * ev.max()
        assert keep.sum() == d, (self.j, keep.sum())
        self.Wr = Pm @ (EV[:, keep] / np.sqrt(ev[keep]))

    def h(self, gvals):
        return np.real(gvals @ self.Wr)

    def dh(self, gvals, k):
        return np.real(gvals @ (self.R[k] @ self.Wr))


def build(JK, sectors, A_beta_coef, n_xi, n_u, chunk=40000):
    """Basis Gram, derivative matrices and colour-coupling integrals for beta, on a rule exact to degree >= 2 JK + 30.
    The basis is fixed (fitted once); its orthonormality on this rule is control K3."""
    js = [j for j in SURV if j <= JK]
    q, W, X1, X2, iu, u = hopf_rule(n_xi, n_u)
    nf = sum(j + 1 for j in js)
    off = {}
    o = 0
    for j in js:
        off[j] = o
        o += j + 1
    Gram = np.zeros((nf, nf))
    C = [np.zeros((nf, nf)) for _ in range(3)]
    Gb = np.zeros((3, 3, nf, nf))       # beta: (frame i, colour a)
    for lo in range(0, len(W), chunk):
        sl = slice(lo, lo + chunk)
        w = W[sl]
        H = np.zeros((len(w), nf))
        dH = [np.zeros((len(w), nf)) for _ in range(3)]
        for j in js:
            if j == 0:
                H[:, off[0]] = 1.0
                continue
            gv = sectors[j].g(X1[sl], X2[sl], iu[sl], u)
            H[:, off[j]:off[j] + j + 1] = sectors[j].h(gv)
            for k in range(3):
                dH[k][:, off[j]:off[j] + j + 1] = sectors[j].dh(gv, k)
        Hw = H * w[:, None]
        Gram += Hw.T @ H
        for k in range(3):
            C[k] += Hw.T @ dH[k]
        Ab = H[:, :A_beta_coef.shape[-1]] @ A_beta_coef.reshape(9, -1).T if A_beta_coef is not None else None
        if Ab is not None:
            Ab = Ab.reshape(len(w), 3, 3)
            for i in range(3):
                for a in range(3):
                    Gb[i, a] += Hw.T @ (H * Ab[:, i, a][:, None])
    return js, off, nf, Gram, C, Gb


def dmat(C, Gc, i):
    """D_i on (colour, basis): kron(I3, C_i) + sum_a kron(E_a, G_ia), (E_a)_{c c'} = eps_{c a c'}."""
    nf = C[i].shape[0]
    D = np.kron(np.eye(3), C[i])
    for a in range(3):
        Ea = np.array([[EPS[c, a, cp] for cp in range(3)] for c in range(3)])
        D += np.kron(Ea, Gc[i, a])
    return D


def kmat(C, Gc):
    D = [dmat(C, Gc, i) for i in range(3)]
    N = D[0].shape[0]
    K = np.zeros((4 * N, 4 * N))
    blk = lambda a: slice(a * N, (a + 1) * N)  # noqa: E731
    for i in range(3):
        K[blk(0), blk(1 + i)] -= D[i]
        K[blk(1 + i), blk(0)] += D[i]
    for k in range(3):
        for i in range(3):
            for jj in range(3):
                if EPS[i, jj, k]:
                    K[blk(1 + k), blk(1 + jj)] += EPS[i, jj, k] * D[i]
        K[blk(1 + k), blk(1 + k)] -= 2 * np.eye(N)
    return K


def main():
    t0 = time.time()
    G2I = P.group_2i(ROOT)
    out = dict(controls={}, runs={})
    # factorisation check against e03_potential.rep
    rng = np.random.default_rng(1)
    S12 = Sector(12, G2I)
    q, W, X1, X2, iu, u = hopf_rule(16, 6)
    idx = rng.choice(len(W), 40, replace=False)
    gfast = S12.g(X1[idx], X2[idx], iu[idx], u)
    gref = np.array([S12.u.conj() @ P.rep(q[n], S12.R) for n in idx])
    out["controls"]["factorisation_max_dev"] = float(np.abs(gfast - gref).max())
    print("factorisation", out["controls"]["factorisation_max_dev"], flush=True)
    # beta's field from the original builder on its own rule, projected onto this basis there
    import e03b_sectors as B
    yb = np.load(PV / "y819_descended.npy")
    Sb = B.Sectors(ROOT, js=(12, 20, 24, 30), n_xi=122, n_u=31)
    Ab_pts, _, _ = Sb.fields(yb, 1.0)                       # (N, frame, colour), includes 2 M
    _, Wb, bX1, bX2, biu, bu = hopf_rule(122, 31)
    sectors = {j: Sector(j, G2I) for j in SURV if 0 < j <= 50}
    beta_js = [0, 12, 20, 24, 30]
    for j in sectors:                                        # one fixed basis, fitted once on the 122 x 31 rule
        sectors[j].fit(sectors[j].g(bX1, bX2, biu, bu), Wb)
    Hb = np.concatenate([np.ones((len(Wb), 1))] + [sectors[j].h(sectors[j].g(bX1, bX2, biu, bu)) for j in beta_js[1:]], 1)
    coef = np.einsum("nf,n,nic->icf", Hb, Wb, Ab_pts)        # (frame, colour, basis of sectors 0..30)
    recon = np.einsum("nf,icf->nic", Hb, coef)
    out["controls"]["beta_projection_max_dev"] = float(np.abs(recon - Ab_pts).max())
    Mpart = coef[:, :, 0]
    out["controls"]["beta_homogeneous_part"] = Mpart.tolist()
    print("beta projection", out["controls"]["beta_projection_max_dev"], f"{round(time.time() - t0)} s", flush=True)
    del Sb, Ab_pts, recon, Hb
    for JK in (36, 44, 50):
        D = 2 * JK + 30
        n_xi, n_u = D + 2, D // 4 + 2
        js, off, nf, Gram, C, Gb = build(JK, sectors, coef, n_xi, n_u)
        rec = dict(JK=JK, rule=[n_xi, n_u], basis_functions=nf, K_size=12 * nf)
        rec["K3_orthonormality"] = float(np.abs(Gram - np.eye(nf)).max())
        rec["derivative_antisymmetry"] = max(float(np.abs(Ck + Ck.T).max()) for Ck in C)
        Ga = np.zeros((3, 3, nf, nf))
        for i in range(3):
            Ga[i, i] = 2 * Gram                                  # alpha: A_i^a = 2 delta_ia
        G0 = np.zeros_like(Ga)
        # K1: homogeneous s alpha against F2, sector by sector
        k1 = 0.0
        for s in (0.0, 0.5, 1.0):
            ev = np.linalg.eigvalsh(kmat(C, s * Ga))
            ref = np.sort(np.concatenate([np.linalg.eigvalsh(F2.operator(j, s)) for j in js]))
            k1 = max(k1, float(np.abs(np.sort(ev) - ref).max()))
        rec["K1_vs_F2_max_dev"] = k1
        Kb = kmat(C, Gb)
        Ka = kmat(C, Ga)
        rec["K2_hermitian"] = max(float(np.abs(Kb - Kb.T).max()), float(np.abs(Ka - Ka.T).max()))
        eb = np.linalg.eigvalsh(Kb)
        ea = np.linalg.eigvalsh(Ka)
        e0 = np.linalg.eigvalsh(kmat(C, G0))
        rec["K4_beta_min_abs_eig"] = float(np.abs(eb).min())
        rec["alpha_min_abs_eig"] = float(np.abs(ea).min())
        TOL = 1e-9
        nneg = lambda e: int((e < -TOL).sum())  # noqa: E731
        rec["N_neg"] = dict(theta=nneg(e0), alpha=nneg(ea), beta=nneg(eb))
        rec["SF_alpha_to_beta"] = nneg(ea) - nneg(eb)
        rec["SF_theta_to_beta"] = nneg(e0) - nneg(eb)      # theta kernel counted positive
        rec["SF_theta_to_alpha"] = nneg(e0) - nneg(ea)
        # crossings along the straight segment alpha -> beta
        grid = np.linspace(0, 1, 21)
        counts = [nneg(np.linalg.eigvalsh(kmat(C, (1 - s) * Ga + s * Gb))) for s in grid]
        cross = []
        for a in range(len(grid) - 1):
            if counts[a] != counts[a + 1]:
                lo, hi = grid[a], grid[a + 1]
                for _ in range(16):
                    mid = 0.5 * (lo + hi)
                    if nneg(np.linalg.eigvalsh(kmat(C, (1 - mid) * Ga + mid * Gb))) == counts[a]:
                        lo = mid
                    else:
                        hi = mid
                cross.append(dict(s_interval=[lo, hi], net_neg_to_pos=counts[a] - counts[a + 1]))
        rec["N_neg_along_segment"] = counts
        rec["crossings"] = cross
        rec["seconds"] = round(time.time() - t0)
        out["runs"][JK] = rec
        print(json.dumps({k: v for k, v in rec.items() if k not in ("N_neg_along_segment",)}), flush=True)
        (HERE / "f3_spectral_flow.json").write_text(json.dumps(out, indent=1) + "\n")
    runs = out["runs"].values()
    sfs = {r["SF_alpha_to_beta"] for r in runs}
    ctrl = all(r["K1_vs_F2_max_dev"] < 1e-9 and r["K2_hermitian"] < 1e-10 and r["K3_orthonormality"] < 1e-10
               and r["K4_beta_min_abs_eig"] > 0.05 for r in runs) and out["controls"]["factorisation_max_dev"] < 1e-10 \
        and out["controls"]["beta_projection_max_dev"] < 1e-9
    sf = next(iter(sfs))
    out["gate"] = dict(controls_pass=bool(ctrl), stable_across_JK=len(sfs) == 1, SF_alpha_to_beta=sorted(sfs),
                       SF_mod8=sorted({x % 8 for x in sfs}), pass_=bool(ctrl and len(sfs) == 1 and sf % 8 == 4))
    out["seconds"] = round(time.time() - t0)
    (HERE / "f3_spectral_flow.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["gate"], indent=1))


if __name__ == "__main__":
    main()
