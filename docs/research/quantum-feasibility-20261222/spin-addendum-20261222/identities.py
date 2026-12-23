"""Section 2 identities, checked on all 24 archived cases.
(i) F = X^n acts as i^n (-1)^S on each total-spin block of S^z = 0;  (ii) m+_j - m-_j = tr(Z^n A^j) for j = 0..12;
(iii) the first possible contrast (signed hafnian) and the next-order closed form."""
import math
import numpy as np
from addendum_common import (ORDER, ham, inputs, moments, next_order_terms, rows, save, shifted, states, hafnian)


def s2_matrix(n, st):
    idx = {b: i for i, b in enumerate(st)}
    S2 = np.diag(np.full(len(st), 3 * n / 4))
    for i, b in enumerate(st):
        for p in range(n):
            for q in range(p + 1, n):
                diff = ((b >> p) ^ (b >> q)) & 1
                S2[i, i] += 0.5 * (1 - 2 * diff)
                if diff:
                    S2[idx[b ^ (1 << p) ^ (1 << q)], i] += 1.0
    return S2


out = []
for c in rows():
    n, k = c["n"], c["n"] // 2
    M = int(c["sectors"]["1"]["screen"]["shift"])
    mp = list(map(int, c["sectors"]["1"]["screen"]["m"]))
    mm = list(map(int, c["sectors"]["-1"]["screen"]["m"]))
    tz = [0] * (ORDER + 1)                                  # tr(Z^n A^j) = sum_w (-1)^w tr(A_w^j), n even
    for w in range(n + 1):
        for j, t in enumerate(moments(shifted(ham(n, c["edges"], states(n, w)), M))):
            tz[j] += (-1) ** w * t
    st = states(n, k)
    H = np.array(ham(n, c["edges"], st), dtype=float)
    ev, U = np.linalg.eigh(s2_matrix(n, st))
    Sv = np.rint((-1 + np.sqrt(1 + 4 * ev)) / 2).astype(int)
    assert np.allclose(ev, Sv * (Sv + 1))
    Fm = np.zeros((len(st), len(st)))
    pos = {b: i for i, b in enumerate(st)}
    for i, b in enumerate(st):
        Fm[pos[b ^ ((1 << n) - 1)], i] = 1
    phase = int(round((1j ** n).real))
    dev, floors, fsign = 0.0, {}, {}
    for S in sorted(set(Sv.tolist())):
        B = U[:, Sv == S]
        target = phase * (-1) ** S
        dev = max(dev, float(np.abs(B.T @ Fm @ B - target * np.eye(B.shape[1])).max()))
        floors[S] = float(np.linalg.eigvalsh(B.T @ H @ B).min())
        fsign[S] = target
    nxt = next_order_terms(n, c["edges"], M)
    w = {(min(p, q), max(p, q)): J for p, q, J in c["edges"]}
    haf = hafnian(list(range(n)), w)
    first = next((j for j in range(ORDER + 1) if mp[j] != mm[j]), None)
    out.append(dict(
        id=c["id"], n=n, shift_M=M,
        spin_parity=dict(F_eigenvalue_by_S={str(S): v for S, v in fsign.items()}, max_deviation=dev, holds=dev < 1e-9),
        contrast=dict(trace_Zn_A_j=[str(v) for v in tz], archived_m_plus_minus_m_minus=[str(a - b) for a, b in zip(mp, mm)],
                      holds_all_orders=all(tz[j] == mp[j] - mm[j] for j in range(ORDER + 1))),
        first_order=dict(order=k, hafnian=haf, predicted=str((-4) ** k * math.factorial(k) * haf), archived=str(mp[k] - mm[k]),
                         holds=(-4) ** k * math.factorial(k) * haf == mp[k] - mm[k]),
        next_order=dict(order=k + 1, hafnian=nxt["hafnian"], doubled_edge_sum=nxt["doubled_edge_sum"], claw_sum=nxt["claw_sum"],
                        predicted=str(nxt["predicted"]), archived=str(mp[k + 1] - mm[k + 1]),
                        holds=nxt["predicted"] == mp[k + 1] - mm[k + 1]),
        first_differing_order=first,
        floor_by_spin=floors, spin_of_floor=min(floors, key=floors.get)))
summary = dict(
    cases=len(out),
    spin_parity_holds=sum(o["spin_parity"]["holds"] for o in out),
    contrast_identity_holds_all_orders=sum(o["contrast"]["holds_all_orders"] for o in out),
    first_order_holds=sum(o["first_order"]["holds"] for o in out),
    next_order_holds=sum(o["next_order"]["holds"] for o in out),
    floors_by_spin_count={str(S): sum(o["spin_of_floor"] == S for o in out) for S in range(5)})
status = save("identities.json", dict(inputs=inputs(), summary=summary, rows=out))
print(f"identities.json {status}: {summary}")
for o in out:
    if o["first_order"]["hafnian"] == 0:
        print(f"  {o['id']}: hafnian 0; next-order contrast predicted {o['next_order']['predicted']}, archived {o['next_order']['archived']}")
