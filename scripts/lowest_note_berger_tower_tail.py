"""The part of the tower response not explained by the 36 certified coefficients: f(t) = F(t) - t P(1 - 1/t), F = t U.

Usage:  python3 -I lowest_note_berger_tower_tail.py COEFFICIENTS.txt tower_t*.json [tower_t*_deep.json ...]
COEFFICIENTS.txt holds the 36 outward enclosures c_n of D(t) = sum c_n s^n, s = (t-1)/(t+1) (from the manuscript's checker
package; not part of this repository). With x = 1 - 1/t, A(x) = K + t^(-3/2) D = K + (1-x)^(3/2) sum c_k (x/(2-x))^k.
Its Taylor coefficients a_n (n <= 36) are exact rational combinations of c_1..c_n; P(x) = K + sum_{n<=36} a_n x^n, enclosed
from the c_n enclosures. A second variant keeps the 36-term s-series whole: P_s(t) = K + t^(-3/2) sum_{k<=36} c_k s^k.
U is read with the scan's rule (standard records) or, for a *_deep.json record, with the same rule on its deepest seven
cutoffs; f = t (U - P) and f_s = t (U - P_s), each with the uncertainty t x (fit spread of U). Then the slope -Theta f
= df/dlog t between neighbouring records and Theta^2 f from three neighbours (Theta = eta d/deta = -d/dlog t).
These are extrapolations of regulated sums, not enclosures; only P is enclosed."""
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
assert len(lo) == N
g = [Fr(1)]
for j in range(1, N + 1): g.append(g[-1] * (Fr(j) - Fr(5, 2)) / j)            # (1 - x)^(3/2)
def h(k, m):                                                                     # coefficient of x^m in (x/(2-x))^k
    from math import comb
    return Fr(comb(m - 1, m - k), 2 ** m) if m >= k else Fr(0)
L = [[sum((g[n - m] * h(k, m) for m in range(k, n + 1)), Fr(0)) for k in range(1, N + 1)] for n in range(1, N + 1)]
mid = [(x + y) / 2 for x, y in zip(lo, hi)]
a_mid = [float(sum(L[n][k] * mid[k] for k in range(N))) for n in range(N)]
print(f"K = {K:.9f}; a_1..a_5 (midpoints) = {[round(v, 6) for v in a_mid[:5]]}; sum a_n = {sum(a_mid):+.6f}; P(1) = K + sum a_n = {K + sum(a_mid):+.6f}")
print(f"widest coefficient enclosure: {max(float(y - x) for x, y in zip(lo, hi)):.1e}")

def P_x(x):
    """Enclosure of P(x) = K + sum_{n<=36} a_n x^n, via P = K + sum_k c_k B_k(x), B_k(x) = sum_n L[n][k] x^n."""
    lo_s = hi_s = 0.0
    for k in range(N):
        B = float(sum(L[n][k] * Fr(x) ** (n + 1) for n in range(k, N)))
        u, v = float(lo[k]) * B, float(hi[k]) * B; lo_s += min(u, v); hi_s += max(u, v)
    return K + lo_s, K + hi_s
def P_s(t):
    s = (t - 1) / (t + 1); terms = [(float(lo[k]) * s ** (k + 1), float(hi[k]) * s ** (k + 1)) for k in range(N)]
    return K + sum(min(p) for p in terms) / t**1.5, K + sum(max(p) for p in terms) / t**1.5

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
    if t in recs and not deep: continue                                         # a deep record supersedes the standard one
    Dm, sp = rule(sig[:7], D[:7]); recs[t] = (K + Dm / t**1.5, sp / t**1.5, "deep" if deep else "standard")
print("   t        reading     U            P(x) enclosure                     f = t(U - P)         f_s = t(U - P_s)")
rows = []
for t in sorted(recs):
    if t <= 1: continue
    U, eU, kind = recs[t]; x = 1 - 1 / t; plo, phi = P_x(x); slo, shi = P_s(t)
    f = t * (U - 0.5 * (plo + phi)); ef = t * eU + t * 0.5 * (phi - plo); fs_ = t * (U - 0.5 * (slo + shi)); efs = t * eU + t * 0.5 * (shi - slo)
    rows.append((t, f, ef, fs_, efs))
    print(f"   {t:<8g} {kind:<9s} {U:+.6f}    [{plo:+.9f}, {phi:+.9f}]    {f:+.6f} +- {ef:.1e}    {fs_:+.5f} +- {efs:.1e}")
print("slopes (neighbouring records with t >= 4): df/dlog t = -Theta f, and Theta^2 f = d^2 f/dlog t^2 from three neighbours")
big = [r for r in rows if r[0] >= 4]
for (t0, f0, e0, *_), (t1, f1, e1, *_) in zip(big, big[1:]):
    print(f"   t = {t0:g} to {t1:g}: df/dlog t = {(f1 - f0) / np.log(t1 / t0):+.5f} +- {(e0 + e1) / np.log(t1 / t0):.1e}")
for (t0, f0, e0, *_), (t1, f1, e1, *_), (t2, f2, e2, *_) in zip(big, big[1:], big[2:]):
    l0, l1, l2 = np.log([t0, t1, t2]); s01, s12 = (f1 - f0) / (l1 - l0), (f2 - f1) / (l2 - l1)
    print(f"   around t = {t1:g}: Theta^2 f = {(s12 - s01) / ((l2 - l0) / 2):+.5f} +- {(e0 / (l1 - l0) + e1 * (1 / (l1 - l0) + 1 / (l2 - l1)) + e2 / (l2 - l1)) / ((l2 - l0) / 2):.1e}")
