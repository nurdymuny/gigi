"""Development analysis for the registered G+N fusion (REGISTRATION-GN-FUSION.md): in-fold temperatures, the
descriptive w_G grid, controls X1-X5, and the frozen all-development temperatures for the submission.
N: B0's held-out fold head per query (verify_development.py); G: the confirmation pipeline's C3 replay distances.
usage: python gn_fusion_dev.py [w_G_registered]   (w_G is set from the public scores once known)
Writes gn-fusion-dev.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WS = Path.home() / "casmi26-data/workspace"
B0DIR = WS / "gigi/research/casmi_submission_readiness_20261207/baseline-v1"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(B0DIR))
import gn_fusion as GF  # noqa: E402
import m5_submission as M  # noqa: E402


def load():
    from scipy import sparse
    from baseline_head import load_package, score_head, stable_order
    groups = json.loads((WS / "cache/pilot-v1/groups.json").read_text())
    pkg = load_package(B0DIR / "assets/baseline_heads.json",
                       json.loads((B0DIR / "head-assets.json").read_text())["assets"]["baseline_heads.json"])
    fold_for = {}
    for f in range(5):
        for i in json.loads((WS / f"casmi/evidence/ranking-development-v2/fold-{f}.json").read_text())["outer_stage"]["external_ids"]:
            fold_for[i] = f
    base = sparse.load_npz(WS / "cache/bits-v1/development/base8.npz").tocsr()
    lay = np.load(WS / "cache/bits-v1/development/layout.npz")
    st = np.r_[0, np.cumsum(lay["lengths"])]
    S_dir = Path.home() / "casmi26-data/work-confirm/dev/scores"
    Q = []
    for i, g in enumerate(groups):
        lo, hi = int(st[i]), int(st[i + 1])
        ids = g["candidates"]
        t = ids.index(g["key"]) if g["key"] in ids else None
        if hi == lo:
            Q.append(dict(i=i, fold=fold_for[i], n=0, t=None)); continue
        sN = np.asarray(score_head(pkg["heads"][fold_for[i]], base[lo:hi], lay["baseline"][lo:hi]), float)
        S = np.load(S_dir / f"{g['key']}.npz")["S"]
        D = S[:, 1] if len(S) and np.isfinite(S[:, 1]).all() else None
        Q.append(dict(i=i, fold=fold_for[i], n=hi - lo, t=t, ids=ids, sN=sN, D=D, S=S,
                      b0_order=np.asarray(stable_order(sN, ids))))
    return Q


def rr(order, t):
    if t is None:
        return 0.0
    pos = int(np.flatnonzero(order == t)[0])
    return 1.0 / (pos + 1) if pos < 25 else 0.0


def main():
    w_reg = float(sys.argv[1]) if len(sys.argv) > 1 else None
    Q = load()
    out = dict(queries=len(Q), with_candidates=sum(q["n"] > 0 for q in Q),
               G_available=sum(q["n"] > 0 and q["D"] is not None for q in Q))
    usable = lambda q: q["n"] > 0 and q["t"] is not None  # noqa: E731
    # in-fold temperatures
    temps = {}
    for k in range(5):
        tr = [q for q in Q if q["fold"] != k and usable(q)]
        TN = GF.fit_temperature([q["sN"] for q in tr], [q["t"] for q in tr], +1)
        trg = [q for q in tr if q["D"] is not None]
        TG = GF.fit_temperature([q["D"] for q in trg], [q["t"] for q in trg], -1)
        temps[k] = dict(T_N=TN[0], T_G=TG[0], nll_N=(TN[1], TN[2]), nll_G=(TG[1], TG[2]))
    out["infold_temperatures"] = temps
    # X5 on held-out folds: calibrated NLL vs T = 1
    x5 = {}
    for name, key, sign in (("N", "sN", +1), ("G", "D", -1)):
        cal = one = 0.0
        for q in Q:
            if not usable(q) or q[key] is None:
                continue
            T = temps[q["fold"]]["T_" + name]
            z = sign * np.asarray(q[key], float)
            cal -= GF._logsoftmax(z / T)[q["t"]]
            one -= GF._logsoftmax(z)[q["t"]]
        x5[name] = dict(heldout_nll_calibrated=cal, heldout_nll_T1=one, improves=bool(cal < one))
    out["X5_calibration"] = x5
    # grid (descriptive) with in-fold temperatures
    grid = [0.0] + [round(0.1 * k, 1) for k in range(1, 10)] + [1.0]
    res = {}
    per = {}
    for w in grid:
        r = []
        for q in Q:
            if q["n"] == 0:
                r.append(0.0); continue
            T = temps[q["fold"]]
            o, _ = GF.order(q["D"], q["sN"], q["ids"], T["T_G"], T["T_N"], w)
            r.append(rr(o, q["t"]))
        per[w] = np.array(r)
        res[w] = float(np.mean(r))
    out["grid_mrr"] = res
    print("grid", res, flush=True)
    # X1: w = 0 equals B0 order (full); X2: w = 1 equals M5 order where G available; X3: G duplicated
    x1 = x2 = x2n = x3 = 0
    for q in Q:
        if q["n"] == 0:
            continue
        T = temps[q["fold"]]
        o0, _ = GF.order(q["D"], q["sN"], q["ids"], T["T_G"], T["T_N"], 0.0)
        if q["D"] is None:
            x1 += not np.array_equal(o0, q["b0_order"])   # N-only path is B0's order by construction
            continue
        x1 += not np.array_equal(o0, q["b0_order"])
        o1, _ = GF.order(q["D"], q["sN"], q["ids"], T["T_G"], T["T_N"], 1.0)
        m5o, _ = M.rank(q["S"], q["sN"], identities=q["ids"])
        x2n += 1
        x2 += not np.array_equal(o1[:25], m5o[:25])
        lG = GF.log_probs(q["D"], q["sN"], T["T_G"], T["T_N"])[0]
        dup = np.logaddexp(np.log(0.3) + lG, np.log(0.7) + lG)
        x3 += not np.array_equal(np.lexsort((np.asarray(q["ids"]), -q["sN"], -np.round(dup, GF.KEY_DECIMALS))),
                                 np.lexsort((np.asarray(q["ids"]), -q["sN"], -np.round(lG, GF.KEY_DECIMALS))))
    out["X1_w0_vs_B0_full_order_mismatches"] = x1
    out["X2_w1_vs_M5_top25_mismatches"] = dict(mismatched=x2, of=x2n)
    out["X3_duplicated_G_mismatches"] = x3
    out["X4_G_unavailable_queries"] = sum(1 for q in Q if q["n"] > 0 and q["D"] is None)
    # frozen temperatures on all development (for the submission)
    allq = [q for q in Q if usable(q)]
    TN = GF.fit_temperature([q["sN"] for q in allq], [q["t"] for q in allq], +1)
    allg = [q for q in allq if q["D"] is not None]
    TG = GF.fit_temperature([q["D"] for q in allg], [q["t"] for q in allg], -1)
    out["frozen_temperatures"] = dict(T_N=TN[0], T_G=TG[0], fitted_on=dict(N=len(allq), G=len(allg)),
                                      note="N fitted on held-out fold-head scores; the notebook applies it to the 5-head ensemble")
    # registered weight, once known: bootstrap and transitions against N alone
    if w_reg is not None:
        w = min(grid, key=lambda x: abs(x - w_reg)) if w_reg not in per else w_reg
        if w_reg not in per:
            r = []
            for q in Q:
                if q["n"] == 0:
                    r.append(0.0); continue
                T = temps[q["fold"]]
                o, _ = GF.order(q["D"], q["sN"], q["ids"], T["T_G"], T["T_N"], w_reg)
                r.append(rr(o, q["t"]))
            per[w_reg] = np.array(r)
        d = per[w_reg] - per[0.0]
        rng = np.random.default_rng(20261210)
        b = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(10000)])
        out["registered"] = dict(w_G=w_reg, mrr_N=float(per[0.0].mean()), mrr_mix=float(per[w_reg].mean()),
                                 diff=float(d.mean()), ci95=[float(np.quantile(b, .025)), float(np.quantile(b, .975))],
                                 improved=int((d > 0).sum()), worsened=int((d < 0).sum()))
    (HERE / "gn-fusion-dev.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("infold_temperatures",)}, indent=1, default=str))


if __name__ == "__main__":
    main()
