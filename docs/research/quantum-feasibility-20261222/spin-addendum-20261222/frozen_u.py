"""Spin-resolved exclusions at the registered incumbent U (no new incumbent, no oracle).
Exact positive-definiteness ceiling and the registered moment certificate, per case and per sector."""
from fractions import Fraction as F
import math
from addendum_common import (certify, ham, highest_weight_basis, inputs, moments, pd, rows, save, shifted, spin_dims, states)

out = []
tot = dict(states=0, parity=0, nested_pd=0, nested_moments=0, spin_pd=0, spin_moments=0)
for c in rows():
    n, k = c["n"], c["n"] // 2
    M = int(c["sectors"]["1"]["screen"]["shift"])
    U = int(c["incumbent"])
    T = F(M - U)
    dims = spin_dims(n)
    t = {}
    nested = []
    for m in range(k, 0, -1):
        st = states(n, k + m)
        h = ham(n, c["edges"], st)
        t[m] = moments(shifted(h, M))
        nested.append(dict(Sz=m, spins_covered=list(range(m, k + 1)), dim=len(st),
                           pd=pd([[h[i][j] - (U if i == j else 0) for j in range(len(st))] for i in range(len(st))]),
                           certificate=certify(t[m], T)))
    t[0] = moments(shifted(ham(n, c["edges"], states(n, k)), M))
    t[k + 1] = [0] * 13

    def lowest(key):
        m_star = None
        for e in nested:                                   # ordered from m = k downward
            if (e["pd"] if key == "pd" else e["certificate"] is not None):
                m_star = e["Sz"]
            else:
                break
        return m_star
    spin = []
    for S in range(k + 1):
        st, B = highest_weight_basis(n, S)
        assert len(B) == dims[S]
        h = ham(n, c["edges"], st)
        HB = [[sum(h[i][j] * v[j] for j in range(len(st)) if v[j]) for i in range(len(st))] for v in B]
        G = [[sum(B[a][i] * (HB[b][i] - U * B[b][i]) for i in range(len(st))) for b in range(len(B))] for a in range(len(B))]
        mu = [x - y for x, y in zip(t[S], t[S + 1])]
        spin.append(dict(S=S, dim=dims[S], pd=pd(G), certificate=certify(mu, T)))
    parity_excluded = [s for s in ("1", "-1") if int(s) not in c["policies"]["full"]["active"]]
    n_pd, n_mo = lowest("pd"), lowest("moments")
    row = dict(id=c["id"], n=n, U=U, threshold_T=str(T), nested=nested, lowest_nested_Sz_pd=n_pd, lowest_nested_Sz_moments=n_mo,
               spin_sectors=spin, registered_parity_blocks_excluded=parity_excluded)
    row["states_excluded"] = dict(
        nested_pd=sum(dims[S] for S in dims if n_pd is not None and S >= n_pd),
        nested_moments=sum(dims[S] for S in dims if n_mo is not None and S >= n_mo),
        spin_pd=sum(e["dim"] for e in spin if e["pd"]),
        spin_moments=sum(e["dim"] for e in spin if e["certificate"] is not None),
        registered_parity=sum(int(c["sectors"][s]["screen"]["m"][0]) for s in parity_excluded))
    out.append(row)
    tot["states"] += math.comb(n, k)
    tot["parity"] += row["states_excluded"]["registered_parity"]
    for key in ("nested_pd", "nested_moments", "spin_pd", "spin_moments"):
        tot[key] += row["states_excluded"][key]
summary = dict(half_filling_states=tot["states"],
               excluded=dict(registered_parity_blocks=tot["parity"], nested_Sz_pd=tot["nested_pd"], nested_Sz_moments=tot["nested_moments"],
                             spin_sectors_pd=tot["spin_pd"], spin_sectors_moments=tot["spin_moments"]),
               moments_reach_pd_ceiling_every_case=all(o["states_excluded"]["spin_pd"] == o["states_excluded"]["spin_moments"]
                                                       and o["states_excluded"]["nested_pd"] == o["states_excluded"]["nested_moments"] for o in out))
status = save("frozen-u-certificates.json", dict(inputs=inputs(), summary=summary, rows=out))
print(f"frozen-u-certificates.json {status}: {summary}")
