"""Stage 1 convergence check: V_1 at a subset of plane points with the split T in {2.5e-4, 5e-4, 1e-3}
(the sector cutoff and the fit window [T, 4T] follow T). The spread is the registered uncertainty.
Writes stage1_conv.json."""
import json
import math
from multiprocessing import Pool
from pathlib import Path

import stage1 as S

HERE = Path(__file__).resolve().parent
TVALS = [2.5e-4, 5e-4, 1e-3]


def one(args):
    T, t, a, b = args
    S.T = T
    S.init()
    M0 = S.m0_table(S.jmax(t) + 2)
    r = S.V_rel(S.spectra_set(t, a, b, M0), S.spectra_set(t, 0.0, 0.0, M0), t, a, b)
    return dict(T=T, t=t, a=a, b=b, V1_rel=float(r["V1_rel"]), c3=r["c3"], rms=r["rms"])


def main():
    pts = []
    for t in S.TS:
        p = S.path_points(t, n=5)
        pts += [(t, *p[1]), (t, 0.5, 0.25), (t, 1.0, 0.0)]
    jobs = [(T, *p) for p in pts for T in TVALS]
    with Pool(8) as pool:
        rows = pool.map(one, jobs)
    groups = {}
    for r in rows:
        groups.setdefault((r["t"], r["a"], r["b"]), []).append(r)
    summary = []
    for k, g in groups.items():
        vals = [x["V1_rel"] for x in g]
        summary.append(dict(t=k[0], a=k[1], b=k[2], values={str(x["T"]): x["V1_rel"] for x in g},
                            spread=max(vals) - min(vals)))
    out = dict(T_values=TVALS, rows=rows, summary=summary, max_spread=max(s["spread"] for s in summary))
    (HERE / "stage1_conv.json").write_text(json.dumps(out, indent=1) + "\n")
    print("max spread", out["max_spread"])
    for s in summary:
        print(s["t"], round(s["a"], 4), round(s["b"], 4), f"{s['spread']:.2e}")


if __name__ == "__main__":
    main()
