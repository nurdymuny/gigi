"""Tier 0, Windows side (REGISTRATION-TIER0-NP-PROXY.md): B0 exactly as deployed on the Enveda NP proxy rows.

Inputs (from the Mac package, hash-checked against MANIFEST.json): np_rows.parquet (the exact measured rows, opaque
molecule_id np-000..np-249, plus source row_id) and np_lists.json (the Mac's candidate lists).
Runs B0's own prepare_views / build_evidence / five-head score_ensemble, asserts that every candidate list equals the
Mac's identity by identity, and writes np_b0.npz (molecule_ids, identities, b0, offsets) in np_lists.json order.

usage: python tier0_b0_windows.py PACKAGE_DIR ASSET_MANIFEST MANIFEST_SHA HEAD_PATH HEAD_SHA ROOTS_JSON [cpu|cuda]
(the same manifest, head and dataset roots as run_baseline.py; ROOTS_JSON maps manifest dataset keys to local paths)
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    pkg, man_path, man_sha, head, head_sha, roots_json = sys.argv[1:7]
    device = sys.argv[7] if len(sys.argv) > 7 else "cpu"
    pkg = Path(pkg)
    M = json.loads((pkg / "MANIFEST.json").read_text())
    assert sha(pkg / "np_rows.parquet") == M["np_rows_sha256"], "np_rows.parquet differs from the Mac's"
    assert sha(pkg / "np_lists.json") == M["np_lists_sha256"], "np_lists.json differs from the Mac's"
    import pandas as pd
    from runtime_assets import load_manifest, verify_assets, import_helpers
    from inference_adapter import Helpers, CandidateAssets, FPNetEncoder, prepare_views, build_evidence
    from baseline_head import load_package, score_ensemble
    manifest = load_manifest(man_path, man_sha)
    paths = verify_assets(manifest, {k: Path(v) for k, v in json.loads(Path(roots_json).read_text()).items()})
    package = load_package(head, head_sha)
    helpers = Helpers(*import_helpers(paths, pkg / "verified-code"))
    encoder = FPNetEncoder(paths["checkpoint"], manifest["assets"]["checkpoint"]["sha256"], helpers, device=device,
                           batch_size=manifest["encoder"]["batch_size"])
    pool = pd.read_parquet(paths["pool_meta"], columns=["smiles", "mass", "formula"])
    assets = CandidateAssets(pool, np.load(paths["pool_fp"], mmap_mode="r", allow_pickle=False),
                             np.load(paths["pool_frag_mass"], mmap_mode="r", allow_pickle=False),
                             np.load(paths["pool_frag_off"], mmap_mode="r", allow_pickle=False), encoder.nbits)
    frame = pd.read_parquet(pkg / "np_rows.parquet")
    frame["row_id"] = frame["row_id"].astype("int64")
    plan = prepare_views(frame, helpers)
    z, e = encoder.infer(plan.items)
    lists = json.loads((pkg / "np_lists.json").read_text())
    got = {}
    for group in plan.groups:
        ev = build_evidence(group, z, e, assets, helpers)
        got[group.molecule_id] = (list(ev.identities), [int(p) for p in ev.pids],
                                  np.asarray(score_ensemble(package, ev.base8, ev.baseline), float))
    bad = [m for m in lists if got[m][0] != lists[m]["identities"] or got[m][1] != lists[m]["pids"]]
    assert not bad, f"candidate lists differ from the Mac's for {len(bad)} queries, e.g. {bad[:3]}"
    np.savez_compressed(pkg / "np_b0.npz", molecule_ids=np.array(list(lists)),
                        identities=np.concatenate([got[m][0] for m in lists]),
                        b0=np.concatenate([got[m][2] for m in lists]),
                        offsets=np.r_[0, np.cumsum([len(lists[m]["pids"]) for m in lists])])
    print(json.dumps(dict(queries=len(lists), lists_identical=True, np_b0_sha256=sha(pkg / "np_b0.npz")), indent=1))


if __name__ == "__main__":
    main()
