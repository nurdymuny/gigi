"""Descriptive fits of U(t) = K + t^(-3/2) D(t) that respect the proved rate U = O(log t / t), and their predictions.

Usage:  python3 -I lowest_note_berger_tower_rate_fit.py [--at T1,T2] tower_t*.json      (default --at 50,100)
The current revision of The Lowest Note proves D(t) = -K t^(3/2) + O(sqrt(t) log t), so U = O(log t / t). Forms with a
leading t^(-1/2) term contradict that rate. Here U is fitted on t >= tmin by (a log t + b)/t, and by the same plus
(c log t + d)/t^2, and both are extrapolated to t = T1 and t = T2. The fits describe a finite interval; they are not an
asymptotic law and not an enclosure. D(t) is read with the scan's extrapolation."""
import sys, json
import numpy as np
import mpmath as mp

mp.mp.dps = 30
Zp = lambda p: (1 - mp.mpf(2) ** -p) * mp.zeta(p) - 1
K = float((mp.zeta(2) - mp.zeta(3) - mp.mpf(1) / 8) / 2
          + mp.nsum(lambda k: 2 * mp.binomial(k + 4, 4) * (Zp(k + 2) * Zp(k + 5) - Zp(k + 3) * Zp(k + 4)), [0, mp.inf]))

def extrapolate(path):
    d = json.load(open(path)); t = d["t"]; sig = np.array(sorted(map(float, d["sums"])))
    D = np.array([d["sums"][str(s)][0] - d["sums"][str(s)][1] for s in sig]); v = []
    for n in (4, 5):
        for m in range(n, len(sig) + 1):
            v.append(np.linalg.lstsq(np.vstack([sig[:m] ** (k / 2) for k in range(n)]).T, D[:m], rcond=None)[0][0])
    return t, float(np.mean(v))

args = sys.argv[1:]; at = (50.0, 100.0)
if args and args[0] == "--at": at = tuple(float(x) for x in args[1].split(",")); args = args[2:]
pts = sorted(extrapolate(p) for p in args)
print(f"K = {K:.6f}; stretches used: {[t for t, _ in pts if t >= 8]}")
basis = [lambda s: np.log(s) / s, lambda s: 1 / s, lambda s: np.log(s) / s**2, lambda s: 1 / s**2]
for tmin in (8, 10, 12):
    sel = [(t, K + D / t**1.5) for t, D in pts if t >= tmin]; t = np.array([q[0] for q in sel]); U = np.array([q[1] for q in sel])
    for nb, name in ((2, "(a log t + b)/t"), (4, "(a log t + b)/t + (c log t + d)/t^2")):
        if len(t) <= nb: continue
        X = np.vstack([f(t) for f in basis[:nb]]).T; coef = np.linalg.lstsq(X, U, rcond=None)[0]
        pr = lambda s: float(np.array([f(s) for f in basis[:nb]]) @ coef)
        g = np.linspace(8, max(1000.0, 2 * max(at)), 99201) if at == (50.0, 100.0) else np.linspace(8, 2 * max(at), 200001); Ug = np.vstack([f(g) for f in basis[:nb]]).T @ coef
        print(f"t >= {tmin:<2} {name:<38s} max residual {np.max(abs(U - X @ coef)):.1e}   predicts U({at[0]:g}) = {pr(at[0]):+.5f}, U({at[1]:g}) = {pr(at[1]):+.5f};"
              f" peak {Ug.max():.5f} at t = {g[Ug.argmax()]:.0f}")
