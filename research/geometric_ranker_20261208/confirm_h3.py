"""One-look confirmation of H3 on the sealed fresh test set: input builder, gates C1-C4, model refit, scoring, report.
Registered in docs/research/geometric-ranker-20261208/REGISTRATION-HOLDOUT-CONFIRMATION.md (c0a8c6c6).
Environment: RDKit 2026.03.3 and numba (conda-forge env), as the repository's canonical_identity requires.
Usage (in order; each stage refuses if the previous receipt is missing):
  build-dev | gates | refit | replay [workers] | build-holdout | score-holdout [workers] | report-holdout"""
import ast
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
import likely_frag as L  # noqa: E402
import tlb_arm as T  # noqa: E402

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get("CASMI_WORK_CONF", Path.home() / "casmi26-data/work-confirm"))
GAMMA = 0.5
SUPPORTED = ("[M+H]+", "[M-H]-")
COLS = ["inchikey14", "ms2_mzs", "ms2_normalized_intensities", "precursor_mz", "adduct", "ionization_mode",
        "normalized_smiles"]


AUDIT = []


def prep_peaks_fn():
    """The exact source of fpnet.prep_peaks (and MAX_PEAKS), executed with NumPy only (fpnet.py imports torch)."""
    src = (R.UP / "fpnet.py").read_text()
    tree = ast.parse(src)
    keep = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name == "prep_peaks") or
            (isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "MAX_PEAKS" for t in n.targets))]
    ns = {"np": np}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "fpnet.py", "exec"), ns)  # noqa: S102
    return ns["prep_peaks"]


def ranking_mod():
    sys.path.insert(0, str(R.WS / "casmi"))
    import importlib
    return importlib.import_module("casmi.ranking")


def key_map(keys):
    """raw inchikey14 -> official key, from the upstream identity-only split (as the frozen extractor's cohort did)."""
    import pandas as pd
    s = pd.read_parquet(R.WS / "cache/baseline/fold-safe/split.parquet", columns=["inchikey14", "key"])
    s = s[s.key.isin(set(keys))]
    return dict(zip(s.inchikey14, s.key))


def peak_digest(mz, intensity):
    """casmi/peaks.py peak_digest, verbatim rule: sha256 of lexsorted float64 (mz, intensity)."""
    import hashlib
    mz, intensity = np.asarray(mz, "<f8"), np.asarray(intensity, "<f8")
    if mz.ndim != 1 or intensity.ndim != 1 or len(mz) != len(intensity) or not np.isfinite(mz).all() \
            or not np.isfinite(intensity).all():
        raise ValueError("invalid measured peak arrays")
    order = np.lexsort((intensity, mz))
    return hashlib.sha256(mz[order].tobytes() + intensity[order].tobytes()).hexdigest()


def all_row_digests():
    """Peak digest and raw inchikey14 of every train.parquet row, cached once (the audit pass of extract_and_audit).
    Only equality with the selected rows' digests is ever used."""
    import pyarrow.parquet as pq
    cache = WORK / "row-digests.npz"
    if cache.exists():
        z = np.load(cache, allow_pickle=False)
        return z["digest"], z["ik"]
    dig, ik = [], []
    for j, batch in enumerate(pq.ParquetFile(R.RAW / "train.parquet").iter_batches(batch_size=16384, columns=COLS[:3])):
        for row in batch.to_pylist():
            dig.append(peak_digest(row["ms2_mzs"], row["ms2_normalized_intensities"])); ik.append(row["inchikey14"])
        if (j + 1) % 40 == 0:
            print(f"peak audit: {(j + 1) * 16384} rows", flush=True)
    dig, ik = np.array(dig, "U64"), np.array(ik, "U14")
    WORK.mkdir(parents=True, exist_ok=True)
    np.savez(cache, digest=dig, ik=ik)
    return dig, ik


