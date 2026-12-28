"""Score the registered endpoints E1-E4 of the minimax study from its receipts (no new solve).
Run: python -I -B scripts/celestial_minimax_score.py"""
import json
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parents[1]/"research"/"celestial-minimax-20261228"
MID0 = {0.5: 1.44778, 1.0: 1.46137, 2.0: 1.33451, 3.0: 1.22491}
UPPER1 = {1.5: 3.15929, 2.0: 2.04835, 3.0: 1.38198}
data = json.loads((D/"constants.json").read_text())
rows = {(r["n"], r["p"], r["mesh"]): r for r in data["rows"]}
cells = sorted({(n, p) for n, p, _ in rows})
out = dict(cells=[])
print(f"{'n':>2} {'p':>4} {'lower':>10} {'upper':>10} {'gap':>8} {'d lower':>8} {'d upper':>8}  E1")
e1 = True
for n, p in cells:
    c, f = rows[(n, p, "12")], rows[(n, p, "24")]
    dl = abs(f["lower"]/c["lower"] - 1)
    du = abs(f["upper"]/c["upper"] - 1)
    ok = f["gap"] <= 0.02 and dl <= 0.01 and du <= 0.01
    e1 &= ok
    rec = dict(n=n, p=p, lower=f["lower"], upper=f["upper"], gap=f["gap"], lower_change=dl, upper_change=du,
               E1=ok, upper_source=f["upper_source"])
    if n == 0:  # E4: tail bound active (>= 0.99) on consecutive fine nodes
        u, ratio = np.loadtxt(D/f"tail_n0_p{p:g}_m24.csv", delimiter=",", skiprows=1).T
        packet_u = np.loadtxt(D/f"packet_n0_p{p:g}_m24.csv", delimiter=",", skiprows=1)[:, 0]
        on_node = np.isin(u, packet_u)
        act = ratio[on_node] >= 0.99
        best = run = 0
        start = stop = None
        for i, a in enumerate(act):
            run = run + 1 if a else 0
            if run > best:
                best, stop = run, i
        nodes = u[on_node]
        span = (nodes[stop - best + 1], nodes[stop]) if best else (None, None)
        pk = np.loadtxt(D/f"packet_n0_p{p:g}_m24.csv", delimiter=",", skiprows=1)
        edge = pk[np.nonzero(pk[:, 1] > 1e-9*pk[:, 1].max())[0][-1] + 1, 0]
        rec.update(E2=f["lower"] > MID0[p], midpoint=MID0[p], E4=best >= 24, active_run=best,
                   active_span=span, packet_edge=float(edge))
    else:
        rec.update(E3=f["upper"] <= 0.95*UPPER1[p], plain=UPPER1[p], plain_over_lower=UPPER1[p]/f["lower"] - 1)
    out["cells"].append(rec)
    print(f"{n:>2} {p:>4g} {f['lower']:>10.6f} {f['upper']:>10.6f} {f['gap']:>8.4%} {dl:>8.4%} {du:>8.4%}  {'pass' if ok else 'FAIL'}")
out["E1"] = bool(e1)
out["E2"] = bool(all(r["E2"] for r in out["cells"] if r["n"] == 0))
out["E3"] = bool(all(r["E3"] for r in out["cells"] if r["n"] == 1))
out["E4"] = bool(all(r["E4"] for r in out["cells"] if r["n"] == 0))
sg, nn = data.get("signed_n1_p2_m12"), data.get("nonneg_n1_p2_m12")
out["positivity_control"] = dict(signed=sg, nonnegative=nn, excess=sg/nn - 1, passed=bool(sg <= nn*1.005))
for r in out["cells"]:
    if r["n"] == 0:
        print(f"   n=0 p={r['p']:g}: E2 {'pass' if r['E2'] else 'FAIL'} (lower {r['lower']:.4f} vs midpoint {r['midpoint']}),"
              f" E4 {'pass' if r['E4'] else 'FAIL'} (longest active run {r['active_run']} nodes,"
              f" span {r['active_span']}), packet edge {r['packet_edge']:.4g}")
    else:
        print(f"   n=1 p={r['p']:g}: E3 {'pass' if r['E3'] else 'FAIL'} (upper {r['upper']:.6f} vs 0.95 x plain"
              f" {0.95*r['plain']:.6f}; plain is {r['plain_over_lower']:.2%} above the certified lower bound)")
print("positivity control:", out["positivity_control"])
print("E1", out["E1"], "E2", out["E2"], "E3", out["E3"], "E4", out["E4"])
(D/"score.json").write_text(json.dumps(out, indent=2, default=float))
