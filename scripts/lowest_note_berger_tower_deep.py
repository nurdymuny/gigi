"""Reading of the deep tower records (lowest_note_berger_tower_fast.py sums ... KMAX): the same extrapolation rule applied
at the standard cutoffs and further down in sigma.

Usage:  python3 -I lowest_note_berger_tower_deep.py [PREDICTIONS.log ...] tower_t*_deep.json
For each record, D(sigma) = h1 - h2 at the cutoffs 1e-2/2^k, k = 0..KMAX, is extrapolated to sigma = 0 by the scan's rule
(4-term fits in sqrt(sigma) on the 4..7 smallest cutoffs of a window, 5-term on the 5..7 smallest; mean and spread) on
three windows of seven cutoffs: k = 0..6 (the standard cutoffs), k = KMAX-6..KMAX (the deepest seven) and the window
halfway between. U = K + D/t^(3/2). If a predictions log from lowest_note_berger_tower_rate_fit.py is given, each
prediction is compared with the deepest reading. It also prints D(sigma) - D(sigma_min) over t^(3/2) against sigma t.
These are extrapolations of regulated sums, not enclosures."""
import sys, re, json
import numpy as np

K = 0.15963074482

def rule(sig, D):
    """sig ascending (7 values), D at those cutoffs: the scan's rule."""
    v = []
    for n in (4, 5):
        for m in range(n, len(sig) + 1):
            v.append(np.linalg.lstsq(np.vstack([sig[:m] ** (k / 2) for k in range(n)]).T, D[:m], rcond=None)[0][0])
    return float(np.mean(v)), float(np.ptp(v))

args = sys.argv[1:]; preds = []
while args and args[0].endswith(".log"):
    for line in open(args.pop(0)):
        m = re.match(r"t >= (\d+)\s+(.+?)\s+max residual", line)
        if m: preds.append((int(m.group(1)), m.group(2), {float(a): float(b) for a, b in re.findall(r"U\((\d+)\) = ([+-][\d.]+)", line)}))
for p in sorted(args, key=lambda q: json.load(open(q))["t"]):
    d = json.load(open(p)); t = d["t"]; sig = np.array(sorted(map(float, d["sums"]), reverse=True))     # k = 0, 1, ...
    D = np.array([d["sums"][str(s)][0] - d["sums"][str(s)][1] for s in sig]); kmax = len(sig) - 1
    print(f"t = {t:g}: cutoffs k = 0..{kmax} (sigma from {sig[0]:.2e} to {sig[-1]:.2e}, sigma t from {sig[0] * t:.3g} to {sig[-1] * t:.3g})")
    out = {}
    for name, lo in (("standard window k = 0..6", 0), (f"middle window k = {(kmax - 6) // 2}..{(kmax - 6) // 2 + 6}", (kmax - 6) // 2),
                     (f"deepest window k = {kmax - 6}..{kmax}", kmax - 6)):
        w = slice(lo, lo + 7); Dm, sp = rule(sig[w][::-1], D[w][::-1]); out[name] = (Dm, sp)
        print(f"   {name:<28s} D = {Dm:+.6f} (fit spread {sp:.1e});  U = {K + Dm / t**1.5:+.6f} (spread {sp / t**1.5:.1e})")
    Dd, spd = list(out.values())[-1]; Ud = K + Dd / t**1.5
    for tmin, name, pr in preds:
        if t in pr: print(f"   predicted from t >= {tmin:<2} by {name:<38s} {pr[t]:+.5f}; minus the deepest reading {pr[t] - Ud:+.6f} ({(pr[t] - Ud) / (spd / t**1.5):+.2f} spreads)")
    print("   (D(sigma) - D(sigma_min))/t^1.5 at sigma t = " + ", ".join(f"{s * t:.3g}: {(x - D[-1]) / t**1.5:+.1e}" for s, x in zip(sig[::-1], D[::-1])))