def read_rows(keys):
    """All train.parquet rows of the given identities, with global source row ids (the extract_and_audit rule):
    rows are selected by raw inchikey14 through the identity map and labelled with the official key; a row whose
    structure identity disagrees is an error; rows whose exact peaks also occur under a different official identity
    are excluded (the peak-overlap audit)."""
    import pyarrow.parquet as pq
    import pandas as pd
    rk = ranking_mod()
    kmap = key_map(keys); out, off = [], 0
    pf = pq.ParquetFile(R.RAW / "train.parquet")
    for batch in pf.iter_batches(batch_size=16384, columns=COLS):
        ids = batch.column(0).to_pylist()
        take = [i for i, k in enumerate(ids) if k in kmap]
        if take:
            for i, row in zip(take, batch.take(np.array(take)).to_pylist()):
                row["row_id"] = off + i
                row["official_key"] = kmap[row["inchikey14"]]
                if rk.canonical_identity(row["normalized_smiles"]) != row["official_key"]:
                    raise ValueError(f"raw/published structure identity disagreement at source row {off + i}")
                row["peak_sha256"] = peak_digest(row["ms2_mzs"], row["ms2_normalized_intensities"])
                out.append(row)
        off += batch.num_rows
    owners = {}
    for row in out:
        owners.setdefault(row["peak_sha256"], set()).add(row["official_key"])
    s = pd.read_parquet(R.WS / "cache/baseline/fold-safe/split.parquet", columns=["inchikey14", "key"])
    mapping = dict(zip(s.inchikey14, s.key))
    dig, ik = all_row_digests()
    assert len(dig) == off, "digest cache does not cover train.parquet"
    conflicts = set()
    for d, k in zip(dig, ik):
        if d in owners and owners[d] != {mapping.get(k)}:
            conflicts.add(d)
    good = [r for r in out if r["peak_sha256"] not in conflicts]
    AUDIT.append(dict(selected_rows=len(out), usable_rows=len(good), conflicting_peak_hashes=len(conflicts),
                      removed_rows=len(out) - len(good)))
    print(f"peak-overlap audit: {len(out)} selected, {len(out) - len(good)} removed", flush=True)
    return good


def build(keys, label):
    """Per identity: baseline rows, candidate list (repository rule) and supported-adduct prepared peaks."""
    import pandas as pd
    C = R.Candidates(); rk = ranking_mod(); prep = prep_peaks_fn()
    pool = C.meta; mass = pool.mass.to_numpy(float)
    rows = read_rows(keys)
    by = {}
    for r in rows:
        by.setdefault(r["official_key"], []).append(r)
    ident_cache = {}
    recs = {}
    for key in sorted(keys):
        rs = by.get(key, [])
        frame = pd.DataFrame(rs) if rs else pd.DataFrame(columns=COLS + ["row_id"])
        base = C.fg.baseline_rows(frame) if rs else []
        obs = C.chem.neutral_mass([r["precursor_mz"] for r in base], [r["adduct"] for r in base]) if base else []
        pids = rk.mass_candidates(mass, obs) if len(base) else np.zeros(0, int)
        kept, ckeys, seen = [], [], set()
        for pid in pids:
            p = int(pid)
            if p not in ident_cache:
                ident_cache[p] = rk.canonical_identity(pool.iloc[p].smiles)
            ident = ident_cache[p]
            if ident and ident not in seen:
                seen.add(ident); kept.append(p); ckeys.append(ident)
        spectra = []
        for si, r in enumerate(base):
            if r["adduct"] not in SUPPORTED or not np.isfinite(r["precursor_mz"]) or r["precursor_mz"] <= 0:
                continue
            pm, sq = prep(r["ms2_mzs"], r["ms2_normalized_intensities"], r["precursor_mz"])
            if len(pm):
                spectra.append(dict(source_index=si, mz=pm.astype(float).tolist(), sqrt_i=sq.astype(float).tolist(),
                                    adduct=r["adduct"], precursor=float(r["precursor_mz"]), row_id=int(r["row_id"])))
        recs[key] = dict(key=key, pids=kept, candidates=ckeys, spectra=spectra, n_rows=len(rs), n_baseline=len(base))
    (WORK / label).mkdir(parents=True, exist_ok=True)
    (WORK / label / "inputs.json").write_text(json.dumps(recs))
    (WORK / label / "peak-overlap-audit.json").write_text(json.dumps(AUDIT[-1], indent=1) + "\n")
    print(f"{label}: built {len(recs)} identities", flush=True)
    return recs


