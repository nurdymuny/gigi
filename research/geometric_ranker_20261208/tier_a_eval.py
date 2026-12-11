"""Tier A evaluation (REGISTRATION-TIER-A-CANDIDATES.md, Amendment 3), Mac side.

A1 (dev): B0 evidence rebuilt from the cached development encoder outputs (fpnet-predictions.npz, hash-pinned) exactly
as verify_development.py does, scored by each query's held-out fold head (primary) and the deployed five-head
ensemble (descriptive), once with the deployed candidate rule on casmi26-v2-pool ("base") and once with tier_a_rule on
pool-A ("A"). Controls: C3 the base arm reproduces every archived development candidate list (pids and identities);
C4 every base identity is present in the A list. Gate: MRR_A >= MRR_base - 0.015 (held-out head).
A2 (np, after the Windows encoder export): the same two arms on the 250 Enveda queries from the exported z/e; control
C5 the base arm reproduces the Tier 0 lists and the five-head np_b0 scores.
"""
import csv
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
B0DIR = Path.home() / "casmi26-data/workspace/gigi/research/casmi_submission_readiness_20261207/baseline-v1"
TA = Path.home() / "casmi26-data/tierA"
sys.path.insert(0, str(B0DIR))
sys.path.insert(0, str(HERE))
STATE = None


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def init_worker(paths, pool_dir, zpath, nbits, arm):
    global STATE
    import pandas as pd
    import inference_adapter as IA
    import verify_development as V
    from runtime_assets import import_helpers
    chem, fpnet, spectra, frag = import_helpers(paths, B0DIR / "local-work" / f"ta-{os.getpid()}")
    helpers = IA.Helpers(chem, fpnet, spectra, frag)
    pool = pd.read_parquet(Path(pool_dir) / "pool_meta.parquet")
    assets = IA.CandidateAssets(pool, np.load(Path(pool_dir) / "pool_fp.npy", mmap_mode="r"),
                                np.load(Path(pool_dir) / "pool_frag_mass.npy", mmap_mode="r"),
                                np.load(Path(pool_dir) / "pool_frag_off.npy", mmap_mode="r"), nbits)
    if arm == "A":
        import tier_a_rule as R
        IA.mass_candidates = R.make_rule(pool.src.to_numpy())
    with np.load(zpath) as saved:
        z, e = saved["z"], saved["e"]
    STATE = (helpers, assets, z, e, IA)


def compute(group):
    helpers, assets, z, e, IA = STATE
    try:
        ev = IA.build_evidence(group, z, e, assets, helpers)
    except IA.NoCandidatesError:
        return group.molecule_id, None
    return group.molecule_id, (list(ev.identities), ev.pids.tolist(), ev.base8, ev.baseline)


def rr25(order_ids, truth):
    if truth not in order_ids:
        return 0.0
    r = order_ids.index(truth)
    return 1.0 / (r + 1) if r < 25 else 0.0


