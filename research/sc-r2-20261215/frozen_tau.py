"""R2 amendment 3, item 5: the frozen rho_C of the Temple receipt per (g2, Mq), in the Lehmann convention
(tau = rho_C - V_bg, Arb), and the Lemma R windows with conservative upper ends centre + s + mu + max(r, residual).
usage: python3.11 research/sc-r2-20261215/frozen_tau.py  (from the repo root; reads JSON and the R1 model only)"""
import sys, json
sys.path.insert(0, "scripts")
from flint import arb
import helike_sc_r1 as r1
import helike_sc_outside as O
T = json.load(open("research/temple-20261125/cone_temple_c31aab8e.json"))
for g2 in (0.002, 0.004):
    M = r1.Model(g2)
    rec = O.tau_C(M)
    print(f"g2 = {g2}: V_bg = {M.V0.str(25, radius=True)}; recomputed tau (R1.9.2) = {rec.str(15, radius=True)}")
    for c in T["results"]["controls"]:
        if abs(c["g2"] - g2) > 1e-12:
            continue
        d = c["decision"]
        hi = d["rho_c"][1]
        tau = arb(repr(hi)) - M.V0
        st = {s["name"]: s for s in c["states"]}
        mu = {m[0]: m[1] for m in d["mu"]}
        up = {n: st[n]["center"] + st[n]["s"][1] + max(mu[n][1], 0.0) + max(st[n]["r_upper"], st[n]["residual_upper"])
              for n in ("ground", "helike_plus", "helike_minus", "competitor")}
        ok = all(v < hi for v in up.values()) and d["lemma3"]
        print(f"  Mq {c['Mq']} (Temple verdict {d['verdict']}): frozen rho_C = {hi!r}; tau = {tau.str(20, radius=True)} "
              f"(minus recomputed {float((tau - rec).mid()):+.3e})")
        print(f"    windows' upper ends: " + ", ".join(f"{n} {v:.6f}" for n, v in up.items())
              + f"; helike_upper (receipt) {d['helike_upper'][1]:.6f}; lemma3 {d['lemma3']}; all below rho_C: {ok}")
