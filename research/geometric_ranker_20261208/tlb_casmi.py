"""Exact structural arm on the CASMI development cohort: the registered run and report.
Registered in docs/research/geometric-ranker-20261208/REGISTRATION-STRUCTURAL.md. Inputs and parity: as fr_casmi.py.
Usage: python tlb_casmi.py run [workers] [shard] [of]   |   python tlb_casmi.py report
Environment: CASMI_WORKSPACE, CASMI_RAW as for fr_casmi.py; results in CASMI_WORK_TLB (default ~/casmi26-data/work-tlb)."""
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import fgw_arm as G  # noqa: E402
import fr_casmi as R  # noqa: E402
import tlb_arm as T  # noqa: E402

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get("CASMI_WORK_TLB", Path.home() / "casmi26-data/work-tlb"))
ALPHAS = [0.0, 0.25, 0.5, 0.75]
LIB = [m["mass"] for m in json.loads((HERE / "fgw-loss-library.json").read_text())["losses"]]
_C = None


def _init():
    global _C
    _C = R.Candidates()


def candidate(pid, adducts):
    deltas = [_C.frag.ion_deltas(a)[0] for a in adducts]
    try:
        frags, bonds = _C.fragments(int(pid))
        classes, H = G.class_hausdorff(frags)
        root = int(np.flatnonzero(classes == frags[0].rounded)[0])
        refused = 0
    except _C.fg.Refusal:
        classes = np.unique(np.round(_C.masses(int(pid)), 3))
        H = np.full((len(classes), len(classes)), G.CAP); np.fill_diagonal(H, 0.0)
        root = int(np.argmax(classes)); refused = 1
    return G.candidate_object(classes, H, root, deltas, _C.frag.H_MASS), len(classes), refused


def score_query(task):
    qi, precursors = task
    out = WORK / "queries" / f"{qi:04d}.npz"
    if out.exists():
        return qi
    key, pids, spectra = R.query_peaks(qi)
    n = len(pids)
    S = np.full((n, len(ALPHAS)), np.nan); info = np.zeros((n, 2), np.int64); adducts = []
    if spectra:
        pre = {}
        for s in spectra:
            pre.setdefault(s["adduct"], []).append(precursors[s["row_id"]])
        adducts = sorted(pre)
        q = G.spectrum_object(spectra, {a: float(np.median(v)) for a, v in pre.items()}, LIB)
        if q is not None:
            for ci, pid in enumerate(pids):
                c, ncls, refused = candidate(pid, adducts)
                S[ci] = T.scores(q, c, ALPHAS)
                info[ci] = (ncls, refused)
    np.savez(out, S=S, info=info, n_spectra=len(spectra), adducts=np.array(adducts, dtype="U16"))
    return qi


def run(workers=12, shard=0, of=1):
    groups, ext, inner = R.load_cohort()
    (WORK / "queries").mkdir(parents=True, exist_ok=True)
    mine = [qi for qi in range(len(groups)) if qi % of == shard and not (WORK / "queries" / f"{qi:04d}.npz").exists()]
    print(f"shard {shard}/{of}: {len(mine)} queries to score", flush=True)
    rows = [s["row_id"] for qi in mine for s in R.query_peaks(qi)[2]]
    t0 = time.time()
    pre = R.precursor_table(rows)
    todo = [(qi, {r: pre[r] for r in [s["row_id"] for s in R.query_peaks(qi)[2]]}) for qi in mine]
    with Pool(workers, initializer=_init) as pool:
        for k, qi in enumerate(pool.imap_unordered(score_query, todo)):
            if (k + 1) % 50 == 0:
                print(f"{k + 1}/{len(todo)} queries, {time.time() - t0:.0f} s", flush=True)
    print("scored", flush=True)


def report():
    groups, ext, inner = R.load_cohort()
    Z = {qi: np.load(WORK / "queries" / f"{qi:04d}.npz", allow_pickle=False) for qi in range(len(groups))}
    truth = {qi: (g["candidates"].index(g["key"]) if g["key"] in g["candidates"] else None) for qi, g in enumerate(groups)}

    def rr(qi, a, idx=None):
        S = Z[qi]["S"][:, ALPHAS.index(a)]
        t = truth[qi]
        if idx is not None:
            S = S[idx]; t = int(np.flatnonzero(idx == t)[0]) if t is not None and t in idx else None
        return R.rr(S, t) if np.isfinite(S).all() else 0.0

    out = dict(folds=[])
    r0, rs = [], []
    for k in range(5):
        mtr = {a: float(np.mean([rr(i, a) for i in inner[k]])) for a in ALPHAS}
        astar = max(ALPHAS[1:], key=lambda a: (mtr[a], -a))
        out["folds"].append(dict(fold=k, inner_mrr=mtr, alpha_star=astar,
                                 outer_mrr={a: float(np.mean([rr(i, a) for i in ext[k]])) for a in ALPHAS}))
        for i in ext[k]:
            r0.append(rr(i, 0.0)); rs.append(rr(i, astar))
    r0, rs = np.array(r0), np.array(rs); d = rs - r0
    rng = np.random.default_rng(R.SEED)
    boots = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(10000)])
    lower = float(np.quantile(boots, 0.025))
    out["pooled"] = dict(n=len(d), mrr_alpha0=float(r0.mean()), mrr_alpha_star=float(rs.mean()), diff=float(d.mean()),
                         one_sided_975_lower=lower, improved=int((d > 0).sum()), worsened=int((d < 0).sum()), tied=int((d == 0).sum()))
    out["H1_supported"] = bool(lower > 0 and out["pooled"]["improved"] > out["pooled"]["worsened"])
    from scipy.stats import spearmanr
    rh = []
    for qi in Z:
        S, inf = Z[qi]["S"][:, 0], Z[qi]["info"][:, 0]
        if np.isfinite(S).all() and len(S) > 2 and np.ptp(inf) > 0:
            rh.append(spearmanr(S, inf).statistic)
    out["size_bias"] = dict(median_spearman_alpha0_vs_classes=float(np.nanmedian(rh)), queries=len(rh))
    s0, ss = [], []
    for k in range(5):
        a = out["folds"][k]["alpha_star"]
        for i in ext[k]:
            t = truth[i]
            if t is None or not np.isfinite(Z[i]["S"]).all():
                s0.append(0.0); ss.append(0.0); continue
            size = Z[i]["info"][:, 0]; idx = np.flatnonzero(np.abs(size - size[t]) <= 0.1 * max(size[t], 1))
            s0.append(rr(i, 0.0, idx)); ss.append(rr(i, a, idx))
    out["size_matched"] = dict(mrr_alpha0=float(np.mean(s0)), mrr_alpha_star=float(np.mean(ss)))
    out["degenerate"] = dict(refused_candidates=int(sum(Z[q]["info"][:, 1].sum() for q in Z)),
                             queries_without_spectra=int(sum(1 for q in Z if int(Z[q]["n_spectra"]) == 0)),
                             queries_without_truth=int(sum(1 for q in truth if truth[q] is None)))
    out["code_sha256"] = {p: R.sha(HERE / p) for p in ("fgw_arm.py", "tlb_arm.py", "tlb_casmi.py", "fr_casmi.py")}
    (HERE / "tlb-casmi-result.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "folds"}, indent=1))
    for f in out["folds"]:
        print(f["fold"], "alpha*", f["alpha_star"], {a: round(v, 4) for a, v in f["outer_mrr"].items()})


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "run":
        a = sys.argv[2:] + [None] * 3
        run(int(a[0] or 12), int(a[1] or 0), int(a[2] or 1))
    elif cmd == "report":
        report()
