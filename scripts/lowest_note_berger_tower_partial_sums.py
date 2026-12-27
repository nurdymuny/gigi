"""What the tower records say about the partial sums S_n beyond the 36 certified coefficients. DESCRIPTIVE, not a proof.

Usage:  python3 -I lowest_note_berger_tower_partial_sums.py COEFFICIENTS.txt tower_t*_deep.json [tower_t*.json ...]
With x = 1 - 1/t, A(x) = K + t^(-3/2) D = sum a_n x^n (a_0 = K), S_n = sum_{k<=n} a_k and B = S_36 = P(1), the tail
f(t) = t (A - P) = sum_{n>=37} (S_n - B) x^n, so G(t) = f(t) + B t x^37 = sum_{n>=37} S_n x^n. Each record gives G(t)
(deep records read on their deepest seven cutoffs, others with the scan's rule; uncertainty t x fit spread of U).
S_n for n >= 37 is then modelled by a few functions allowed by the proved rate S_n = O((1 + log n)/n), fitted by
weighted least squares to G, and the fitted sequence is used to evaluate the quantities of the manuscript's sufficient
conditions: n S_n - 36 B (the prefix comparison with e = 0), M^2 = sum_{n>=37} S_n^2, and sup_n (S_n - B).
A fit to a finite range of t cannot bound the coefficients; it only shows what sequences are consistent with the records."""
import sys, json
from fractions import Fraction as Fr
import numpy as np
import mpmath as mp

mp.mp.dps = 30
Zp = lambda p: (1 - mp.mpf(2) ** -p) * mp.zeta(p) - 1
K = float((mp.zeta(2) - mp.zeta(3) - mp.mpf(1) / 8) / 2
          + mp.nsum(lambda k: 2 * mp.binomial(k + 4, 4) * (Zp(k + 2) * Zp(k + 5) - Zp(k + 3) * Zp(k + 4)), [0, mp.inf]))
N = 36
lo, hi = [], []
for line in open(sys.argv[1]):
    if line.startswith("n = "):
        a, b = line.split("c [")[1].split("]")[0].split(","); lo.append(Fr(a.strip())); hi.append(Fr(b.strip()))
g = [Fr(1)]
for j in range(1, N + 1): g.append(g[-1] * (Fr(j) - Fr(5, 2)) / j)
from math import comb
hh = lambda k, m: Fr(comb(m - 1, m - k), 2 ** m) if m >= k else Fr(0)
mid = [(x + y) / 2 for x, y in zip(lo, hi)]
a = [K] + [float(sum(sum((g[n - m] * hh(k, m) for m in range(k, n + 1)), Fr(0)) * mid[k - 1] for k in range(1, n + 1))) for n in range(1, N + 1)]
S = np.cumsum(a); B = S[36]
print(f"B = S_36 = P(1) = {B:.9f};  36 B = {36 * B:.6f};  n S_n for n = 30..36: {np.round(np.arange(30, 37) * S[30:37], 5).tolist()}")
P = lambda x: sum(a[n] * x ** n for n in range(N + 1))

def rule(sig, D):
    v = []
    for n in (4, 5):
        for m in range(n, len(sig) + 1):
            v.append(np.linalg.lstsq(np.vstack([sig[:m] ** (k / 2) for k in range(n)]).T, D[:m], rcond=None)[0][0])
    return float(np.mean(v)), float(np.ptp(v))
recs = {}
for p in sys.argv[2:]:
    d = json.load(open(p)); t = d["t"]; sig = np.array(sorted(map(float, d["sums"])))
    D = np.array([d["sums"][str(s)][0] - d["sums"][str(s)][1] for s in sig]); deep = p.endswith("_deep.json")
    if t <= 1 or (t in recs and recs[t][2] == "deep"): continue
    Dm, sp = rule(sig[:7], D[:7]); recs[t] = (K + Dm / t**1.5, sp / t**1.5, "deep" if deep else "standard")
ts = np.array(sorted(recs)); U = np.array([recs[t][0] for t in ts]); eU = np.array([recs[t][1] for t in ts])
x = 1 - 1 / ts; f = ts * (U - np.array([P(v) for v in x])); G = f + B * ts * x ** 37; eG = np.maximum(ts * eU, 1e-9)
print("   t       reading    U            f = t(U - P)     G = sum_{n>=37} S_n x^n     +-")
for t, u, ff, gg, e in zip(ts, U, f, G, eG): print(f"   {t:<7g} {recs[t][2]:<9s} {u:+.7f}   {ff:+.6f}        {gg:+.6f}                {e:.1e}")
n = np.arange(37, 400001, dtype=float)
bases = {"1/n": 1 / n, "log n/n": np.log(n) / n, "1/n^2": 1 / n**2, "log n/n^2": np.log(n) / n**2, "1/n^3": 1 / n**3}
def design(names, tt):
    xx = 1 - 1 / tt
    return np.array([[np.sum(bases[k] * np.exp(n * np.log(v))) for k in names] for v in xx])
sel = ts >= 8
for names in (["1/n", "1/n^2"], ["1/n", "log n/n", "1/n^2"], ["1/n", "1/n^2", "1/n^3"], ["1/n", "log n/n", "1/n^2", "log n/n^2"]):
    X = design(names, ts[sel]); w = 1 / eG[sel]
    c, *_ = np.linalg.lstsq(X * w[:, None], G[sel] * w, rcond=None)
    chi = np.sqrt(np.mean(((X @ c - G[sel]) * w) ** 2)); Sn = sum(ci * bases[k] for ci, k in zip(c, names))
    pref = n * Sn - 36 * B; M2 = np.sum(Sn ** 2)
    print(f"model S_n = {' + '.join(f'({ci:+.4g}) {k}' for ci, k in zip(c, names))}:  rms residual / uncertainty {chi:.2f}")
    print(f"   n S_n at n = 37, 50, 100, 200, 500, 1000, 10^4: {[round(float(n[i] * Sn[i]), 5) for i in (0, 13, 63, 163, 463, 963, 9963)]}")
    print(f"   max_n (n S_n - 36B) = {pref.max():+.5f} at n = {int(n[pref.argmax()])};  sup (S_n - B) = {np.max(Sn - B):+.6f};  M = sqrt(sum S_n^2) = {np.sqrt(M2):.5f}")
