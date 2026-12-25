"""The Berger tower: the finite static anisotropy left by Theorem B.6 of The Lowest Note (25 December 2026 revision).

H_i(sigma) = d^2/de^2 E_sigma(e U_i) at e = 0, U_i = e_i (x) T0, E_sigma = -(4 sqrt(pi))^-1 int_sigma^oo r^-3/2 tr_fast e^{-rK} dr,
the proper-time fast zero-point energy (Yang-Mills frequency units, radius one).  Theorem B.6: H_i/k_i = (22/3)Vol/(16 pi^2)
log sigma + h_i^fin + O(sqrt sigma).  This script evaluates h_1^fin - h_2^fin.

Block l (left spin, j = 2l >= 1), colour sector kappa = +1 (ad T0 -> -i); kappa = -1 is its conjugate and kappa = 0 is inert,
so each block counts 2 (colours) x (2l+1) (left copies).  Three independent layers, each checked against the previous one:
  brute_d2      eigenvalues of the slice operator P H(M) P on the moving slice ker Gamma(M)^dagger, central differences;
  analytic_d2   Daleckii-Krein with K' from eq. (3) and K'' from eq. (7) of "Does the Matching Survive?";
  block_values  the same formula sector by sector (sectors m = form helicity + axial weight have at most three states).

Usage:  python3 -I lowest_note_berger_tower.py checks
        python3 -I lowest_note_berger_tower.py sums T OUT.json
        python3 -I lowest_note_berger_tower.py extrap OUT.json
"""
import sys, json, time
import numpy as np
eps3 = np.zeros((3, 3, 3))
for a, b, c in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]: eps3[a, b, c] = 1; eps3[a, c, b] = -1
S = [1j * np.array([[eps3[j, i, k] for k in range(3)] for j in range(3)]) for i in range(3)]   # S_i v = i (e_i x v); 0 = axial
def spin(l):
    ms = np.arange(l, -l - 1, -1); n = len(ms); Jp = np.zeros((n, n), complex)
    for k in range(1, n): Jp[k - 1, k] = np.sqrt(l * (l + 1) - ms[k] * (ms[k] + 1))
    return [np.diag(ms).astype(complex), (Jp + Jp.conj().T) / 2, (Jp - Jp.conj().T) / 2j], ms
def operators(l, t, i):
    J, ms = spin(l); n = len(ms); I = np.eye(n)
    s = np.array([1 / np.sqrt(t), 1, 1]); c = np.array([2 * np.sqrt(t), 2 / np.sqrt(t), 2 / np.sqrt(t)])
    L = -np.kron(np.diag(c), I) - 2 * sum(s[k] * np.kron(S[k], J[k]) for k in range(3))
    G0 = np.vstack([-2j * s[k] * J[k] for k in range(3)])            # gradient on functions, form-major rows
    W = -np.kron(S[i], I)                                              # (e_i x) (x) ad T0 in the kappa=+1 sector
    Gp = np.zeros((3 * n, n), complex); Gp[i * n:(i + 1) * n, :] = -1j * I   # d Gamma / d e
    return L, G0, W, Gp, c[i] ** 2, c[i]
def H_of(L, W, ci, e): return (L + e * W).conj().T @ (L + e * W) - ci * e * W
def slice_energy(l, t, i, e, sigma=0.0):
    L, G0, W, Gp, k, ci = operators(l, t, i); G = G0 + e * Gp
    U, sv, Vh = np.linalg.svd(G); Us = U[:, G.shape[1]:]            # orthonormal basis of the slice, ker Gamma^dagger
    mu = np.linalg.eigvalsh(Us.conj().T @ H_of(L, W, ci, e) @ Us)
    if sigma == 0: return 0.5 * np.sum(np.sqrt(mu)), mu
    from scipy.special import erfc
    return np.sum(-np.exp(-sigma * mu) / (2 * np.sqrt(np.pi * sigma)) + 0.5 * np.sqrt(mu) * erfc(np.sqrt(sigma * mu))), mu
def brute_d2(l, t, i, h=2e-3, sigma=0.0):
    E = lambda e: slice_energy(l, t, i, e, sigma)[0]
    D = lambda hh: (E(hh) + E(-hh) - 2 * E(0.0)) / hh ** 2
    return (4 * D(h / 2) - D(h)) / 3
