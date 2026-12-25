"""Fourth-order Rayleigh-Schroedinger coefficients in the slow model, H = H0 + g V3 + g^2 V4 (unit weights).
E4 = <psi1|V4|psi1> - E2 <psi1|psi1> - <X|R0|X>,  X = V3 psi1 + V4 psi0,  psi1 = -R0 V3 psi0  (psi0 normalized)."""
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

def scale(c, psi): return {s: c * a for s, a in psi.items()}
def add_into(acc, psi, c=1.0):
    for s, a in psi.items(): acc[s] += c * a
    return acc
def R0(psi, E0, drop):
    out = {}; lost = 0.0
    for s, a in psi.items():
        dE = energy(s) - E0
        if abs(dE) < 1e-9: lost += abs(a) ** 2; drop[s] = a; continue
        out[s] = a / dE
    return out, lost
def pt4(psi):
    nrm = math.sqrt(inner(psi, psi).real); psi0 = scale(1 / nrm, psi); E0 = energy(next(iter(psi0)))
    d = {}; psi1, l1 = R0(V3(psi0), E0, d); psi1 = scale(-1, psi1)
    E2 = inner(psi0, V3(psi1)).real + inner(psi0, V4(psi0)).real
    X = add_into(add_into(defaultdict(complex), V3(psi1)), V4(psi0))
    deg = {}; RX, lost = R0(X, E0, deg)
    along = inner(psi0, deg).real if deg else 0.0          # component of X on the degenerate level, along psi0
    off = math.sqrt(max(lost - along ** 2, 0.0))               # anything on the level NOT along psi0 (must be ~0)
    E4 = inner(psi1, V4(psi1)).real - E2 * inner(psi1, psi1).real - inner(X, RX).real
    return E2, E4, along, off
st = states
res = {k: pt4(p) for k, p in st.items()}
print(f"t = {t}")
for k, (E2, E4, along, off) in res.items():
    print(f"  {k:12s}: E2 = {E2:+.10f}  E4 = {E4:+.10f}   (X on degenerate level: along psi0 {along:+.2e}, off psi0 {off:.1e})")
c4 = res["neutral"][1] - res["charge two"][1]
formula = -(t + 1) / math.sqrt(t) * (22 + 4 / t - 4 / t ** 2 + 8 / (t * (t - 1)))
print(f"  g^4 coefficient of neutral - charge two: {c4:+.10f};  eq. (5.5): {formula:+.10f};  difference {c4 - formula:+.2e}")
