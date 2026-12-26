"""First reading of the approach of U(t) = K + t^(-3/2) D(t) to zero at large stretch (the code behind approach.log).

Usage:  python3 -I lowest_note_berger_tower_approach.py tower_t*.json      (approach.log used the records with t <= 30)
It compares two extrapolations of D(t) for t >= 6: the scan's rule (fits with 4 terms in sqrt(sigma) on the 4-7 smallest
cutoffs and with 5 terms on the 5-7 smallest) and a small-cutoff rule (the same fits on at most the 6 smallest). Then it
fits U on t >= 6 with two forms that lead with t^(-1/2).
Those forms contradict the rate the current revision of The Lowest Note proves, D(t) = -K t^(3/2) + O(sqrt(t) log t),
which makes U = O(log t / t). They are kept only as the record of what I first tried. Forms that respect the rate are in
lowest_note_berger_tower_rate_fit.py. K is A_* + I_* to eleven digits."""
import sys, json
import numpy as np

K = 0.15963074482

def ext(p, small=False):
    d = json.load(open(p)); t = d["t"]; sig = np.array(sorted(map(float, d["sums"])))
    D = np.array([d["sums"][str(s)][0] - d["sums"][str(s)][1] for s in sig]); v = []
    for n in (4, 5):
        for m in range(n, 7 if small else 8):
            v.append(np.linalg.lstsq(np.vstack([sig[:m] ** (k / 2) for k in range(n)]).T, D[:m], rcond=None)[0][0])
    return t, float(np.mean(v)), float(np.ptp(v))

print("U = K + D/t^1.5 at large stretch; scan rule (4-term fits on the 4-7 smallest cutoffs, 5-term on the 5-7) and "
      "small-cutoff rule (at most the 6 smallest)")
pts = []
for p in sorted(sys.argv[1:], key=lambda q: json.load(open(q))["t"]):
    t, D, sp = ext(p); _, Ds, sps = ext(p, True)
    if t >= 6:
        pts.append((t, K + Ds / t**1.5))
        print(f"   t = {t:<5g} U(scan) = {K + D / t**1.5:+.6f} (+-{sp / t**1.5:.0e})   U(small) = {K + Ds / t**1.5:+.6f} (+-{sps / t**1.5:.0e})")
t = np.array([q[0] for q in pts]); U = np.array([q[1] for q in pts])
for pw, name in (((-0.5, -1.0), "a t^-1/2 + b t^-1"), ((-0.5, -1.0, -1.5), "a t^-1/2 + b t^-1 + c t^-3/2")):
    X = np.vstack([t**q for q in pw]).T; coef, *_ = np.linalg.lstsq(X, U, rcond=None)
    g = np.linspace(6, 1000, 20000); Ug = np.vstack([g**q for q in pw]).T @ coef
    print(f"   fit U = {name} on t = 6..30: coefficients {np.round(coef, 5).tolist()}, max residual {np.max(abs(U - X @ coef)):.1e}, peak {Ug.max():.5f} at t = {g[Ug.argmax()]:.0f}")