def gates():
    """C1 candidate parity and C2 peak parity on development (no reserved data involved)."""
    import gzip
    groups = json.loads((R.WS / "cache/bits-v1/development/groups.json").read_text())
    recs = json.loads((WORK / "dev" / "inputs.json").read_text())
    c1_bad = [g["key"] for g in groups if recs[g["key"]]["pids"] != g["pids"] or recs[g["key"]]["candidates"] != g["candidates"]]
    c2_checked = c2_bad = 0
    for qi, g in enumerate(groups):
        with gzip.open(R.F3 / f"{qi:04d}.jsonl.gz", "rt", encoding="utf-8") as s:
            h = json.loads(next(s))
        mine = {sp["source_index"]: sp for sp in recs[g["key"]]["spectra"]}
        for sp in h["spectra"]:
            c2_checked += 1
            m = mine.get(sp["source_index"])
            # F3 stores I = sqrt^2 (build_bank.py); compare in that convention, at float32 as prep_peaks returns
            ok = m is not None and np.array_equal(np.asarray(m["mz"], np.float32), np.asarray(sp["mz"], np.float32)) and \
                np.array_equal(np.asarray(m["sqrt_i"], np.float32) ** 2, np.asarray(sp["intensity"], np.float32))
            c2_bad += int(not ok)
    import pandas as pd
    cohort = pd.read_csv(R.WS / "casmi/evidence/fold-holdout/cohort.csv")
    km = key_map([g["key"] for g in groups])
    map_ok = all(km.get(i) == k for i, k in zip(cohort.inchikey14, cohort.official_key))
    out = dict(identity_map_matches_cohort=bool(map_ok), C1=dict(queries=len(groups), mismatched=len(c1_bad), examples=c1_bad[:10], pass_=not c1_bad),
               C2=dict(f3_spectra_checked=c2_checked, mismatched=c2_bad, pass_=c2_bad == 0),
               dev_queries_with_spectra=sum(1 for r in recs.values() if r["spectra"]),
               rdkit=__import__("rdkit").__version__)
    out["pass"] = out["C1"]["pass_"] and out["C2"]["pass_"] and out["identity_map_matches_cohort"]
    (HERE / "confirm-gates.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    return out["pass"]


def _truth_xy(rec):
    C = L._C
    if rec["key"] not in rec["candidates"] or not rec["spectra"]:
        return None
    pid = rec["pids"][rec["candidates"].index(rec["key"])]
    try:
        frags, bonds = C.fragments(int(pid))
    except C.fg.Refusal:
        return None
    X, inv, classes, root = L.fragment_features(frags, bonds, C.meta.iloc[int(pid)].smiles)
    y = L.class_explained(classes, rec["spectra"])[inv].astype(float)
    return X, y


def refit():
    """The declared logistic model, refitted once on all 1,280 development identities (C4 order: before holdout)."""
    assert json.loads((HERE / "confirm-gates.json").read_text())["pass"], "gates C1/C2 must pass first"
    L._init()
    recs = json.loads((WORK / "dev" / "inputs.json").read_text())
    data = [d for d in (_truth_xy(r) for r in recs.values()) if d is not None]
    X = np.vstack([d[0] for d in data]); y = np.concatenate([d[1] for d in data])
    w = L.fit_logistic(X, y)
    (HERE / "confirm-model.json").write_text(json.dumps(dict(coef=w.tolist(), molecules=len(data), rows=int(len(y)),
                                                             positives=int(y.sum()), gamma=GAMMA), indent=1) + "\n")
    print(f"refit on {len(data)} molecules, {len(y)} fragments", flush=True)


_W = None


def _init_score(model_coefs):
    global _W
    L._init(); _W = [np.asarray(c) for c in model_coefs]


def score_rec(task):
    key, rec, model_index, out_dir = task
    out = Path(out_dir) / f"{key}.npz"
    if out.exists():
        return key
    n = len(rec["pids"]); S = np.full((n, 2), np.nan); info = np.zeros((n, 2), np.int64)
    sp = [dict(mz=np.asarray(s["mz"]), sqrt_i=np.asarray(s["sqrt_i"]), adduct=s["adduct"]) for s in rec["spectra"]]
    if sp and n:
        pre = {}
        for s in rec["spectra"]:
            pre.setdefault(s["adduct"], []).append(s["precursor"])
        adducts = sorted(pre)
        q = G.spectrum_object(sp, {a: float(np.median(v)) for a, v in pre.items()}, L.LIB)
        deltas = [L._C.frag.ion_deltas(a)[0] for a in adducts]
        if q is not None:
            for ci, pid in enumerate(rec["pids"]):
                try:
                    frags, bonds = L._C.fragments(int(pid))
                    X, inv, classes, root = L.fragment_features(frags, bonds, L._C.meta.iloc[int(pid)].smiles)
                    p = L.predict(_W[model_index], X); refused = 0
                except L._C.fg.Refusal:
                    classes = np.unique(np.round(L._C.masses(int(pid)), 3)); root = int(np.argmax(classes)); p = None; refused = 1
                c0 = L.candidate_weighted(classes, root, deltas, np.ones(len(classes)))
                cw = L.class_weights(p, inv, len(classes), GAMMA) if p is not None else np.ones(len(classes))
                c5 = L.candidate_weighted(classes, root, deltas, cw)
                D = T.feature_dist(q, c0)
                S[ci] = [float(T.ot.emd2(q.w, c0.w, D, numItermax=10_000_000)), float(T.ot.emd2(q.w, c5.w, D, numItermax=10_000_000))]
                info[ci] = (len(classes), refused)
    np.savez(out, S=S, info=info, n_spectra=len(sp))
    return key


def score(label, coefs, model_for, workers, fresh=False):
    recs = json.loads((WORK / label / "inputs.json").read_text())
    out_dir = WORK / label / "scores"
    if fresh:
        assert not out_dir.exists(), f"{out_dir} exists: the one-look score must start from an empty directory"
    out_dir.mkdir(exist_ok=True)
    tasks = [(k, r, model_for(k), str(out_dir)) for k, r in recs.items()]
    t0 = time.time()
    with Pool(workers, initializer=_init_score, initargs=(coefs,)) as pool:
        for i, _ in enumerate(pool.imap_unordered(score_rec, tasks)):
            if (i + 1) % 100 == 0:
                print(f"{label}: {i + 1}/{len(tasks)} ({time.time() - t0:.0f} s)", flush=True)


def summarise(label, seed):
    recs = json.loads((WORK / label / "inputs.json").read_text())
    r0, r5, s0, s5 = [], [], [], []
    for k, rec in recs.items():
        z = np.load(WORK / label / "scores" / f"{k}.npz")
        t = rec["candidates"].index(k) if k in rec["candidates"] else None
        S = z["S"]
        a = R.rr(S[:, 0], t) if (t is not None and np.isfinite(S).all() and len(S)) else 0.0
        b = R.rr(S[:, 1], t) if (t is not None and np.isfinite(S).all() and len(S)) else 0.0
        r0.append(a); r5.append(b)
        if t is not None and np.isfinite(S).all() and len(S):
            size = z["info"][:, 0]; idx = np.flatnonzero(np.abs(size - size[t]) <= 0.1 * max(size[t], 1))
            tt = int(np.flatnonzero(idx == t)[0])
            s0.append(R.rr(S[idx, 0], tt)); s5.append(R.rr(S[idx, 1], tt))
        else:
            s0.append(0.0); s5.append(0.0)
    r0, r5 = np.array(r0), np.array(r5); d = r5 - r0
    rng = np.random.default_rng(seed)
    boots = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(10000)])
    sp_only = np.array([bool(rec["spectra"]) for rec in recs.values()])
    has = np.array([bool(rec["spectra"]) and k in rec["candidates"] for k, rec in recs.items()])
    return dict(n=len(d), mrr_M0=float(r0.mean()), mrr_M5=float(r5.mean()), diff=float(d.mean()),
                one_sided_975_lower=float(np.quantile(boots, 0.025)), improved=int((d > 0).sum()), worsened=int((d < 0).sum()),
                tied=int((d == 0).sum()),
                registered_spectrum_subset=dict(rule="at least one usable spectrum (the registered descriptive subset)",
                                                n=int(sp_only.sum()), mrr_M0=float(r0[sp_only].mean()) if sp_only.any() else None,
                                                mrr_M5=float(r5[sp_only].mean()) if sp_only.any() else None),
                queries_with_spectrum_and_truth=int(has.sum()),
                mrr_M0_on_those=float(r0[has].mean()) if has.any() else None, mrr_M5_on_those=float(r5[has].mean()) if has.any() else None,
                queries_without_spectra=int(sum(1 for r in recs.values() if not r["spectra"])),
                queries_without_truth=int(sum(1 for k, r in recs.items() if k not in r["candidates"])),
                size_matched=dict(mrr_M0=float(np.mean(s0)), mrr_M5=float(np.mean(s5))))


