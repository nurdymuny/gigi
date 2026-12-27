"""The Berger tower sums with the block formula of lowest_note_berger_tower.block_values evaluated for all sectors at once,
optionally with extra, smaller proper-time cutoffs.

Usage:  python3 -I lowest_note_berger_tower_fast.py check
        python3 -I lowest_note_berger_tower_fast.py sums T OUT.json OUT_DEEP.json NCHUNKS KMAX
        python3 -I lowest_note_berger_tower_fast.py compare ARCHIVED.json NEW.json [ARCHIVED.json NEW.json ...]

block_values_fast(l, t, sigmas) is the formula of block_values, sector by sector, with the sectors of one block stacked:
each sector m (form helicity + axial weight) has at most three states; missing states are padded with zero rows and
columns, so they give exact zero eigenvalues, which are dropped together with the gauge zero modes (|lambda| <= 1e-9) as
in block_values. The same divided differences, the same coupling of sector m to m+1 and the same weight 2 (2l+1).
`check` compares it with block_values block by block; `compare` compares records cutoff by cutoff.
`sums` makes one pass over the blocks l = 1/2, 1, 3/2, ... and writes two records:
  OUT.json       the standard record: the seven cutoffs 1e-2/2^k, k = 0..6, summed over l <= (6/sqrt(sigma_min)) max(1, sqrt(t/3))
                 with sigma_min = 1e-2/2^6, exactly the blocks and cutoffs of lowest_note_berger_tower.py (same format);
  OUT_DEEP.json  the cutoffs 1e-2/2^k, k = 0..KMAX, summed over l <= (6/sqrt(1e-2/2^KMAX)) max(1, sqrt(t/3)).
The grid is cut into NCHUNKS consecutive ranges of roughly equal cost; only the order of summation differs."""
import os, sys, json, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.special import erfc
import lowest_note_berger_tower as tw

SIG = tw.SIG.astype(float); Sh = tw.Sh
E0 = np.abs(tw.e0h) ** 2; E1 = np.abs(tw.e1h) ** 2; SH1SQ = np.asarray(tw.Sh1sq, float)

def fs(mu, s): return erfc(np.sqrt(s * mu)) / (4 * np.sqrt(mu))
def fpp(mu, s): return -erfc(np.sqrt(s * mu)) / (8 * mu ** 1.5) - np.sqrt(s) * np.exp(-s * mu) / (4 * np.sqrt(np.pi) * mu)
def dd(ma, md, fa, fd, s):
    """The divided difference of tw.divdiff, with f'(mu) already evaluated (fa, fd)."""
    dm = ma - md; close = np.abs(dm) < 1e-10 * (1 + np.abs(ma))
    return np.where(close, fpp(0.5 * (ma + md), s), (fa - fd) / np.where(close, 1.0, dm))