def analytic_d2(l, t, i, sigma=0.0):
    """Daleckii-Krein on the parallel slice frame: K'_ad = (lam_a + lam_d - c_i) W_ad,
    K''_aa = 2|W a|^2 + (2 mu_a - 4 k_i) Q_a, Q_a = <Gp^dag a, D^-1 Gp^dag a>."""
    L, G0, W, Gp, k, ci = operators(l, t, i)
    lam, V = np.linalg.eigh(L); keep = np.abs(lam) > 1e-9; lam, V = lam[keep], V[:, keep]
    mu = lam ** 2; Om = np.abs(lam)
    Wv = W @ V; Kp = (lam[:, None] + lam[None, :] - ci) * (V.conj().T @ Wv)
    D = G0.conj().T @ G0; g = Gp.conj().T @ V; Q = np.real(np.sum(g.conj() * np.linalg.solve(D, g), axis=0))
    Kpp = 2 * np.sum(np.abs(Wv) ** 2, axis=0) + (2 * mu - 4 * k) * Q
    if sigma == 0:
        f1 = 1 / (4 * Om); dd = -1 / (4 * Om[:, None] * Om[None, :] * (Om[:, None] + Om[None, :]))
    else:
        from scipy.special import erfc
        f1 = erfc(np.sqrt(sigma * mu)) / (4 * Om)
        f2 = -erfc(np.sqrt(sigma * mu)) / (8 * mu ** 1.5) - np.sqrt(sigma) * np.exp(-sigma * mu) / (4 * np.sqrt(np.pi) * mu)
        dm = mu[:, None] - mu[None, :]; close = np.abs(dm) < 1e-9 * (1 + mu[:, None])
        dd = np.where(close, f2[:, None] + 0 * dm, (f1[:, None] - f1[None, :]) / np.where(close, 1, dm))
    return np.sum(f1 * Kpp) + np.real(np.sum(np.abs(Kp) ** 2 * dd))

from scipy.special import erfc
w, V = np.linalg.eigh(S[0]); V = V[:, np.argsort(-w)]                 # helicity +1, 0, -1
Sp = V.conj().T @ (S[1] + 1j * S[2]) @ V                             # fix phases: real positive raising elements
ph = np.ones(3, complex)
for p in (1, 2): ph[p] = ph[p - 1] * Sp[p - 1, p] / abs(Sp[p - 1, p])
V = V * ph[None, :]
Sh = [V.conj().T @ Sk @ V for Sk in S]; SIG = np.array([1, 0, -1])
assert np.allclose(Sh[0], np.diag(SIG))
e0h, e1h = V.conj().T @ np.eye(3)[:, 0], V.conj().T @ np.eye(3)[:, 1]
Sh1sq = np.real(np.diag(Sh[1] @ Sh[1]))
def fs(mu, sig):
    """f'(mu) and the divided difference kernel inputs for the proper-time profile (sig = 0: unregulated)."""
    Om = np.sqrt(mu)
    if sig == 0: return 1 / (4 * Om)
    return erfc(np.sqrt(sig * mu)) / (4 * Om)
def fpp(mu, sig):
    if sig == 0: return -1 / (8 * mu ** 1.5)
    return -erfc(np.sqrt(sig * mu)) / (8 * mu ** 1.5) - np.sqrt(sig) * np.exp(-sig * mu) / (4 * np.sqrt(np.pi) * mu)
def divdiff(ma, md, sig):
    fa, fd = fs(ma, sig), fs(md, sig); dm = ma - md
    close = np.abs(dm) < 1e-10 * (1 + np.abs(ma))
    return np.where(close, fpp(0.5 * (ma + md), sig), (fa - fd) / np.where(close, 1.0, dm))
