"""Kaggle runner: B0 exactly as submitted (59522055), then M5 on the same candidates; writes submission.csv for the
chosen variant and every variant's CSV for audit.

Variants:
- b0:   B0's ranking (reproduces the submitted notebook's output);
- m5:   ascending M5 distance; molecules with no usable [M+H]+/[M-H]- spectrum fall back to B0's order;
- fuse: the mean of the B0 and M5 within-molecule percentiles (weight 0.5 each); B0 alone where M5 is undefined.
- gn:   the registered G+N decision fusion (REGISTRATION-GN-FUSION.md; gn_fusion.order) with frozen temperatures and
        weight read from gn-fusion-params.json in the bundle; B0 alone where M5 is undefined.
The variant is chosen before the run (VARIANT). Nothing here is fitted at inference time.
"""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

import numpy as np


def fuse_orders(b0_order, m5_order):
    """Mean ordinal percentiles, computed as integer rank sums; ties use B0.

    Both inputs are complete, already tie-resolved permutations. Re-sorting raw
    M5 distances here would reintroduce the numerical instability removed by rank.
    """
    b0_order, m5_order = np.asarray(b0_order), np.asarray(m5_order)
    n = len(b0_order)
    positions = np.arange(n)
    if not np.array_equal(np.sort(b0_order), positions) or not np.array_equal(np.sort(m5_order), positions):
        raise ValueError('two complete aligned rank permutations required')
    rb, rm = np.empty(n, dtype=int), np.empty(n, dtype=int)
    rb[b0_order], rm[m5_order] = positions, positions
    return np.lexsort((rb, rb + rm))


def run(input_path, manifest_path, manifest_sha, head_path, head_sha, roots, working, bundle, variant,
        device="cpu", workers=4, gn_params=None):
    import pandas as pd
    from runtime_assets import load_manifest, verify_assets, import_helpers
    from inference_adapter import Helpers, CandidateAssets, FPNetEncoder, prepare_views, build_evidence, canonical_identity
    from baseline_head import load_package, score_ensemble, stable_order
    from submission_contract import write_submission
    from run_baseline import read_measurements
    import m5_submission as M

    assert variant in ("b0", "m5", "fuse", "gn")
    if variant == "gn" or gn_params is not None:
        import gn_fusion as GF
        assert gn_params is not None and gn_params.get("policy") == GF.POLICY, "frozen G+N parameters required"
        T_G, T_N, w_G = float(gn_params["T_G"]), float(gn_params["T_N"]), float(gn_params["w_G"])
        assert T_G > 0 and T_N > 0 and 0.0 <= w_G <= 1.0
    t0 = time.perf_counter()
    working = Path(working); working.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest(manifest_path, manifest_sha)
    paths = verify_assets(manifest, roots)
    package = load_package(head_path, head_sha)
    helpers = Helpers(*import_helpers(paths, working / "verified-code"))
    encoder = FPNetEncoder(paths["checkpoint"], manifest["assets"]["checkpoint"]["sha256"], helpers, device=device,
                           batch_size=manifest["encoder"]["batch_size"])
    pool = pd.read_parquet(paths["pool_meta"], columns=["smiles", "mass", "formula"])
    assets = CandidateAssets(pool, np.load(paths["pool_fp"], mmap_mode="r", allow_pickle=False),
                             np.load(paths["pool_frag_mass"], mmap_mode="r", allow_pickle=False),
                             np.load(paths["pool_frag_off"], mmap_mode="r", allow_pickle=False), encoder.nbits)
    frame = read_measurements(input_path)
    plan = prepare_views(frame, helpers)
    z, e = encoder.infer(plan.items)
    t_b0 = time.perf_counter()

    # B0, unchanged; keep what M5 needs.
    keep = {}
    for group in plan.groups:
        ev = build_evidence(group, z, e, assets, helpers)
        keep[group.molecule_id] = dict(pids=[int(p) for p in ev.pids], identities=list(ev.identities),
                                       b0=np.asarray(score_ensemble(package, ev.base8, ev.baseline), float),
                                       rows=[dict(r) for r in group.rows])
    # M5 on the same candidates, through the confirmed code.
    M.setup(Path(paths["pool_meta"]).parent, Path(paths["code_chem"]).parent, Path(bundle) / "workbench", working)
    records = {mid: dict(pids=k["pids"], spectra=M.spectra_for(k["rows"])) for mid, k in keep.items()}
    m5 = M.score_all(records, workers=workers)
    t_m5 = time.perf_counter()

    variants = ("b0", "m5", "fuse") + (("gn",) if gn_params is not None else ())
    preds = {v: [] for v in variants}
    fallback = 0
    for mid, k in keep.items():
        b0 = k["b0"]
        o_b0 = np.asarray(stable_order(b0, k["identities"]))
        S = m5[mid][0]
        o_m5, used_fb = M.rank(S, b0, identities=k["identities"])
        fallback += used_fb
        if used_fb:
            o_fu = o_b0
        else:
            o_fu = fuse_orders(o_b0, o_m5)
        orders = [("b0", o_b0), ("m5", o_m5), ("fuse", o_fu)]
        if gn_params is not None:
            o_gn, _ = GF.order(None if used_fb else S[:, 1], b0, k["identities"], T_G, T_N, w_G)
            orders.append(("gn", o_gn))
        for v, o in orders:
            preds[v].append({"molecule_id": mid, "smiles": ";".join(str(pool.iloc[k["pids"][j]].smiles) for j in list(o)[:25])})
    expected = list(dict.fromkeys(frame["molecule_id"]))
    for v in preds:
        audit_dir = working / "audit" / v
        audit_dir.mkdir(parents=True, exist_ok=True)
        write_submission(audit_dir / "submission.csv", preds[v], expected, canonical_identity)
        # Preserve convenient audit aliases, but only copy bytes validated by the strict writer.
        shutil.copyfile(audit_dir / "submission.csv", working / f"submission-{v}.csv")
    write_submission(working / "submission.csv", preds[variant], expected, canonical_identity)
    # Explicit candidate bindings and unrounded scores make cross-platform
    # numerical audits possible. Contains predictions, no query answer labels.
    np.savez_compressed(working / "m5-score-audit.npz",
                        molecule_ids=np.asarray(list(keep)),
                        offsets=np.r_[0, np.cumsum([len(k['pids']) for k in keep.values()])],
                        pids=np.concatenate([k['pids'] for k in keep.values()]),
                        identities=np.concatenate([k['identities'] for k in keep.values()]),
                        b0=np.concatenate([k['b0'] for k in keep.values()]),
                        distances=np.concatenate([m5[mid][0] for mid in keep]))
    receipt = dict(variant=variant, molecules=len(keep), m5_fallback_to_b0=int(fallback),
                   gn_params=gn_params,
                   tie_policy=M.TIE_POLICY, distance_decimals=M.DISTANCE_DECIMALS,
                   candidate_entries=int(sum(len(k["pids"]) for k in keep.values())),
                   seconds=dict(b0=t_b0 - t0, m5=t_m5 - t_b0, total=time.perf_counter() - t0))
    (working / "m5-audit.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2), flush=True)
    return receipt
