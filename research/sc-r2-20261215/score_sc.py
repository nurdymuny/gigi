"""S_C: score the registered decision per (g2, Mq) from the receipts (reads files only; computes no spectrum).
Registration: docs/research/helike-sc-R2-interval-lehmann-registration-2026-11-26.md, amendment 3.
S_C PROVED at (g2, Mq) iff
  (1) the Lemma R windows lie below that frozen rho_C, and Lemma 3 holds (Temple receipt);
  (2) the best interval l_5 of the R2 chain is >= tau = rho_C - V_bg (Arb comparison);
  (3) O1 and O2 are PROVED at that frozen rho_C.
usage (repo root): python3.11 research/sc-r2-20261215/score_sc.py
"""
import json
import re
import sys
from pathlib import Path

from flint import arb

HERE = Path(__file__).resolve().parent
T = json.load(open(HERE.parent / "temple-20261125" / "cone_temple_c31aab8e.json"))


def outside(g2, mq):
    """O1 from the first frozen run; O2 from the rerun under amendment 4's 4,000,000-cell budget (the first frozen O2 runs
    stopped at the registered 1,000,000 cells and are reported, not scored)."""
    f1 = HERE / "outside" / f"o12_g{g2}_Mq{mq}_frozen.txt"
    f2 = HERE / "outside" / f"o2_g{g2}_Mq{mq}_frozen_budget4M.txt"
    t1 = f1.read_text() if f1.exists() else ""
    t2 = f2.read_text() if f2.exists() else ""
    o1 = re.search(r"O1: (\w+)", t1)
    o2 = re.search(r"O2: (\w+)", t2)
    o2first = re.search(r"O2: (\w+); (\d+) cells", t1)
    return (o1.group(1) if o1 else None), (o2.group(1) if o2 else None), (o2first.groups() if o2first else None)


rows = []
for g2 in ("0.002", "0.004"):
    rf = HERE / f"r2_g{g2}.json"
    R = json.load(open(rf)) if rf.exists() else None
    if R is not None:
        steps = R["steps"]
        best = max((st["l5"] for st in steps if st.get("l5") is not None), default=float("-inf"))
        vbg = arb(R["frozen"]["V_bg"]) if "frozen" in R else None
        comp = R.get("completeness", {})
        print(f"g2 = {g2}: R2 chain (constants vJ {R['vj']}, beta_u {R['beta_u']}, beta_v {R['beta_v']}; w2s {R['w2s']!r}, "
              f"w2t {R['w2t']!r})")
        print(f"    base list complete below B = {comp.get('B')}; first rho = {steps[0]['rho']!r}")
        for st in steps:
            print(f"    step {st['step']}: s = {st['s']}, N = {st['N']}, rho = {st['rho']!r}: interval l_5 = {st['l5']!r}, "
                  f"l_11 = {st['l11']!r}; eta {st['eta']:.1e}, Weyl shift {st['weyl_shift']:.1e}")
    else:
        best, vbg = None, None
        print(f"g2 = {g2}: R2 receipt missing")
    for c in T["results"]["controls"]:
        if abs(c["g2"] - float(g2)) > 1e-12:
            continue
        mq, d = c["Mq"], c["decision"]
        hi = d["rho_c"][1]
        st = {s["name"]: s for s in c["states"]}
        mu = {m[0]: m[1] for m in d["mu"]}
        up = {n: st[n]["center"] + st[n]["s"][1] + max(mu[n][1], 0.0) + max(st[n]["r_upper"], st[n]["residual_upper"])
              for n in st}
        win = all(v < hi for v in up.values()) and bool(d["lemma3"])
        if vbg is not None and best is not None:
            tau = arb(repr(hi)) - vbg
            l5ok = best != float("-inf") and bool(arb(best) >= tau)
            tau_s = tau.str(15)
        else:
            l5ok, tau_s = False, "n/a"
        o1, o2, first = outside(g2, mq)
        proved = win and l5ok and o1 == "PROVED" and o2 == "PROVED"
        rows.append((g2, mq, d["verdict"], proved))
        print(f"  Mq {mq} (Temple: {d['verdict']}): frozen rho_C {hi!r}, tau {tau_s}")
        print(f"      (1) windows below rho_C and Lemma 3: {win}  (Helike windows end at {max(up['helike_plus'], up['helike_minus']):.6f})")
        print(f"      (2) best interval l_5 {best!r} >= tau: {l5ok}")
        print(f"      (3) outside at the frozen rho_C: O1 {o1}, O2 {o2} (amendment 4 budget; the first O2 run: {first[0] + ' at ' + first[1] + ' cells' if first else 'n/a'})")
        print(f"      -> S_C {'PROVED' if proved else 'UNRESOLVED'}")
print("summary: " + "; ".join(f"g2 {g} Mq {m} ({v}) S_C {'PROVED' if p else 'UNRESOLVED'}" for g, m, v, p in rows))
