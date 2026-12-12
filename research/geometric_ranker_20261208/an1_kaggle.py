"""AN1 analog channel for the Kaggle probe (REGISTRATION-ANALOG-AN1.md; results ANALOG-AN1-RESULTS.md).

B0's frozen inference (run_baseline.run, unchanged code paths) plus, per query: one-step analogs of the top-5
predicted-logit library parents per operation (library = pool src 1 minus the np fold, embedded), seven fixed SMARTS,
products standardised, de-duplicated against the B0 list, mass-checked at 10 ppm, at most 50 in the registered order
(parent score, then operation, then site); B0's five-head ensemble ranks base U products through a per-query mini pool.
`rank_group` is the shared per-query step; the Mac parity control runs it on the Tier 0 queries.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

from an1_core import Channel


def run_an1(input_path, asset_manifest_path, asset_manifest_sha, head_path, head_sha, roots, working, np_keys_path,
            device="cuda"):
    """B0's run() with the analog step inserted per query (same verification, encoder, evidence and contract)."""
    import pandas as pd
    import rdkit
    import torch
    from runtime_assets import load_manifest, verify_assets, import_helpers, sha256
    from inference_adapter import (Helpers, CandidateAssets, FPNetEncoder, prepare_views, build_evidence,
                                   canonical_identity, NoCandidatesError)
    from baseline_head import load_package
    from run_baseline import read_measurements
    from submission_contract import write_submission
    t0 = time.perf_counter()
    working = Path(working)
    working.mkdir(parents=True, exist_ok=True)
    if (working / 'submission.csv').exists() or (working / 'inference-audit.json').exists():
        raise ValueError('refusing to overwrite inference outputs')
    manifest = load_manifest(asset_manifest_path, asset_manifest_sha)
    if rdkit.__version__ != manifest["rdkit_version"]:
        raise ValueError("official RDKit version mismatch before inference")
    paths = verify_assets(manifest, roots)
    package = load_package(head_path, head_sha)
    helpers = Helpers(*import_helpers(paths, working / "verified-code"))
    bits = np.load(paths["pool_bits"], allow_pickle=False)
    if not np.array_equal(bits, np.load(paths["fold_bits"], allow_pickle=False)):
        raise ValueError("candidate/encoder bit ordering mismatch")
    encoder = FPNetEncoder(paths["checkpoint"], manifest["assets"]["checkpoint"]["sha256"], helpers, device=device,
                           batch_size=manifest["encoder"]["batch_size"])
    pool = pd.read_parquet(paths["pool_meta"], columns=["smiles", "mass", "formula", "src", "key"])
    fp = np.load(paths["pool_fp"], mmap_mode="r", allow_pickle=False)
    fm = np.load(paths["pool_frag_mass"], mmap_mode="r", allow_pickle=False)
    fo = np.load(paths["pool_frag_off"], mmap_mode="r", allow_pickle=False)
    assets = CandidateAssets(pool[["smiles", "mass", "formula"]], fp, fm, fo, encoder.nbits)
    np_keys = json.loads(Path(np_keys_path).read_text())
    assert len(np_keys) == 265
    ch = Channel(pool, fp, fm, fo, bits, np_keys, helpers, package, encoder.nbits)
    frame = read_measurements(Path(input_path))
    plan = prepare_views(frame, helpers)
    z, e = encoder.infer(plan.items)
    predictions, nprod = [], []
    for i, group in enumerate(plan.groups):
        ev = build_evidence(group, z, e, assets, helpers)
        ids, smiles, n = ch.rank_group(group, z, e, ev.pids, list(ev.identities))
        predictions.append({"molecule_id": group.molecule_id, "smiles": ";".join(smiles[:25])})
        nprod.append(n)
        if (i + 1) % 25 == 0 or i + 1 == len(plan.groups):
            print(f"Ranked {i + 1}/{len(plan.groups)} molecules (analogs median {np.median(nprod):.0f})", flush=True)
    expected_ids = list(dict.fromkeys(frame["molecule_id"]))
    write_submission(working / "submission.csv", predictions, expected_ids, canonical_identity)
    receipt = dict(kind="b0_plus_an1_analogs", no_fitting=True, molecules=len(plan.groups), views=len(plan.items),
                   analogs_median=float(np.median(nprod)), analogs_total=int(sum(nprod)),
                   submission_sha256=sha256(working / "submission.csv"), device=device,
                   encoder_autocast_dtype=str(encoder.dtype), seconds=time.perf_counter() - t0)
    (working / "inference-audit.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2), flush=True)
    return receipt
