"""Large-stretch reading of the Berger tower records: D(t), the normalized response D/t^(3/2), U = K + D/t^(3/2), and the
36-term certified Taylor series of the current revision of The Lowest Note where it converges well.

Usage:  python3 -I lowest_note_berger_tower_large.py [COEFFICIENTS.txt] tower_t*.json
COEFFICIENTS.txt is optional: the 36 outward coefficient enclosures from the manuscript's checker package (not part of
this repository). Without it the series columns are omitted.
The extrapolation is the one in lowest_note_berger_tower_scan.py (fits with 4 terms in sqrt(sigma) on the 4-7 smallest
cutoffs and with 5 terms on the 5-7 smallest; mean and spread). K = A_* + I_* with A_* = (zeta(2) - zeta(3) - 1/8)/2 and I_* from its d_k series.
No fitted constant enters U; the series is the certified one, not a fit to these readings. The last column, 4 s^37/(1-s),
is an envelope that assumes |c_n| <= 4 beyond n = 36. It is not a proved tail bound, and it must fail at large stretch: it
grows like t, while the true omitted tail grows like t^(3/2)."""
import sys, json
import numpy as np
import mpmath as mp

mp.mp.dps = 30
Zp = lambda p: (1 - mp.mpf(2) ** -p) * mp.zeta(p) - 1
I_star = mp.nsum(lambda k: 2 * mp.binomial(k + 4, 4) * (Zp(k + 2) * Zp(k + 5) - Zp(k + 3) * Zp(k + 4)), [0, mp.inf])
K = float((mp.zeta(2) - mp.zeta(3) - mp.mpf(1) / 8) / 2 + I_star)

args = sys.argv[1:]; c = None
if args and args[0].endswith(".txt"):
    c = []
    for line in open(args.pop(0)):
        if line.startswith("n = "):
            lo, hi = line.split("c [")[1].split("]")[0].split(","); c.append((float(lo) + float(hi)) / 2)
    c = np.array(c)

def extrapolate(path):
    d = json.load(open(path)); t = d["t"]; sig = np.array(sorted(map(float, d["sums"])))
    D = np.array([d["sums"][str(s)][0] - d["sums"][str(s)][1] for s in sig]); vals = []
    for n in (4, 5):
        for m in range(n, len(sig) + 1):
            X = np.vstack([sig[:m] ** (k / 2) for k in range(n)]).T
            vals.append(np.linalg.lstsq(X, D[:m], rcond=None)[0][0])
    return t, float(np.mean(vals)), float(np.ptp(vals)), float(D[0])

rows = sorted(extrapolate(p) for p in args)
print(f"K = A_* + I_* = {K:.6f}  (I_* = {float(I_star):.6f})")
print("   t       D(t)          spread    D/t^1.5      U = K + D/t^1.5   (spread in U)" + ("   36-term series   envelope (not a bound)" if c is not None else ""))
for t, D, sp, _ in rows:
    if t == 1: continue
    s = (t - 1) / (t + 1); R = D / t ** 1.5
    extra = "" if c is None else f"       {float(np.sum(c * s ** np.arange(1, 37))):+.6f}  {4 * s ** 37 / (1 - s):.1e}"
    print(f"   {t:<7g} {D:+.6f}    {sp:.1e}    {R:+.6f}    {K + R:+.6f}         ({sp / t ** 1.5:.0e})" + extra)
neg = [t for t, D, sp, _ in rows if t > 1 and not D + sp < 0]
print("negative at every sampled t > 1 (by more than the spread):", not neg, "" if not neg else f"(not at {neg})")
big = [(t, K + D / t ** 1.5) for t, D, sp, _ in rows if t >= 4]
print("largest U on t >= 4:", max(big, key=lambda q: q[1]), "; K/2 =", K / 2)
