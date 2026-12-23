"""Section 6 of the note, made certified (retrospective, development panel).
Leader rule as archive_diagnosis.py: the sector whose chosen seed has the lower exact trial energy (ties to +).
At each Krylov prefix r the leader's saved Trotter Ritz vector is projected onto half filling; its binary64 entries
are exact rationals, so its exact Rayleigh quotient is a valid upper bound for the half-filling floor. U_r is the
smaller of that quotient and the trial bound u. The rival is then decided by the registered certificate on its
archived moments, and every spin sector by the same certificate on its exact moments."""
from fractions import Fraction as F
import math
import numpy as np
from addendum_common import (TROTTER, certify, ham, inputs, moments, rows, save, shifted, spin_dims, states)

R_LIST = (1, 2, 4, 6, 8, 10)
Z = np.load(TROTTER)
out, tot = [], {r: dict(rivals=0, spin_states=0) for r in R_LIST}
for c in rows():
    n, k = c["n"], c["n"] // 2
    M = int(c["sectors"]["1"]["screen"]["shift"])
    plus, minus = c["sectors"]["1"], c["sectors"]["-1"]
    tp, tm = F(plus["seeds"][plus["chosen"]]["trial_energy"]), F(minus["seeds"][minus["chosen"]]["trial_energy"])
    leader, rival, tag, rtag = (plus, minus, "plus", "-1") if tp <= tm else (minus, plus, "minus", "1")
    u = min(tp, tm)
    half = states(n, k)
    Hh = ham(n, c["edges"], half)
    Hf = np.zeros((1 << n, 1 << n))
    for b in range(1 << n):
        for p, q, J in c["edges"]:
            diff = ((b >> p) ^ (b >> q)) & 1
            Hf[b, b] += J * (1 - 2 * diff)
            if diff:
                Hf[b ^ (1 << p) ^ (1 << q), b] += 2 * J
    t = {m: moments(shifted(ham(n, c["edges"], states(n, k + m)), M)) for m in range(k + 1)}
    t[k + 1] = [0] * 13
    dims = spin_dims(n)
    V = Z[f"{c['id']}_{tag}_{leader['chosen']}"]
    steps = []
    for r in R_LIST:
        Vr = V[:, :r]
        S = Vr.conj().T @ Vr
        K = Vr.conj().T @ Hf @ Vr
        w, W = np.linalg.eigh((S + S.conj().T) / 2)
        keep = w > 1e-10 * w.max()
        Wk = W[:, keep] / np.sqrt(w[keep])
        ev, Y = np.linalg.eigh(Wk.conj().T @ K @ Wk)
        psi = Vr @ (Wk @ Y[:, 0])
        x = [psi[b] for b in half]
        a = [F(float(z.real)) for z in x]
        bb = [F(float(z.imag)) for z in x]
        d = len(half)
        num = sum(a[i] * sum(Hh[i][j] * a[j] for j in range(d) if Hh[i][j]) for i in range(d))
        num += sum(bb[i] * sum(Hh[i][j] * bb[j] for j in range(d) if Hh[i][j]) for i in range(d))
        rq = num / (sum(v * v for v in a) + sum(v * v for v in bb))
        Ur = min(u, rq)
        T = F(M) - Ur
        cert = certify([int(v) for v in rival["screen"]["m"]], T)
        spins = [S_ for S_ in range(k + 1) if certify([p - q for p, q in zip(t[S_], t[S_ + 1])], T) is not None]
        steps.append(dict(r=r, vector_real_hex=[float(z.real).hex() for z in x], vector_imag_hex=[float(z.imag).hex() for z in x],
                          rayleigh_quotient=str(rq), U_r=str(Ur), U_r_float=float(Ur), bound_source="ritz" if rq < u else "trial",
                          rival_excluded=cert is not None, rival_certificate=cert,
                          spins_excluded=spins, spin_states_excluded=sum(dims[S_] for S_ in spins)))
        tot[r]["rivals"] += cert is not None
        tot[r]["spin_states"] += sum(dims[S_] for S_ in spins)
    floor = min(plus["floor"], minus["floor"])
    assert all(s["U_r_float"] >= floor - 1e-9 for s in steps), "a bound fell below the archived floor"
    out.append(dict(id=c["id"], n=n, shift_M=M, leader=tag, leader_seed=leader["chosen"], rival=rtag, trial_bound_u=str(u),
                    archived_floor=floor, archived_rival_floor=rival["floor"], steps=steps))
summary = {f"r={r}": dict(rivals_excluded=v["rivals"], sector_jobs=48 - v["rivals"], job_reduction=f"{v['rivals'] / 48:.4f}",
                          spin_states_excluded=v["spin_states"], of_states=1080) for r, v in tot.items()}
status = save("certified-incumbents.json", dict(inputs=inputs(), summary=summary, rows=out))
print(f"certified-incumbents.json {status}")
for key, v in summary.items():
    print(f"  {key}: rivals {v['rivals_excluded']}/24 -> {v['sector_jobs']} jobs; spin-resolved states {v['spin_states_excluded']}/1080")
