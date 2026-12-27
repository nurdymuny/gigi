"""The static difference D(t) at complex stretch from the zero-regulator block series of The Lowest Note:

    D(t) = -(13/12) beta_0(t,0) + (1/2) d_z beta_2(t,0) + sum_{N>=2} N (B_N(t,0) - beta_0(t,0)),

with B_N(t,z) = beta_0 + N^-2 beta_2 + O(N^-4) and beta_2(t,0) = 0. The block sums are those of
lowest_note_berger_tower.block_values (sector by sector, Daleckii-Krein with the slice subtraction), continued to complex
t without conjugating t: the sector matrices are complex symmetric, the left eigenvectors replace the conjugate ones,
|K'_ab|^2 becomes K'_ab K'_ba, and the frequency is the principal square root of mu. Profiles:
    E:  f'(mu) = 1/(4 sqrt mu)                    (zero regulator;  G_N = N B_N(t,0))
    Z:  f'(mu) = -(log mu + 2)/(4 sqrt mu)        (d/dz of mu^(1/2-z)/2 at z = 0;  d_z G_N(t,0))
and B_N = G_N/N, d_z B_N = (d_z G_N + 2 log N G_N)/N. beta_0, d_z beta_0 and d_z beta_2 are read from the large-N tail.

Usage:  python3 -I lowest_note_berger_tower_ray.py check        (block check against block_values at real t; D at real t)
        python3 -I lowest_note_berger_tower_ray.py ray OUT.json  (D, Y on the ray eta = r exp(2 pi i/3))
"""
import os, sys, json, math, cmath
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import lowest_note_berger_tower as tw

SIG = tw.SIG.astype(float); Sh = tw.Sh
E0 = np.abs(tw.e0h) ** 2; E1 = np.abs(tw.e1h) ** 2; SH1SQ = np.asarray(tw.Sh1sq, float)
VW = np.abs(tw.V) ** 2                                   # helicity weights of the axis basis: ch = VW^T c

def prof(mu, kind):
    s = np.sqrt(mu)
    if kind == "E": return 1 / (4 * s), -1 / (8 * mu * s)
    lg = np.log(mu); return -(lg + 2) / (4 * s), lg / (8 * mu * s)

def dd(ma, md, fa, fd, fpa):
    dm = ma - md; close = np.abs(dm) < 1e-10 * (1 + np.abs(ma))
    return np.where(close, fpa, (fa - fd) / np.where(close, 1.0, dm))

def block(l, t, kinds=("E", "Z")):
    """Contribution of left spin l (N = 2l+1) to D: bv1/k1 - bv2/k2, for each profile in kinds."""
    t = complex(t); st = np.sqrt(t)
    s1 = 1 / st; ch = VW.T @ np.array([2 * st, 2 / st, 2 / st])
    k1, k2, c1, c2 = 4 * t, 4 / t, 2 * st, 2 / st
    L2 = l * (l + 1)
    ms = np.arange(-(l + 1), l + 1.5, 1.0); M = len(ms)
    r = ms[:, None] - SIG[None, :]; ex = np.abs(r) <= l + 1e-9
    jp = np.sqrt(np.maximum(L2 - r * (r + 1), 0.0))
    A = np.zeros((M, 3, 3), complex)
    for p in range(3):
        A[:, p, p] = np.where(ex[:, p], -ch[p] - 2 * s1 * SIG[p] * r[:, p], 0.0)
    for p in range(2):
        both = ex[:, p] & ex[:, p + 1]
        A[:, p + 1, p] = np.where(both, -2 * (Sh[1][p + 1, p] * 0.5 * jp[:, p] + Sh[2][p + 1, p] * (-0.5j) * jp[:, p]), 0.0)
        A[:, p, p + 1] = np.where(both, -2 * (Sh[1][p, p + 1] * 0.5 * jp[:, p] + Sh[2][p, p + 1] * 0.5j * jp[:, p]), 0.0)
    lam = np.zeros((M, 3), complex); Vr = np.zeros((M, 3, 3), complex); Vl = np.zeros((M, 3, 3), complex)
    nst = ex.sum(axis=1)
    for size in (1, 2, 3):                                # decompose each sector on its existing states only
        sel = np.where(nst == size)[0]
        if not len(sel): continue
        idx = np.array([np.where(ex[m])[0] for m in sel])                      # (n, size)
        sub = A[sel[:, None, None], idx[:, :, None], idx[:, None, :]]
        w, v = np.linalg.eig(sub); vi = np.linalg.inv(v)
        for a in range(size):
            lam[sel, a] = w[:, a]
            for i in range(size):
                Vr[sel, idx[:, i], a] = v[:, i, a]; Vl[sel, a, idx[:, i]] = vi[:, a, i]
    keep = (np.arange(3)[None, :] < nst[:, None]) & (np.abs(lam) > 1e-9)
    mu = np.where(keep, lam ** 2, 1.0)
    a2 = np.einsum('map,mpa->mpa', Vl, Vr)               # bilinear squared components (m, state p, eigen a)
    Dr = np.where(ex, 4 * (L2 - (1 - 1 / t) * r * r), 1.0)
    q1 = np.einsum('mp,mpa->ma', np.where(ex, E0[None, :] / Dr, 0.0), a2)
    q2 = np.einsum('mp,mpa->ma', np.where(ex, E1[None, :] / Dr, 0.0), a2)
    Kpp1 = 2 * np.einsum('p,mpa->ma', SIG ** 2, a2) + (2 * mu - 4 * k1) * q1
    Kpp2 = 2 * np.einsum('p,mpa->ma', SH1SQ, a2) + (2 * mu - 4 * k2) * q2
    G1 = np.einsum('map,p,mpd->mad', Vl, -SIG, Vr)
    pre1 = (lam[:, :, None] + lam[:, None, :] - c1)
    Kp1sq = pre1 * G1 * np.transpose(pre1 * G1, (0, 2, 1)) * (keep[:, :, None] & keep[:, None, :])
    G2 = sum(np.einsum('ma,mb->mab', Vl[:-1, :, p] * (-Sh[1][p, p - 1]), Vr[1:, p - 1, :]) for p in (1, 2))
    G2r = sum(np.einsum('mb,ma->mab', Vl[1:, :, p - 1] * (-Sh[1][p, p - 1]), Vr[:-1, p, :]) for p in (1, 2))
    pre2 = (lam[:-1, :, None] + lam[1:, None, :] - c2)
    Kp2sq = pre2 * pre2 * G2 * G2r * (keep[:-1, :, None] & keep[1:, None, :])
    out = {}
    w = 2 * (2 * l + 1)
    for kind in kinds:
        f, fp = prof(mu, kind)
        fk = f * keep
        D11 = dd(mu[:, :, None], mu[:, None, :], f[:, :, None], f[:, None, :], prof(0.5 * (mu[:, :, None] + mu[:, None, :]), kind)[1])
        D12 = dd(mu[:-1, :, None], mu[1:, None, :], f[:-1, :, None], f[1:, None, :], prof(0.5 * (mu[:-1, :, None] + mu[1:, None, :]), kind)[1])
        o1 = np.sum(fk * Kpp1) + np.sum(Kp1sq * D11)
        o2 = np.sum(fk * Kpp2) + 2 * np.sum(Kp2sq * D12)
        out[kind] = w * o1 / k1 - w * o2 / k2
    return out