def block_values_fast(l, t, sigmas):
    sg = np.asarray(sigmas, float)
    s1 = 1 / np.sqrt(t)
    ch = np.real(np.diag(tw.V.conj().T @ np.diag([2 * np.sqrt(t), 2 / np.sqrt(t), 2 / np.sqrt(t)]) @ tw.V))
    k1, k2, c1, c2 = 4 * t, 4 / t, 2 * np.sqrt(t), 2 / np.sqrt(t)
    L2 = l * (l + 1)
    ms = np.arange(-(l + 1), l + 1.5, 1.0); M = len(ms)
    r = ms[:, None] - SIG[None, :]                                        # axial weight r of state p in sector m
    ex = np.abs(r) <= l + 1e-9
    jp = np.sqrt(np.maximum(L2 - r * (r + 1), 0.0))                       # <r+1|J+|r>
    A = np.zeros((M, 3, 3), complex)
    for p in range(3):
        A[:, p, p] = np.where(ex[:, p], -ch[p] - 2 * s1 * SIG[p] * r[:, p], 0.0)
    for p in range(2):                                                    # helicity p+1 has r one larger in the same sector
        both = ex[:, p] & ex[:, p + 1]
        A[:, p + 1, p] = np.where(both, -2 * (Sh[1][p + 1, p] * 0.5 * jp[:, p] + Sh[2][p + 1, p] * (-0.5j) * jp[:, p]), 0.0)
        A[:, p, p + 1] = np.where(both, -2 * (Sh[1][p, p + 1] * 0.5 * jp[:, p] + Sh[2][p, p + 1] * 0.5j * jp[:, p]), 0.0)
    lam, vec = np.linalg.eigh(A)
    vec = np.where(ex[:, :, None], vec, 0.0)
    keep = np.abs(lam) > 1e-9
    mu = np.where(keep, lam ** 2, 1.0)
    a2 = np.abs(vec) ** 2                                                 # (m, state p, eigenvector a)
    Dr = np.where(ex, 4 * (L2 - (1 - 1 / t) * r * r), 1.0)
    q1 = np.einsum('mp,mpa->ma', np.where(ex, E0[None, :] / Dr, 0.0), a2)
    q2 = np.einsum('mp,mpa->ma', np.where(ex, E1[None, :] / Dr, 0.0), a2)
    Kpp1 = 2 * np.einsum('p,mpa->ma', SIG ** 2, a2) + (2 * mu - 4 * k1) * q1
    Kpp2 = 2 * np.einsum('p,mpa->ma', SH1SQ, a2) + (2 * mu - 4 * k2) * q2
    G1 = np.einsum('mpa,p,mpd->mad', vec.conj(), -SIG, vec)
    Kp1sq = np.abs((lam[:, :, None] + lam[:, None, :] - c1) * G1) ** 2 * (keep[:, :, None] & keep[:, None, :])
    G2 = sum(np.einsum('ma,mb->mab', vec[:-1, p, :].conj() * (-Sh[1][p, p - 1]), vec[1:, p - 1, :]) for p in (1, 2))
    Kp2sq = np.abs((lam[:-1, :, None] + lam[1:, None, :] - c2) * G2) ** 2 * (keep[:-1, :, None] & keep[1:, None, :])
    S3 = sg[:, None, None]; S4 = sg[:, None, None, None]
    f = fs(mu[None], S3)                                                  # (sigma, m, a)
    fk = f * keep[None]
    o1 = (np.sum(fk * Kpp1[None], axis=(1, 2))
          + np.sum(Kp1sq[None] * dd(mu[None, :, :, None], mu[None, :, None, :], f[:, :, :, None], f[:, :, None, :], S4), axis=(1, 2, 3)))
    o2 = (np.sum(fk * Kpp2[None], axis=(1, 2))
          + 2 * np.sum(Kp2sq[None] * dd(mu[None, :-1, :, None], mu[None, 1:, None, :], f[:, :-1, :, None], f[:, 1:, None, :], S4), axis=(1, 2, 3)))
    w = 2 * (2 * l + 1)
    return {s: (w * o1[i], w * o2[i]) for i, s in enumerate(sigmas)}

def check():
    """Block by block against block_values at 11 cutoffs. Near t = 1 the sectors are nearly degenerate, the divided
    differences cancel, and both codes lose a few digits to rounding there, so the test is 1e-10 relative."""
    sigs = [1e-2 / 2 ** k for k in range(11)]; worst_all = 0.0
    for t in (1.02, 1.7, 3.0, 10.0, 100.0, 500.0):
        worst = 0.0
        for l in (0.5, 1.0, 1.5, 2.0, 2.5, 3.5, 7.0, 12.5, 40.0, 101.5, 333.0):
            a, b = tw.block_values(l, t, sigs), block_values_fast(l, t, sigs)
            scale = max(abs(v) for s in sigs for v in a[s])
            for s in sigs:
                for i in (0, 1):
                    if abs(a[s][i]) > 1e-12 * scale: worst = max(worst, abs(a[s][i] - b[s][i]) / abs(a[s][i]))
        worst_all = max(worst_all, worst); print(f"t = {t:g}: largest relative difference {worst:.1e}")
    print("block_values_fast agrees with block_values to 1e-10:", worst_all < 1e-10)

