"""Independent check: second-order Rayleigh-Schroedinger shifts in the 9-oscillator slow model (unit weights).
Modes k = 3*i + c, i = 0 axial, 1, 2 transverse rows; c = colour. q_k = (a_k + a_k^dag)/sqrt(2 w_k)."""
import itertools, math, sys
from collections import defaultdict
t = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
om = [math.sqrt(t)] * 3 + [1 / math.sqrt(t)] * 6
def add(acc, st, amp):
    if abs(amp) > 0: acc[st] += amp
def apply_q(k, psi):
    out = defaultdict(complex); f = 1 / math.sqrt(2 * om[k])
    for st, amp in psi.items():
        n = st[k]
        if n > 0: s2 = list(st); s2[k] -= 1; add(out, tuple(s2), amp * f * math.sqrt(n))
        s2 = list(st); s2[k] += 1; add(out, tuple(s2), amp * f * math.sqrt(n + 1))
    return out
def apply_cr(k, psi, coef=1.0):
    out = defaultdict(complex)
    for st, amp in psi.items():
        s2 = list(st); s2[k] += 1; add(out, tuple(s2), coef * amp * math.sqrt(st[k] + 1))
    return out
def lin(*terms):
    out = defaultdict(complex)
    for c, psi in terms:
        for st, amp in psi.items(): out[st] += c * amp
    return out
def inner(p, q): return sum(p[s].conjugate() * a for s, a in q.items() if s in p)
eps = {(0,1,2): 1, (1,2,0): 1, (2,0,1): 1, (0,2,1): -1, (2,1,0): -1, (1,0,2): -1}
cub = -(om[0] + om[3] + om[6])           # V3 = g * cub * det(q1, q2, q3)
def V3(psi):
    out = defaultdict(complex)
    for (a, b, c), e in eps.items():
        tmp = apply_q(0*3 + a, apply_q(1*3 + b, apply_q(2*3 + c, psi)))
        for s, amp in tmp.items(): out[s] += cub * e * amp
    return out
def V4(psi):  # (1/2) sum_{i<j} [ |q_i|^2 |q_j|^2 - (q_i . q_j)^2 ]
    out = defaultdict(complex)
    for i, j in ((0, 1), (1, 2), (0, 2)):
        for a in range(3):
            for b in range(3):
                t1 = apply_q(3*i + a, apply_q(3*i + a, apply_q(3*j + b, apply_q(3*j + b, psi))))
                t2 = apply_q(3*i + a, apply_q(3*j + a, apply_q(3*i + b, apply_q(3*j + b, psi))))
                for s, amp in t1.items(): out[s] += 0.5 * amp
                for s, amp in t2.items(): out[s] -= 0.5 * amp
    return out
def energy(st): return sum(n * w for n, w in zip(st, om))
def second_order(psi):
    nrm = inner(psi, psi).real; E = energy(next(iter(psi)))
    first = inner(psi, V4(psi)).real / nrm
    v = V3(psi); sec = 0.0
    for st, amp in v.items():
        dE = energy(st) - E
        assert abs(dE) > 1e-9, "degenerate intermediate state"
        sec -= abs(amp)**2 / dE
    return first + sec / nrm
vac = {tuple([0] * 9): 1 + 0j}
def Bplus_pair(psi):   # sum_c B+^dag_c B+^dag_c, B+^dag = (a2^dag + i a3^dag)/sqrt2
    out = defaultdict(complex)
    for c in range(3):
        x = lin((1 / math.sqrt(2), apply_cr(3 + c, psi)), (1j / math.sqrt(2), apply_cr(6 + c, psi)))
        y = lin((1 / math.sqrt(2), apply_cr(3 + c, x)), (1j / math.sqrt(2), apply_cr(6 + c, x)))
        for s, amp in y.items(): out[s] += amp
    return out
def neutral_pair(psi):  # sum_c B+^dag_c B-^dag_c
    out = defaultdict(complex)
    for c in range(3):
        x = lin((1 / math.sqrt(2), apply_cr(3 + c, psi)), (-1j / math.sqrt(2), apply_cr(6 + c, psi)))
        y = lin((1 / math.sqrt(2), apply_cr(3 + c, x)), (1j / math.sqrt(2), apply_cr(6 + c, x)))
        for s, amp in y.items(): out[s] += amp
    return out
states = {"vacuum": vac, "charge two": Bplus_pair(vac), "neutral": neutral_pair(vac), "charge four": Bplus_pair(Bplus_pair(vac))}
E2 = {k: second_order(p) for k, p in states.items()}
print(f"t = {t}: absolute second-order shift of the vacuum = {E2['vacuum']:.3e}")
for k in ("charge two", "neutral", "charge four"):
    print(f"  {k:12s}: g^2 coefficient of (E - E_vac) = {E2[k] - E2['vacuum']:+.12f}")
print(f"  neutral - charge two = {E2['neutral'] - E2['charge two']:+.12f};  -4(1 + 1/t) = {-4*(1 + 1/t):+.12f}")
