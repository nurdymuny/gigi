"""Exact S^z-sector traces t_m(j) = tr_{S^z=m}(A^j) and spin-sector moments mu_S(j) = t_S(j) - t_{S+1}(j), j = 0..12.
Consistency: summed over the spins of each parity block they reproduce the archived block moments exactly."""
from addendum_common import ORDER, ham, inputs, moments, rows, save, shifted, spin_dims, states

out = []
for c in rows():
    n, k = c["n"], c["n"] // 2
    M = int(c["sectors"]["1"]["screen"]["shift"])
    t = {m: moments(shifted(ham(n, c["edges"], states(n, k + m)), M)) for m in range(k + 1)}
    t[k + 1] = [0] * (ORDER + 1)
    mu = {S: [a - b for a, b in zip(t[S], t[S + 1])] for S in range(k + 1)}
    dims = spin_dims(n)
    assert all(mu[S][0] == dims[S] for S in mu)
    phase = 1 if n % 4 == 0 else -1                           # i^n for even n
    block = {"1": [S for S in mu if phase * (-1) ** S == 1], "-1": [S for S in mu if phase * (-1) ** S == -1]}
    consistent = all([sum(mu[S][j] for S in block[s]) for j in range(ORDER + 1)] == list(map(int, c["sectors"][s]["screen"]["m"]))
                     for s in block)
    out.append(dict(id=c["id"], n=n, shift_M=M, spin_dims={str(S): d for S, d in dims.items()},
                    parity_block_spins=block,
                    Sz_sector_traces={str(m): [str(v) for v in t[m]] for m in range(k + 1)},
                    spin_sector_moments={str(S): [str(v) for v in mu[S]] for S in mu},
                    sums_reproduce_archived_block_moments=consistent))
summary = dict(cases=len(out), consistent=sum(o["sums_reproduce_archived_block_moments"] for o in out))
status = save("spin-moments.json", dict(inputs=inputs(), summary=summary, rows=out))
print(f"spin-moments.json {status}: {summary}")