def D_of_t(t, Nmax=4000, Nfit=(1500, 4000), verbose=False):
    """D(t) from the block series; beta_0, d_z beta_0, d_z beta_2 from fits over N in Nfit."""
    Ns = np.arange(2, Nmax + 1); G = np.zeros(len(Ns), complex); Gz = np.zeros(len(Ns), complex)
    for i, N in enumerate(Ns):
        b = block((N - 1) / 2, t); G[i], Gz[i] = b["E"], b["Z"]
    B = G / Ns; Bz = (Gz + 2 * np.log(Ns) * G) / Ns
    sel = (Ns >= Nfit[0]) & (Ns <= Nfit[1]); n = Ns[sel].astype(float)
    X = np.vstack([n ** 0, n ** -4.0, n ** -6.0]).T
    beta0 = np.linalg.lstsq(X, B[sel], rcond=None)[0][0]
    Xz = np.vstack([n ** 0, n ** -2.0, n ** -4.0, n ** -6.0]).T
    cz = np.linalg.lstsq(Xz, Bz[sel], rcond=None)[0]; dbeta2 = cz[1]
    c4 = np.linalg.lstsq(X, B[sel], rcond=None)[0][1]
    tail = c4 * sum(float(k) ** -3 for k in range(Nmax + 1, 200 * Nmax))     # N (B_N - beta_0) ~ c4 N^-3 beyond Nmax
    S = np.sum(Ns * (B - beta0)) + tail
    D = -13 / 12 * beta0 + 0.5 * dbeta2 + S
    if verbose: print(f"   t = {t}: beta_0 = {beta0:.10f}, d_z beta_2 = {dbeta2:.8f}, sum = {S:.8f}, tail {tail:.1e}  ->  D = {D:.8f}")
    return D

if __name__ == "__main__":
    if sys.argv[1] == "check":
        for t in (3.0, 1.7):
            worst = 0
            for l in (0.5, 1.0, 2.5, 12.5, 40.0):
                ref = tw.block_values(l, t, [0.0])[0.0]; ref = ref[0] / (4 * t) - ref[1] / (4 / t)
                got = block(l, t, ("E",))["E"]
                worst = max(worst, abs(got - ref) / abs(ref))
            print(f"t = {t}: block E profile vs block_values(sigma = 0): largest relative difference {worst:.1e}")
        for t, ref in ((3.0, -0.932657), (10.0, -5.072787), (30.0, -25.713638)):
            D = D_of_t(t, verbose=True); print(f"   tower (proper time, extrapolated): {ref:+.6f}")