def chunk(args):
    t, ls, sig_all, nstd, lstd, ldeep = args
    Rs = np.zeros((len(sig_all), 2)); Rr = np.zeros((len(sig_all), 2)); ns = nd = 0.0
    for l in ls:
        bv = block_values_fast(l, t, sig_all); arr = np.array([bv[s] for s in sig_all])
        if l <= lstd:
            Rs += arr
            if l > lstd - 3: ns = max(ns, float(np.max(np.abs(arr[:nstd]).sum(axis=1))))
        else:
            Rr += arr
        if l > ldeep - 3: nd = max(nd, float(np.max(np.abs(arr).sum(axis=1))))
    return Rs, Rr, ns, nd

def sums(t, out, out_deep, n, kmax):
    sig_all = [1e-2 / 2 ** k for k in range(kmax + 1)]; nstd = 7
    lstd = (6 / np.sqrt(sig_all[6])) * max(1.0, np.sqrt(t / 3)); ldeep = (6 / np.sqrt(sig_all[-1])) * max(1.0, np.sqrt(t / 3))
    grid = [0.5 * k for k in range(1, int(2 * ldeep) + 2) if 0.5 * k <= ldeep]
    cuts = [0] + [int(np.searchsorted(grid, ldeep * np.sqrt(k / n))) for k in range(1, n)] + [len(grid)]
    parts = [grid[a:b] for a, b in zip(cuts, cuts[1:]) if b > a]
    t0 = time.time()
    with Pool(len(parts)) as pool:
        res = pool.map(chunk, [(t, p, sig_all, nstd, lstd, ldeep) for p in parts])
    Rs = sum(r[0] for r in res); Rd = Rs + sum(r[1] for r in res)
    ns = max(r[2] for r in res); nd = max(r[3] for r in res)
    k1, k2 = 4 * t, 4 / t; pred = 11 * np.sqrt(t) / 12; el = time.time() - t0
    lstd_last = max(g for g in grid if g <= lstd)
    print(f"t = {t}: one pass over blocks up to l = {grid[-1]:.1f} in {el:.0f}s ({len(parts)} chunks)")
    for name, R, nsig, last, near in (("standard", Rs, nstd, lstd_last, ns), ("deep", Rd, len(sig_all), grid[-1], nd)):
        print(f" {name} record: blocks up to l = {last:.1f}, cutoffs k = 0..{nsig - 1}; largest block term near the cut {near:.1e}")
        for i, s in enumerate(sig_all[:nsig]):
            a, b = R[i, 0] / k1, R[i, 1] / k2
            print(f"  sigma={s:.4e}: H1/k1 = {a:+.8f}  H2/k2 = {b:+.8f}  diff = {a - b:+.8f}  | minus (11 sqrt(t)/12) log sigma: {a - pred*np.log(s):+.6f}, {b - pred*np.log(s):+.6f}")
    json.dump({"t": t, "sums": {str(s): (Rs[i, 0] / k1, Rs[i, 1] / k2) for i, s in enumerate(sig_all[:nstd])}}, open(out, "w"), indent=1)
    json.dump({"t": t, "sums": {str(s): (Rd[i, 0] / k1, Rd[i, 1] / k2) for i, s in enumerate(sig_all)}}, open(out_deep, "w"), indent=1)

def compare(paths):
    for old, new in zip(paths[::2], paths[1::2]):
        a, b = json.load(open(old)), json.load(open(new)); assert a["t"] == b["t"]
        rel = max(abs(x - y) / abs(x) for s in a["sums"] for x, y in zip(a["sums"][s], b["sums"][s]))
        print(f"t = {a['t']:g}: largest relative difference over {len(a['sums'])} cutoffs x 2 responses: {rel:.1e}")

if __name__ == "__main__":
    if sys.argv[1] == "check": check()
    elif sys.argv[1] == "compare": compare(sys.argv[2:])
    elif sys.argv[1] == "sums": sums(float(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]))