PIN = HERE / "confirm-pin.json"
CODE = ("confirm_h3.py", "likely_frag.py", "fgw_arm.py", "tlb_arm.py", "fr_casmi.py")


def pin_now(stage):
    """Hashes that must not change between this stage and scoring."""
    d = dict(model=R.sha(HERE / "confirm-model.json"), code={p: R.sha(HERE / p) for p in CODE},
             reservation=R.sha(R.WS / "casmi/evidence/bit-holdout/reservation.csv"),
             row_digests=R.sha(WORK / "row-digests.npz"), gates=R.sha(HERE / "confirm-gates.json"))
    if stage == "inputs":
        d["holdout_inputs"] = R.sha(WORK / "holdout" / "inputs.json")
        d["holdout_audit"] = R.sha(WORK / "holdout" / "peak-overlap-audit.json")
    return d


def check_pin(stage):
    pins = json.loads(PIN.read_text())
    assert stage in pins, f"no committed pin for stage {stage}"
    now = pin_now(stage)
    bad = [k for k in pins[stage] if pins[stage][k] != now.get(k)]
    assert not bad, f"pinned hashes changed: {bad}"


def holdout_keys():
    import pandas as pd
    r = pd.read_csv(R.WS / "casmi/evidence/bit-holdout/reservation.csv")
    return sorted(r.loc[r.role == "test", "official_key"])


