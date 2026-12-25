"""Proposition B.7 and 'Separate the charges' (66-page revision): enumerate the free two-quantum colour-singlet,
left-invariant states from the Berger mode list and measure their distance from the 2 v0 level, sector by sector."""
import numpy as np
from fractions import Fraction
def modes(t, lmax=10):
    """Single quanta: (left spin l, axial charge m, reduced frequency |lambda|/2, branch tag).  l = 0 is the slow sector."""
    out = [(Fraction(0), 1, 1 / np.sqrt(t), "slow+"), (Fraction(0), -1, 1 / np.sqrt(t), "slow-"), (Fraction(0), 0, np.sqrt(t), "axial")]
    for twol in range(1, 2 * lmax + 1):
        l = twol / 2
        for k in range(twol + 3):
            m = -(l + 1) + k
            if abs(abs(m) - (l + 1)) < 1e-9: out.append((Fraction(twol, 2), m, (2 * l + 2) / np.sqrt(t) / 2, "extreme"))
            elif abs(abs(m) - l) < 1e-9: out.append((Fraction(twol, 2), m, (2 * np.sqrt(t) + 2 * l / np.sqrt(t)) / 2, "edge"))
            else:
                r = np.sqrt(t + 4 * (l * (l + 1) - (1 - 1 / t) * m * m))
                out.append((Fraction(twol, 2), m, abs(-np.sqrt(t) + r) / 2, "r+")); out.append((Fraction(twol, 2), m, (np.sqrt(t) + r) / 2, "r-"))
    return out
def pairs(t):
    M = modes(t); res = []
    for i in range(len(M)):
        for k in range(i, len(M)):
            (l1, m1, w1, b1), (l2, m2, w2, b2) = M[i], M[k]
            if l1 != l2: continue                                   # left singlet needs equal left spins
            if i == k and (2 * l1) % 2 == 1: continue               # same mode: left singlet antisymmetric for half-integer l
            res.append((round(m1 + m2), w1 + w2, (M[i], M[k])))
    return res
for t in (1.5, 3.0, 4.5, 6.0, 10.0):
    v0 = 1 / np.sqrt(t); b = np.sqrt(t + 8) - np.sqrt(t); P = pairs(t)
    for Q in (0, 2):
        cand = [(abs(E - 2 * v0), E, lab) for q, E, lab in P if q == Q and abs(E - 2 * v0) > 1e-9]
        if Q == 0: cand.append((2 * v0, 0.0, "vacuum"))
        # three or more quanta, by the bounds in the proof: slow triples need an axial quantum for charge 0 or 2
        # (cost >= 2 v0 + sqrt t); one fast quantum is excluded by left invariance; two or more fast cost >= v0 + min(b, w);
        # four or more cost >= 4 v0.  Three transverse slow quanta are never neutral and never colour singlets.
        w_ = 3 / np.sqrt(t)
        cand.append((min(np.sqrt(t), v0 + min(b, w_) - 2 * v0, 2 * v0), None, "three or more quanta (lower bound)"))
        dmin = min(c[0] for c in cand); att = [c for c in cand if abs(c[0] - dmin) < 1e-9]
        pred = min(b - 2 * v0, v0) if Q == 0 else b / 2
        print(f"t={t} charge {Q}: distance {dmin:.6f}  predicted {pred:.6f}  agree {abs(dmin - pred) < 1e-9};  attained by {len(att)}: "
              + "; ".join(c[2] if isinstance(c[2], str) else f"({c[2][0][3]} l={c[2][0][0]} m={c[2][0][1]:+g}) + ({c[2][1][3]} m={c[2][1][1]:+g})" for c in att))
t = 4.5; v0 = 1 / np.sqrt(t)
print("at t = 9/2: sqrt2/3 =", np.sqrt(2) / 3, " sqrt2/2 =", np.sqrt(2) / 2, "| b(9/2) = w(9/2) =", np.sqrt(12.5) - np.sqrt(4.5), 3 / np.sqrt(4.5))
db = 1 / (2 * np.sqrt(t + 8)) - 1 / (2 * np.sqrt(t)); dw = -1.5 * t ** -1.5
print(f"detuning slopes d b/dt = {db:.6f} (-sqrt2/15 = {-np.sqrt(2)/15:.6f}), d w/dt = {dw:.6f} (-sqrt2/9 = {-np.sqrt(2)/9:.6f}), difference coefficient {db - dw:.6f} (2 sqrt2/45 = {2*np.sqrt(2)/45:.6f})")
