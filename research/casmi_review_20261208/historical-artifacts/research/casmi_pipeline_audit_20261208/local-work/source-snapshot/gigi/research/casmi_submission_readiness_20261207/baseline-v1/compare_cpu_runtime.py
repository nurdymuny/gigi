"""Compare the fixed synthetic CPU canary across local Windows and Kaggle Linux.

Tolerances were declared before inspecting the saved remote arrays. No actual
competition spectrum, private holdout, model fitting or ranking selection is
part of this comparison. A synthetic canary is not whole-dataset parity.
"""
import json
import os
import platform
import time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import torch
import rdkit
import numba

from runtime_assets import load_manifest, verify_assets, import_helpers, sha256
from runtime_preflight import synthetic_records
from inference_adapter import Helpers, FPNetEncoder, prepare_views
from baseline_head import load_package, score_ensemble

ROOT = Path(__file__).resolve().parent
TOLERANCES = {
    "encoder_logits": {"rtol": 1e-4, "atol": 1e-4},
    "encoder_elements": {"rtol": 1e-4, "atol": 1e-4},
    "toy_head_scores": {"rtol": 1e-10, "atol": 1e-10},
    "synthetic_fragment_features": {"rtol": 1e-10, "atol": 1e-10},
}


def compare(local, remote, name):
    local, remote = np.asarray(local, float), np.asarray(remote, float)
    if local.shape != remote.shape:
        raise ValueError(f"{name}: shape mismatch {local.shape} vs {remote.shape}")
    if not np.isfinite(local).all() or not np.isfinite(remote).all():
        raise ValueError(f"{name}: nonfinite output")
    difference = local - remote
    tol = TOLERANCES[name]
    return dict(shape=list(local.shape), **tol,
                max_absolute_difference=float(np.max(np.abs(difference))),
                rms_difference=float(np.sqrt(np.mean(difference ** 2))),
                max_fraction_of_tolerance=float(np.max(np.abs(difference) / (tol["atol"] + tol["rtol"] * np.abs(remote)))),
                passed=bool(np.allclose(local, remote, **tol)))


def main():
    started = time.perf_counter()
    remote_dir = ROOT / "kaggle-output/preflight-v4"
    receipt_path = remote_dir / "runtime-preflight.json"
    canary_path = remote_dir / "synthetic-canary.npz"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    if receipt["kind"] != "synthetic_only_runtime_preflight" or receipt["competition_spectra_read"] is not False or receipt["submission_generated"] is not False:
        raise ValueError("remote receipt is not the required synthetic-only preflight")
    if receipt["environment"]["device"] != "cpu":
        raise ValueError("remote preflight was not CPU inference")
    if sha256(canary_path) != receipt["synthetic_canary_sha256"]:
        raise ValueError("downloaded remote canary hash differs from its receipt")
    manifest_path = ROOT / "asset-manifest.json"
    manifest = load_manifest(manifest_path, receipt["asset_manifest_sha256"])
    cache = Path(os.environ["LOCALAPPDATA"]) / "DavisGeometric/voracity-casmi26/baseline"
    roots = {"pool": cache / "assets/casmi26-v2-pool", "models": cache / "assets/casmi26-v3-models", "folds": cache / "fold-safe"}
    verified = verify_assets(manifest, roots)
    if len(verified) != 12:
        raise ValueError("expected twelve frozen public assets")
    heads_path = ROOT / "assets/baseline_heads.json"
    heads = load_package(heads_path, receipt["head_sha256"])
    helpers = Helpers(*import_helpers(verified, ROOT / "cpu-runtime-parity-work"))
    encoder = FPNetEncoder(verified["checkpoint"], manifest["assets"]["checkpoint"]["sha256"], helpers, device="cpu")
    fixture = synthetic_records()
    plan = prepare_views(fixture, helpers)
    local_z, local_e = encoder.infer(plan.items)
    local_output = ROOT / "cpu-runtime-local-canary.npz"
    np.savez_compressed(local_output, z=local_z, e=local_e)
    with np.load(canary_path, allow_pickle=False) as remote:
        if set(remote.files) != {"z", "e"}:
            raise ValueError("unexpected remote canary array fields")
        comparisons = {
            "encoder_logits": compare(local_z, remote["z"], "encoder_logits"),
            "encoder_elements": compare(local_e, remote["e"], "encoder_elements"),
        }
    base = np.arange(32, dtype=np.float64).reshape(4, 8) / 16 - 1
    offsets = np.array([-2., -1., 0., 1.])
    local_heads = score_ensemble(heads, base, offsets)
    comparisons["toy_head_scores"] = compare(local_heads, receipt["synthetic_head_scores"], "toy_head_scores")
    local_fragments = helpers.frag.frag_features(np.array([50., 80., 120.]),
        [(np.array([51.007276], dtype=np.float32), np.array([1.], dtype=np.float32), "[M+H]+")])
    comparisons["synthetic_fragment_features"] = compare(local_fragments, receipt["synthetic_fragment_features"], "synthetic_fragment_features")
    result = {
        "kind": "independent_local_vs_kaggle_cpu_synthetic_parity", "tolerances_declared_before_array_read": TOLERANCES,
        "passed": all(value["passed"] for value in comparisons.values()), "comparisons": comparisons,
        "local_environment": {"python": platform.python_version(), "platform": platform.platform(),
            "torch": torch.__version__, "numpy": np.__version__, "scipy": scipy.__version__,
            "pandas": pd.__version__, "numba": numba.__version__, "rdkit": rdkit.__version__,
            "device": "cpu", "autocast_dtype": str(encoder.dtype), "threads": torch.get_num_threads()},
        "remote_environment": receipt["environment"],
        "verified_public_assets": {name: {"sha256": manifest["assets"][name]["sha256"], "size": manifest["assets"][name]["size"]} for name in verified},
        "verified_public_asset_count": len(verified),
        "remote_asset_verification_evidence": "Remote successful preflight receipt matches this exact manifest; preflight executes verify_assets over all twelve entries before emitting the receipt. No per-asset remote log is emitted.",
        "input_hashes": {"asset_manifest": sha256(manifest_path), "heads": sha256(heads_path),
            "remote_receipt": sha256(receipt_path), "remote_canary": sha256(canary_path),
            "synthetic_fixture_json": __import__("hashlib").sha256(json.dumps(fixture, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
            "runtime_preflight_source": sha256(ROOT / "runtime_preflight.py"), "adapter_source": sha256(ROOT / "inference_adapter.py"),
            "head_scorer_source": sha256(ROOT / "baseline_head.py"), "comparison_source": sha256(Path(__file__))},
        "output_hashes": {"local_canary": sha256(local_output)}, "prepared_views": len(plan.items),
        "competition_spectra_read": False, "fresh_holdout_read": False, "ranking_quality_evaluated": False,
        "seconds": time.perf_counter() - started,
        "limitations": ["Only the fixed three-view synthetic canary and toy head/fragment cases were compared.",
                        "This is not full-dataset cross-platform parity or a nine-hour runtime guarantee.",
                        "Local Windows development PyTorch/CUDA package differs from the Kaggle Linux package; both computations here use CPU float32."]
    }
    (ROOT / "cpu-runtime-parity.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ["passed", "comparisons", "verified_public_asset_count", "seconds"]}, indent=2), flush=True)
    if not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
