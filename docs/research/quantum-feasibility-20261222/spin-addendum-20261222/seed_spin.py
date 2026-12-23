"""The negative result: the seeds' spin content does not separate Krylov hits from misses (exact-time ledger, r = 10)."""
import itertools
import json
import numpy as np
from addendum_common import STUDY, inputs, rows, save

Z = np.load(STUDY / "statevectors-exact.npz")
out = []
for c in rows():
    n = c["n"]
    N = 1 << n
    H = np.zeros((N, N))
    S2 = np.diag(np.full(N, 3 * n / 4))
    for b in range(N):
        for p, q in itertools.combinations(range(n), 2):
            diff = ((b >> p) ^ (b >> q)) & 1
            S2[b, b] += 0.5 * (1 - 2 * diff)
            if diff:
                S2[b ^ (1 << p) ^ (1 << q), b] += 1.0
        for p, q, J in c["edges"]:
            diff = ((b >> p) ^ (b >> q)) & 1
            H[b, b] += J * (1 - 2 * diff)
            if diff:
                H[b ^ (1 << p) ^ (1 << q), b] += 2 * J
    ev, U = np.linalg.eigh(S2)
    Sv = np.rint((-1 + np.sqrt(1 + 4 * ev)) / 2).astype(int)
    for s, tag in (("1", "plus"), ("-1", "minus")):
        sec = c["sectors"][s]
        floor = sec["floor"]
        spin_floor = {int(S): float(np.linalg.eigvalsh(U[:, Sv == S].T @ H @ U[:, Sv == S]).min()) for S in sorted(set(Sv.tolist()))}
        S_floor = min(spin_floor, key=lambda S: abs(spin_floor[S] - floor))
        for seed in ("CAT", "FIXED", "MATCH"):
            psi = Z[f"{c['id']}_{tag}_{seed}"][:, 0]
            psi = psi / np.linalg.norm(psi)
            w = {int(S): float(np.linalg.norm(U[:, Sv == S].T @ psi) ** 2) for S in sorted(set(Sv.tolist()))}
            fin = [e for e in sec["seeds"][seed]["exact_evolution"] if isinstance(e, dict) and e.get("r") == 10]
            out.append(dict(id=c["id"], sector=s, seed=seed, spin_of_block_floor=S_floor, weight_in_that_spin=w[S_floor],
                            spin_weights={str(S): v for S, v in w.items() if v > 1e-12},
                            reached_floor_within_0_05=abs(fin[0]["energy"] - floor) <= 0.05,
                            archived_lowest_level_weight=sec["seeds"][seed]["lowest_level_weight"]))
hits = [o["weight_in_that_spin"] for o in out if o["reached_floor_within_0_05"]]
miss = [o["weight_in_that_spin"] for o in out if not o["reached_floor_within_0_05"]]
summary = dict(seeds=len(out), hits=len(hits), misses=len(miss),
               hits_by_seed={s: sum(o["reached_floor_within_0_05"] for o in out if o["seed"] == s) for s in ("CAT", "FIXED", "MATCH")},
               weight_in_floor_spin=dict(hits_median=float(np.median(hits)), hits_min=min(hits),
                                         misses_median=float(np.median(miss)), misses_max=max(miss)))
status = save("seed-spin.json", dict(inputs=inputs(), summary=summary, rows=out))
print(f"seed-spin.json {status}: {json.dumps(summary)}")
