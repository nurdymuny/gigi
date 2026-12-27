"""Check predictions recorded by lowest_note_berger_tower_rate_fit.py against later tower records.

Usage:  python3 -I lowest_note_berger_tower_check_prediction.py PREDICTIONS.log tower_t*.json
approach_rate.log was written from the records through t = 30 before the runs at t = 50 and t = 100 finished; the script
works for any predicted stretches in such a log. It reads each prediction, extrapolates D(t) with the scan's rule (4-term
fits in sqrt(sigma) on the 4-7 smallest cutoffs, 5-term on the 5-7 smallest) and with the small-cutoff rule (at most the
6 smallest), and prints U = K + D/t^(3/2), its fit spread, and each predicted value minus the computed one. It then prints
F = t U and the slope dF/dlog t between neighbouring records with t >= 20, with the spread-based uncertainty of each
slope. These are extrapolations, not enclosures."""
import sys, re, json
import numpy as np

K = 0.15963074482

def ext(p, top):
    d = json.load(open(p)); t = d["t"]; sig = np.array(sorted(map(float, d["sums"])))
    D = np.array([d["sums"][str(s)][0] - d["sums"][str(s)][1] for s in sig]); v = []
    for n in (4, 5):
        for m in range(n, top):
            v.append(np.linalg.lstsq(np.vstack([sig[:m] ** (k / 2) for k in range(n)]).T, D[:m], rcond=None)[0][0])
    v = K + np.array(v) / t**1.5
    return t, float(v.mean()), float(np.ptp(v))

log, *recs = sys.argv[1:]
preds = []
for line in open(log):
    m = re.match(r"t >= (\d+)\s+(.+?)\s+max residual", line)
    if m:
        preds.append((int(m.group(1)), m.group(2), {float(a): float(b) for a, b in re.findall(r"U\((\d+)\) = ([+-][\d.]+)", line)}))
print(f"{len(preds)} predictions read from {log.split('/')[-1]}")
rows = {}
for p in recs:
    t, U, sp = ext(p, 8); _, Us, sps = ext(p, 7); rows[t] = (U, sp, Us, sps)
for t in sorted({s for _, _, pr in preds for s in pr}):
    if t not in rows: continue
    U, sp, Us, sps = rows[t]
    print(f"t = {t:g}: U = {U:+.6f} (fit spread {sp:.1e}); small-cutoff rule {Us:+.6f} (spread {sps:.1e})")
    for tmin, name, pr in preds:
        print(f"   from t >= {tmin:<2} by {name:<38s} predicted {pr[t]:+.5f}; predicted - computed = {pr[t] - U:+.6f} ({(pr[t] - U) / sp:+.2f} fit spreads)")
ts = sorted(t for t in rows if t >= 20)
for rule, (iu, isp) in (("scan", (0, 1)), ("small-cutoff", (2, 3))):
    print(f"F = t U and dF/dlog t, {rule} rule:")
    for a, b in zip(ts, ts[1:]):
        Fa, Fb = a * rows[a][iu], b * rows[b][iu]; dl = np.log(b / a)
        print(f"   t = {a:g} to {b:g}: F = {Fa:+.4f} to {Fb:+.4f}; slope {(Fb - Fa) / dl:+.4f} +- {(a * rows[a][isp] + b * rows[b][isp]) / dl:.4f}")