def block_values(l, t, sigmas):
    s1 = 1 / np.sqrt(t); c = {1: 2 * np.sqrt(t), 0: 2 / np.sqrt(t)}          # c for helicity 0 (axial) / +-1 (transverse)
    ch = np.real(np.diag(V.conj().T @ np.diag([2 * np.sqrt(t), 2 / np.sqrt(t), 2 / np.sqrt(t)]) @ V))
    k1, k2, c1, c2 = 4 * t, 4 / t, 2 * np.sqrt(t), 2 / np.sqrt(t)
    L2 = l * (l + 1); Dr = lambda r: 4 * (L2 - (1 - 1 / t) * r * r)
    jp = lambda r: np.sqrt(max(L2 - r * (r + 1), 0.0))                      # <r+1|J+|r>
    def Jx(r2, r): return 0.5 * jp(r) if r2 == r + 1 else (0.5 * jp(r2) if r2 == r - 1 else 0.0)
    def Jy(r2, r): return -0.5j * jp(r) if r2 == r + 1 else (0.5j * jp(r2) if r2 == r - 1 else 0.0)
    sectors = {}
    for m in np.arange(-(l + 1), l + 1.5, 1.0):
        states = [(p, m - SIG[p]) for p in range(3) if abs(m - SIG[p]) <= l + 1e-9]
        A = np.zeros((len(states), len(states)), complex)
        for x, (p2, r2) in enumerate(states):
            for y, (p, r) in enumerate(states):
                val = (-ch[p] if (p2 == p and r2 == r) else 0.0)
                val += -2 * (s1 * Sh[0][p2, p] * r * (r2 == r) + Sh[1][p2, p] * Jx(r2, r) + Sh[2][p2, p] * Jy(r2, r))
                A[x, y] = val
        lam, vec = np.linalg.eigh(A); keep = np.abs(lam) > 1e-9
        sectors[m] = (states, lam[keep], vec[:, keep])
    out = {sig: [0.0, 0.0] for sig in sigmas}
    for m, (states, lam, vec) in sectors.items():
        if len(lam) == 0: continue
        mu = lam ** 2; P = np.array([p for p, r in states]); R = np.array([r for p, r in states])
        a2 = np.abs(vec) ** 2
        Wd1 = -(SIG[P][:, None] * vec)                                          # W1 = -sigma on each component
        Kp1 = (lam[:, None] + lam[None, :] - c1) * (vec.conj().T @ Wd1)
        Kpp1 = 2 * (SIG[P] ** 2) @ a2 + (2 * mu - 4 * k1) * ((np.abs(e0h[P]) ** 2 / Dr(R)) @ a2)
        Kpp2 = 2 * Sh1sq[P] @ a2 + (2 * mu - 4 * k2) * ((np.abs(e1h[P]) ** 2 / Dr(R)) @ a2)
        for sig in sigmas:
            out[sig][0] += np.sum(fs(mu, sig) * Kpp1) + np.real(np.sum(np.abs(Kp1) ** 2 * divdiff(mu[:, None], mu[None, :], sig)))
            out[sig][1] += np.sum(fs(mu, sig) * Kpp2)
        if m + 1 in sectors and len(sectors[m + 1][1]):                      # transverse vertex couples m and m+1
            st2, lam2, vec2 = sectors[m + 1]
            Wm = np.zeros((len(states), len(st2)), complex)
            for x, (p, r) in enumerate(states):
                for y, (p2, r2) in enumerate(st2):
                    if abs(r - r2) < 1e-9: Wm[x, y] = -Sh[1][p, p2]
            Kp2 = (lam[:, None] + lam2[None, :] - c2) * (vec.conj().T @ Wm @ vec2)
            mu2 = lam2 ** 2
            for sig in sigmas:
                out[sig][1] += 2 * np.real(np.sum(np.abs(Kp2) ** 2 * divdiff(mu[:, None], mu2[None, :], sig)))
    return {sig: (2 * (2 * l + 1) * v[0], 2 * (2 * l + 1) * v[1]) for sig, v in out.items()}   # colours x left copies

