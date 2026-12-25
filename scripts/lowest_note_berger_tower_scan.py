"""Scan of the Berger tower over the stretch t: h_1^fin - h_2^fin(t) from the regulated sums of lowest_note_berger_tower.py.

Usage:  python3 -I lowest_note_berger_tower_scan.py tower_t1.json tower_t1.02.json ...
For each file: the sqrt(sigma) extrapolation (fits with 4 and 5 terms on the smallest 5-7 cutoffs, mean and spread),
then the onset at the round sphere and the smoothness through t = 9/2, where the lowest fast branch changes."""
import sys, json
import numpy as np

def extrapolate(path):
    d = json.load(open(path)); t = d["t"]; sig = np.array(sorted(map(float, d["sums"])))
    H1 = np.array([d["sums"][str(s)][0] for s in sig]); H2 = np.array([d["sums"][str(s)][1] for s in sig])
    D = H1 - H2; vals = []
    for n in (4, 5):
        for m in range(n, len(sig) + 1):
            X = np.vstack([sig[:m] ** (k / 2) for k in range(n)]).T
            vals.append(np.linalg.lstsq(X, D[:m], rcond=None)[0][0])
    return t, float(np.mean(vals)), float(np.ptp(vals)), float(D[0])

rows = sorted(extrapolate(p) for p in sys.argv[1:])
print(" t        h1fin-h2fin   fit spread   4(a-b)/t = 32 D/t   smallest-cutoff value")
for t, D0, sp, Dlast in rows:
    print(f" {t:<7g}  {D0:+.6f}    {sp:.1e}      {32 * D0 / t:+.5f}          {Dlast:+.6f}")
neg = [t for t, D0, _, _ in rows if t > 1 and not D0 < 0]
print("negative at every sampled t > 1:", not neg, "" if not neg else f"(not at {neg})")

near = [(t, D0) for t, D0, _, _ in rows if 1 < t <= 1.25]
if len(near) >= 3:
    x = np.array([t - 1 for t, _ in near]); y = np.array([D0 for _, D0 in near])
    c = np.polyfit(x, y, 2)
    print(f"onset at the round sphere: D = {c[2]:+.2e} {c[1]:+.5f} (t-1) {c[0]:+.5f} (t-1)^2 near t = 1"
          f"  (quadratic fit on t-1 in {x.min():.2f}..{x.max():.2f}; the constant should be ~0)")
    print("  slopes D/(t-1):", ", ".join(f"t={t:g}: {D0 / (t - 1):+.5f}" for t, D0 in near))

mid = [(t, D0) for t, D0, _, _ in rows if 4.0 <= t <= 5.0]
if len(mid) >= 5:
    x = np.array([t for t, _ in mid]); y = np.array([D0 for _, D0 in mid])
    for deg in (2, 3):
        c = np.polyfit(x, y, deg); res = y - np.polyval(c, x)
        print(f"through t = 9/2: polynomial of degree {deg} on t in {x.min():g}..{x.max():g}, max residual {np.max(abs(res)):.1e}")
    # a corner at 9/2 would show as a nonzero coefficient of |t - 9/2| on top of a smooth cubic
    xc = x - 4.5
    for name, cols in (("quadratic + corner", [xc**0, xc, xc**2, abs(xc)]), ("cubic + corner", [xc**0, xc, xc**2, xc**3, abs(xc)])):
        X = np.vstack(cols).T; c = np.linalg.lstsq(X, y, rcond=None)[0]; r = y - X @ c
        print(f"  {name}: max residual {np.max(abs(r)):.1e}, corner coefficient kappa = {c[-1]:+.1e}, slope jump 2 kappa = {2 * c[-1]:+.1e}")
    print(f"  for scale, the free neutral isolation distance jumps in slope by {-np.sqrt(2) / 27 - np.sqrt(2) / 135:+.4f} at 9/2")
