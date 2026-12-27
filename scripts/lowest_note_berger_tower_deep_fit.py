"""Descriptive fits of F(t) = t U(t), U = K + t^(-3/2) D, on the deep tower records (deepest seven cutoffs). Not a proof.

Usage:  python3 -I lowest_note_berger_tower_deep_fit.py tower_t*_deep.json
The proved rate D = -K t^(3/2) + O(sqrt(t) log t) allows F = O(log t). Each form is fitted by weighted least squares
(weights 1/(t x fit spread of U), floored at 1e-7) on t >= tmin, for tmin = 8 and 20; the printout gives the
coefficients, the largest residual in units of the uncertainty, and the fitted F at 1000 and 10^4. Whether the
coefficient of log t is needed is a question about this finite range only."""
import sys, json
import numpy as np

K = 0.15963074482
def rule(sig, D):
    v = []
    for n in (4, 5):
        for m in range(n, len(sig) + 1):
            v.append(np.linalg.lstsq(np.vstack([sig[:m] ** (k / 2) for k in range(n)]).T, D[:m], rcond=None)[0][0])
    return float(np.mean(v)), float(np.ptp(v))
rows = []
for p in sys.argv[1:]:
    d = json.load(open(p)); t = d["t"]; sig = np.array(sorted(map(float, d["sums"])))
    D = np.array([d["sums"][str(s)][0] - d["sums"][str(s)][1] for s in sig]); Dm, sp = rule(sig[:7], D[:7])
    rows.append((t, t * (K + Dm / t**1.5), max(sp / t**0.5, 1e-7)))
rows.sort(); T = np.array([r[0] for r in rows]); F = np.array([r[1] for r in rows]); E = np.array([r[2] for r in rows])
print("t and F = t U (deep):", ", ".join(f"{t:g}: {f:.5f}" for t, f in zip(T, F)))
print("slopes dF/dlog t:", ", ".join(f"{a:g}-{b:g}: {(fb - fa) / np.log(b / a):+.4f}" for a, b, fa, fb in zip(T, T[1:], F, F[1:])))
forms = {"a log t + b": [np.log, lambda s: s ** 0],
         "a log t + b + (c log t + d)/t": [np.log, lambda s: s ** 0, lambda s: np.log(s) / s, lambda s: 1 / s],
         "b + d/t + e/t^2 (no log)": [lambda s: s ** 0, lambda s: 1 / s, lambda s: 1 / s ** 2],
         "b + d/t + e/t^2 + g/t^3 (no log)": [lambda s: s ** 0, lambda s: 1 / s, lambda s: 1 / s ** 2, lambda s: 1 / s ** 3],
         "a log t + b + d/t + e/t^2": [np.log, lambda s: s ** 0, lambda s: 1 / s, lambda s: 1 / s ** 2]}
for tmin in (8, 20):
    sel = T >= tmin
    for name, fs in forms.items():
        if sel.sum() <= len(fs): continue
        X = np.vstack([f(T[sel]) for f in fs]).T; w = 1 / E[sel]
        c, *_ = np.linalg.lstsq(X * w[:, None], F[sel] * w, rcond=None)
        res = (X @ c - F[sel]) * w; ev = lambda s: float(np.array([f(np.array([s]))[0] for f in fs]) @ c)
        print(f"t >= {tmin:<2} {name:<34s} coefficients {np.round(c, 5).tolist()}; max |residual|/uncertainty {np.max(np.abs(res)):.1f};"
              f" F(1000) = {ev(1000.0):.4f}, F(10^4) = {ev(1e4):.4f}")