def a1(workers=8):
    import pandas as pd
    import verify_development as V
    from inference_adapter import Helpers, prepare_views
    from runtime_assets import load_manifest, verify_assets, import_helpers
    from baseline_head import load_package, score_head, score_ensemble, stable_order
    man_a = json.loads((TA / "MANIFEST-A.json").read_text())
    for f, h in man_a["files"].items():
        assert sha(TA / "pool-A" / f) == h, f"pool-A {f} differs from MANIFEST-A"
    # verify_development.py hard-codes the Windows paths; the Mac holds the same files under the same pins.
    CACHE = Path.home() / "casmi26-data/workspace/cache"
    WORK = Path.home() / "casmi26-data/workspace/casmi"
    if os.name == "nt":
        CACHE, WORK = V.CACHE, V.WORK
    SPECTRA = Path(os.environ.get("TIER_A_DEV_SPECTRA", CACHE / "pilot-v1/spectra.parquet"))
    original, opened = CACHE / "pilot-v1", CACHE / "bits-v1/development"
    manifest = load_manifest(B0DIR / "asset-manifest.json", V.MANIFEST_HASH)
    paths = verify_assets(manifest, dict(pool=CACHE / "baseline/assets/casmi26-v2-pool",
                                         models=CACHE / "baseline/assets/casmi26-v3-models", folds=CACHE / "baseline/fold-safe"))
    with (WORK / "evidence/bit-holdout/reservation.csv").open(newline="", encoding="utf-8") as h:
        reserved = {row["official_key"] for row in csv.DictReader(h)}
    fa = V.read(WORK / "evidence/fold-holdout/feature-build.json")
    pa = V.read(WORK / "evidence/fold-holdout/peak-overlap-audit.json")
    sm = V.read(opened / "manifest.json")
    inputs = {"groups": (original / "groups.json", fa["groups_sha256"]),
              "spectra": (SPECTRA, pa["spectra_sha256"]),
              "encoder_cache": (original / "fpnet-predictions.npz", sm["source_logits_sha256"])}
    for name, (p, h) in inputs.items():
        assert sha(p) == h, f"opened input hash changed: {name}"
    groups = V.read(inputs["groups"][0])
    keys = [g["key"] for g in groups]
    assert len(keys) == 1280 and not reserved.intersection(keys)
    chem, fpnet, sp, frag = import_helpers(paths, B0DIR / "local-work/ta-main")
    helpers = Helpers(chem, fpnet, sp, frag)
    plan = prepare_views(V.measured_records(pd.read_parquet(inputs["spectra"][0]), keys), helpers)
    assert len(plan.items) == 9798
    by_mid = {g.molecule_id: g for g in plan.groups}
    package = load_package(B0DIR / "assets/baseline_heads.json", V.read(B0DIR / "head-assets.json")["assets"]["baseline_heads.json"])
    fold_for = {}
    for fold in range(5):
        for i in V.read(WORK / f"evidence/ranking-development-v2/fold-{fold}.json")["outer_stage"]["external_ids"]:
            fold_for[i] = fold
    nbits = manifest["encoder"]["output_bits"]
    arms = {"base": str(CACHE / "baseline/assets/casmi26-v2-pool"), "A": str(TA / "pool-A")}
    res = {}
    for arm, pool_dir in arms.items():
        todo = [g for g in plan.groups]
        with ProcessPoolExecutor(max_workers=workers, initializer=init_worker,
                                 initargs=(paths, pool_dir, str(inputs["encoder_cache"][0]), nbits, arm)) as ex:
            res[arm] = dict(ex.map(compute, todo, chunksize=4))
        print(f"[{arm}] evidence built for {len(res[arm])} groups", flush=True)
    rows, c3_bad, c4_bad, n_new = [], 0, 0, []
    for i in range(1280):
        mid = f"dev-{i:04d}"
        truth = keys[i]
        out = dict(i=i)
        for arm in ("base", "A"):
            ev = res[arm].get(mid)
            if ev is None:
                out[arm] = dict(held=0.0, ens=0.0, n=0)
                continue
            ids, pids, b8, bl = ev
            held = score_head(package["heads"][fold_for[i]], b8, bl)
            ens = score_ensemble(package, b8, bl)
            out[arm] = dict(held=rr25([ids[k] for k in stable_order(held, ids)], truth),
                            ens=rr25([ids[k] for k in stable_order(ens, ids)], truth), n=len(ids), ids=ids, pids=pids)
        b, a = out["base"], out["A"]
        if b["n"] and (b["pids"] != groups[i]["pids"] or b["ids"] != groups[i]["candidates"]):
            c3_bad += 1
        if b["n"] and not set(b["ids"]) <= set(a.get("ids", [])):
            c4_bad += 1
        n_new.append(a["n"] - b["n"])
        rows.append(dict(held_base=b["held"], held_A=a["held"], ens_base=b["ens"], ens_A=a["ens"]))
    d = np.array([r["held_A"] - r["held_base"] for r in rows])
    rng = np.random.default_rng(20261210)
    bs = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(10000)])
    mb, ma = float(np.mean([r["held_base"] for r in rows])), float(np.mean([r["held_A"] for r in rows]))
    out = dict(queries=1280, C3_base_lists_reproduced=1280 - c3_bad, C4_base_ids_in_A=1280 - c4_bad,
               mrr_heldout=dict(base=mb, A=ma, diff=ma - mb, ci95=[float(np.quantile(bs, .025)), float(np.quantile(bs, .975))],
                                improved=int((d > 0).sum()), worsened=int((d < 0).sum())),
               mrr_ensemble_descriptive=dict(base=float(np.mean([r["ens_base"] for r in rows])),
                                             A=float(np.mean([r["ens_A"] for r in rows]))),
               added_candidates=dict(median=float(np.median(n_new)), max=int(max(n_new))),
               gate="A1 passes iff MRR_A >= MRR_base - 0.015 (held-out head)",
               pool_A_manifest_sha256=sha(TA / "MANIFEST-A.json"))
    out["A1"] = "pass" if ma >= mb - 0.015 and c3_bad == 0 and c4_bad == 0 else "fail"
    (HERE / "tier-a-a1.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


def a2(npz_path, workers=8):
    """A2 dilution on the 250 Enveda queries from the Windows encoder export (Amendment 3). All five heads are
    held-out for these queries (np fold), so the deployed ensemble is the score. C5: the base arm reproduces the
    Tier 0 lists exactly and the np_b0 ensemble scores (order exactly; values to 1e-3, GPU bf16 reruns)."""
    import pandas as pd
    import verify_development as V
    from inference_adapter import Helpers, prepare_views
    from runtime_assets import load_manifest, verify_assets, import_helpers
    from baseline_head import load_package, score_ensemble, stable_order
    T0 = Path.home() / "casmi26-data/tier0"
    man0 = json.loads((T0 / "MANIFEST.json").read_text())
    assert sha(T0 / "np_rows.parquet") == man0["np_rows_sha256"]
    z = np.load(npz_path)
    assert str(z["np_rows_sha256"]) == man0["np_rows_sha256"], "encoder export was not made from these rows"
    CACHE = Path.home() / "casmi26-data/workspace/cache"
    manifest = load_manifest(B0DIR / "asset-manifest.json", V.MANIFEST_HASH)
    paths = verify_assets(manifest, dict(pool=CACHE / "baseline/assets/casmi26-v2-pool",
                                         models=CACHE / "baseline/assets/casmi26-v3-models", folds=CACHE / "baseline/fold-safe"))
    helpers = Helpers(*import_helpers(paths, B0DIR / "local-work/ta2-main"))
    frame = pd.read_parquet(T0 / "np_rows.parquet")
    frame["row_id"] = frame["row_id"].astype("int64")
    plan = prepare_views(frame, helpers)
    lay = [(str(m), int(s), int(a), int(b)) for m, s, a, b in zip(z["molecule_id"], z["start"], z["singles"], z["merges"])]
    assert lay == [(g.molecule_id, g.start, g.singles, g.merges) for g in plan.groups], "view plan differs from the export"
    assert len(plan.items) == len(z["z"])
    lists = json.loads((T0 / "np_lists.json").read_text())
    b0 = np.load(T0 / "np_b0.npz")
    package = load_package(B0DIR / "assets/baseline_heads.json", V.read(B0DIR / "head-assets.json")["assets"]["baseline_heads.json"])
    nbits = manifest["encoder"]["output_bits"]
    res = {}
    for arm, pool_dir in {"base": str(CACHE / "baseline/assets/casmi26-v2-pool"), "A": str(TA / "pool-A")}.items():
        with ProcessPoolExecutor(max_workers=workers, initializer=init_worker,
                                 initargs=(paths, pool_dir, str(npz_path), nbits, arm)) as ex:
            res[arm] = dict(ex.map(compute, plan.groups, chunksize=2))
    off = b0["offsets"]
    rr = {"base": [], "A": []}
    c5_lists = c5_order = 0
    c5_maxdiff = 0.0
    for q, (mid, L) in enumerate(lists.items()):
        for arm in ("base", "A"):
            ids, pids, b8, bl = res[arm][mid]
            s = score_ensemble(package, b8, bl)
            if arm == "base":
                c5_lists += ids == L["identities"] and pids == L["pids"]
                ref = b0["b0"][off[q]:off[q + 1]]
                c5_maxdiff = max(c5_maxdiff, float(np.max(np.abs(np.asarray(s) - ref))))
                c5_order += stable_order(s, ids) == stable_order(ref, L["identities"])
            rr[arm].append(rr25([ids[k] for k in stable_order(s, ids)], L["truth"]))
    d = np.array(rr["A"]) - np.array(rr["base"])
    rng = np.random.default_rng(20261210)
    bs = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(10000)])
    out = dict(queries=len(lists), C5_lists_reproduced=c5_lists, C5_order_reproduced=c5_order,
               C5_max_score_diff=c5_maxdiff, mrr=dict(base=float(np.mean(rr["base"])), A=float(np.mean(rr["A"]))),
               diff=float(d.mean()), ci95=[float(np.quantile(bs, .025)), float(np.quantile(bs, .975))],
               improved=int((d > 0).sum()), worsened=int((d < 0).sum()), encoder_export_sha256=sha(npz_path))
    (HERE / "tier-a-a2-dilution.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    a2(sys.argv[2]) if sys.argv[1] == "a2" else a1()
