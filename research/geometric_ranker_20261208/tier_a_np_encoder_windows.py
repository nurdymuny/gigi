"""Tier A, Windows side (Amendment 3): export the frozen encoder outputs for the 250 Tier 0 Enveda queries, so the Mac
can build B0 evidence against both catalogs. No candidates, scores or labels are produced here.

usage: python tier_a_np_encoder_windows.py PACKAGE_DIR ASSET_MANIFEST MANIFEST_SHA ROOTS_JSON [cuda|cpu]
PACKAGE_DIR is the unzipped tier0-np-proxy-2026-12-10.zip (hash-checked against its MANIFEST.json).
Writes PACKAGE_DIR/np_encoder.npz: z (views x bits, float32), e (views x 10, float32), and the view plan
(molecule_id, start, singles, merges per group, in plan order), plus prints its SHA-256.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    pkg, man_path, man_sha, roots_json = sys.argv[1:5]
    device = sys.argv[5] if len(sys.argv) > 5 else "cuda"
    pkg = Path(pkg)
    M = json.loads((pkg / "MANIFEST.json").read_text())
    assert sha(pkg / "np_rows.parquet") == M["np_rows_sha256"], "np_rows.parquet differs from the Mac's"
    import pandas as pd
    from runtime_assets import load_manifest, verify_assets, import_helpers
    from inference_adapter import Helpers, FPNetEncoder, prepare_views
    manifest = load_manifest(man_path, man_sha)
    paths = verify_assets(manifest, {k: Path(v) for k, v in json.loads(Path(roots_json).read_text()).items()})
    helpers = Helpers(*import_helpers(paths, pkg / "verified-code"))
    encoder = FPNetEncoder(paths["checkpoint"], manifest["assets"]["checkpoint"]["sha256"], helpers, device=device,
                           batch_size=manifest["encoder"]["batch_size"])
    frame = pd.read_parquet(pkg / "np_rows.parquet")
    frame["row_id"] = frame["row_id"].astype("int64")
    plan = prepare_views(frame, helpers)
    z, e = encoder.infer(plan.items)
    out = pkg / "np_encoder.npz"
    np.savez_compressed(out, z=np.asarray(z, np.float32), e=np.asarray(e, np.float32),
                        molecule_id=np.array([g.molecule_id for g in plan.groups]),
                        start=np.array([g.start for g in plan.groups]), singles=np.array([g.singles for g in plan.groups]),
                        merges=np.array([g.merges for g in plan.groups]), np_rows_sha256=np.array(M["np_rows_sha256"]),
                        device=np.array(device), dtype=np.array(str(getattr(encoder, "dtype", "unknown"))))
    print(json.dumps(dict(groups=len(plan.groups), views=int(len(z)), np_encoder_sha256=sha(out)), indent=1))


if __name__ == "__main__":
    main()