if __name__ == "__main__":
    cmd = sys.argv[1]
    w = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 12
    if cmd == "build-dev":
        groups = json.loads((R.WS / "cache/bits-v1/development/groups.json").read_text())
        build([g["key"] for g in groups], "dev")
    elif cmd == "gates":
        sys.exit(0 if gates() else 1)
    elif cmd == "refit":
        refit()
    elif cmd == "replay":
        groups, ext, inner = R.load_cohort()
        fold_of = {groups[i]["key"]: k for k in range(5) for i in ext[k]}
        coefs = [m["coef"] for m in json.loads((HERE / "lf-models.json").read_text())["models"]]
        score("dev", coefs, lambda key: fold_of[key], w)
        res = summarise("dev", 20261208)
        (HERE / "confirm-dev-replay.json").write_text(json.dumps(res, indent=1) + "\n"); print(json.dumps(res, indent=1))
    elif cmd == "pin":
        stage = sys.argv[2]
        pins = json.loads(PIN.read_text()) if PIN.exists() else {}
        assert stage not in pins, f"stage {stage} already pinned"
        pins[stage] = pin_now(stage)
        PIN.write_text(json.dumps(pins, indent=1) + "\n"); print(json.dumps(pins[stage], indent=1))
    elif cmd == "build-holdout":
        assert json.loads((HERE / "confirm-gates.json").read_text())["pass"] and (HERE / "confirm-model.json").exists(), \
            "C4: gates must pass and the refitted model must exist before any reserved row is read"
        check_pin("model")
        assert not (WORK / "holdout").exists(), "the holdout build must start from an empty directory"
        build(holdout_keys(), "holdout")
    elif cmd == "score-holdout":
        check_pin("model"); check_pin("inputs")
        coef = json.loads((HERE / "confirm-model.json").read_text())["coef"]
        score("holdout", [coef], lambda key: 0, w, fresh=True)
    elif cmd == "report-holdout":
        res = summarise("holdout", 20261209)
        res["H3_confirmed"] = bool(res["one_sided_975_lower"] > 0 and res["improved"] > res["worsened"])
        res["code_sha256"] = {p: R.sha(HERE / p) for p in ("confirm_h3.py", "likely_frag.py", "fgw_arm.py", "tlb_arm.py", "fr_casmi.py")}
        res["model_sha256"] = R.sha(HERE / "confirm-model.json")
        res["pins"] = json.loads(PIN.read_text())
        (HERE / "confirm-holdout-result.json").write_text(json.dumps(res, indent=1) + "\n"); print(json.dumps(res, indent=1))