SIGMAS = [1e-2 / 2 ** k for k in range(7)]
def checks():
    t = 3.0
    for l in (0.5, 1.0, 2.5):
        L, G0, W, Gp, k, ci = operators(l, t, 1)
        print(f"l={l}: |curl grad| = {np.abs(L @ G0).max():.1e};  Gamma^dag Gamma = 4[l(l+1)-(1-1/t)r^2]:",
              np.allclose(np.sort(np.linalg.eigvalsh(G0.conj().T @ G0)),
                          np.sort([4 * (l * (l + 1) - (1 - 1 / t) * r * r) for r in np.arange(l, -l - 1, -1)])))
        for i in (0, 1):
            L, G0, W, Gp, k, ci = operators(l, t, i); e = 0.37
            cov = H_of(L, W, ci, e) @ (G0 + e * Gp) - k * e * Gp
            print(f"   direction {i + 1}: gauge covariance H(M)Gamma(M) = [k_i e U_i, .] at e = 0.37, max error {np.abs(cov).max():.1e}")
    print("brute force on the moving slice against eqs. (3) and (7):")
    for t in (3.0, 1.0):
        for l in (0.5, 1.5, 5.5):
            for sig in (0.0, 0.01):
                b = [brute_d2(l, t, i, h=4e-3 if sig else 2e-3, sigma=sig) for i in (0, 1)]; a = [analytic_d2(l, t, i, sig) for i in (0, 1)]
                print(f"  t={t} l={l} sigma={sig}: H1 brute {b[0]:+.9f} formula {a[0]:+.9f} | H2 brute {b[1]:+.9f} formula {a[1]:+.9f}")
    print("sector code against the dense formula:")
    for t in (3.0, 1.7):
        for l in (0.5, 2.5, 12.5):
            for sig in (0.0, 0.01):
                f = block_values(l, t, [sig])[sig]; d = [2 * (2 * l + 1) * analytic_d2(l, t, i, sig) for i in (0, 1)]
                print(f"  t={t} l={l} sigma={sig}: sector {f[0]:+.10f} {f[1]:+.10f} | dense {d[0]:+.10f} {d[1]:+.10f}")
def sums(t, out):
    lmax = (6 / np.sqrt(min(SIGMAS))) * max(1.0, np.sqrt(t / 3)); k1, k2 = 4 * t, 4 / t
    R = {s: [0.0, 0.0] for s in SIGMAS}; t0 = time.time(); near = 0.0; l = 0.5
    while l <= lmax:
        bv = block_values(l, t, SIGMAS)
        for s in SIGMAS: R[s][0] += bv[s][0]; R[s][1] += bv[s][1]
        if l > lmax - 3: near = max(near, max(abs(bv[s][0]) + abs(bv[s][1]) for s in SIGMAS))
        l += 0.5
    res = {s: (R[s][0] / k1, R[s][1] / k2) for s in SIGMAS}; pred = 11 * np.sqrt(t) / 12
    print(f"t = {t}: blocks up to l = {l - 0.5:.1f} in {time.time() - t0:.0f}s; largest block term near the cut {near:.1e}")
    for s in SIGMAS:
        a, b = res[s]
        print(f"  sigma={s:.4e}: H1/k1 = {a:+.8f}  H2/k2 = {b:+.8f}  diff = {a - b:+.8f}  | minus (11 sqrt(t)/12) log sigma: {a - pred*np.log(s):+.6f}, {b - pred*np.log(s):+.6f}")
    json.dump({"t": t, "sums": {str(s): res[s] for s in SIGMAS}}, open(out, "w"), indent=1)
def extrap(path):
    d = json.load(open(path)); t = d["t"]; sig = np.array(sorted(map(float, d["sums"])))
    H1 = np.array([d["sums"][str(s)][0] for s in sig]); H2 = np.array([d["sums"][str(s)][1] for s in sig]); pred = 11 * np.sqrt(t) / 12
    def fit(y, n, npts):
        X = np.vstack([sig[:npts] ** (k / 2) for k in range(n)]).T
        return np.linalg.lstsq(X, y[:npts], rcond=None)[0][0]
    rows = [(n, m, fit(H1 - H2, n, m), fit(H1 - pred * np.log(sig), n, m), fit(H2 - pred * np.log(sig), n, m))
            for n in (3, 4, 5) for m in range(n, 8)]
    for n, m, D0, h1, h2 in rows: print(f"t={t} fit n={n} npts={m}: h1fin-h2fin = {D0:+.6f}  h1fin = {h1:+.6f}  h2fin = {h2:+.6f}")
    best = [r[2] for r in rows if r[0] >= 4]
    print(f"t={t} RESULT h1fin-h2fin = {np.mean(best):+.6f} (spread over the n>=4 fits {np.ptp(best):.1e}); (32/t^... ) reweighting 4(a-b)/t = {4 * 8 * np.mean(best) / t:+.5f}")
if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "checks": checks()
    elif cmd == "sums": sums(float(sys.argv[2]), sys.argv[3])
    elif cmd == "extrap": extrap(sys.argv[2])
