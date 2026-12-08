"""Local timing on runtime_preflight.synthetic_records only; no real spectra.

Masked padding to 160 peak slots stresses the published model's maximum token
length without adding observations. This is a timing diagnostic, not an
inference-policy change or a prediction-quality comparison.
"""
import json
import os
import platform
import statistics
import time
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch

from inference_adapter import Helpers, FPNetEncoder, prepare_views
from runtime_assets import verify_assets, import_helpers, sha256
from runtime_preflight import synthetic_records

ROOT = Path(__file__).resolve().parent


def timed(encoder, items):
    start = time.perf_counter()
    z, e = encoder.infer(items)
    return time.perf_counter() - start, z, e


def main():
    manifest_path = ROOT / "asset-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    cache = Path(os.environ["LOCALAPPDATA"]) / "DavisGeometric/voracity-casmi26/baseline"
    roots = {"models": cache / "assets/casmi26-v3-models", "folds": cache / "fold-safe"}
    names = ("checkpoint", "code_chem", "code_fpnet", "code_spectra", "code_frag")
    subset = {"assets": {name: manifest["assets"][name] for name in names}}
    start = time.perf_counter()
    verified = verify_assets(subset, roots)
    helpers = Helpers(*import_helpers(verified, ROOT / "cpu-canary-work"))
    plan = prepare_views(synthetic_records(), helpers)
    encoder = FPNetEncoder(verified["checkpoint"], manifest["assets"]["checkpoint"]["sha256"],
                           helpers, device="cpu", batch_size=16, threads=4)
    load_seconds = time.perf_counter() - start
    cold_seconds, original_z, original_e = timed(encoder, plan.items)
    print(f"CPU loaded in {load_seconds:.3f}s; first {len(plan.items)} views in {cold_seconds:.3f}s", flush=True)
    items = plan.items * 16
    cases = {}
    for label, padded in (("original_5_peak_canary", False), ("masked_160_peak_slots", True)):
        if padded:
            original_collate = helpers.fpnet.collate

            def padded_collate(batch, device):
                tensors = list(original_collate(batch, device))
                padding = 160 - tensors[0].shape[1]
                if padding < 0:
                    raise ValueError("canary unexpectedly exceeds 160 peaks")
                tensors[0] = torch.nn.functional.pad(tensors[0], (0, padding), value=0.)
                tensors[1] = torch.nn.functional.pad(tensors[1], (0, padding), value=0.)
                tensors[2] = torch.nn.functional.pad(tensors[2], (0, padding), value=True)
                return tuple(tensors)

            copied = SimpleNamespace(**vars(helpers.fpnet))
            copied.collate = padded_collate
            encoder.helpers = replace(helpers, fpnet=copied)
        else:
            encoder.helpers = helpers
        seconds = []
        for repeat in range(2):
            duration, z, e = timed(encoder, items)
            seconds.append(duration)
            print(f"CPU {label} repeat {repeat + 1}: {len(items)} views in {duration:.3f}s", flush=True)
        single_seconds, check_z, check_e = timed(encoder, plan.items)
        delta_z = float(np.max(np.abs(check_z.astype(float) - original_z.astype(float))))
        delta_e = float(np.max(np.abs(check_e.astype(float) - original_e.astype(float))))
        cases[label] = {
            "views_per_run": len(items), "repeats_seconds": seconds,
            "median_seconds": statistics.median(seconds),
            "per_view_seconds": statistics.median(seconds) / len(items),
            "linear_encoder_only_estimate_2000_views_seconds": statistics.median(seconds) / len(items) * 2000,
            "single_canary_seconds": single_seconds,
            "max_abs_logit_difference_from_original_unpadded_canary": delta_z,
            "max_abs_element_difference_from_original_unpadded_canary": delta_e,
            "finite_logits_and_elements": bool(np.isfinite(z).all() and np.isfinite(e).all()),
            "padding_preserves_canary_at_1e_5": bool(np.allclose(check_z, original_z, rtol=1e-5, atol=1e-5)
                                                    and np.allclose(check_e, original_e, rtol=1e-5, atol=1e-5)),
        }
    encoder.helpers = helpers
    gpu = None
    if torch.cuda.is_available():
        gpu_encoder = FPNetEncoder(verified["checkpoint"], manifest["assets"]["checkpoint"]["sha256"],
                                   helpers, device="cuda", batch_size=16, threads=4)
        gpu_cold, gpu_z, gpu_e = timed(gpu_encoder, plan.items)
        gpu_warm, _, _ = timed(gpu_encoder, items)
        gpu = {"name": torch.cuda.get_device_name(), "autocast_dtype": str(gpu_encoder.dtype),
               "cold_canary_seconds": gpu_cold, "warm_views": len(items), "warm_seconds": gpu_warm,
               "finite_logits_and_elements": bool(np.isfinite(gpu_z).all() and np.isfinite(gpu_e).all()),
               "max_abs_logit_difference_from_cpu": float(np.max(np.abs(gpu_z.astype(float) - original_z.astype(float)))),
               "max_abs_element_difference_from_cpu": float(np.max(np.abs(gpu_e.astype(float) - original_e.astype(float))))}
    result = {
        "kind": "local_synthetic_cpu_feasibility_timing", "competition_spectra_read": False,
        "fresh_holdout_read": False, "candidate_assets_read": False, "production_policy_changed": False,
        "fixture_source": "runtime_preflight.synthetic_records", "prepared_views": len(plan.items),
        "original_peak_counts": [len(item["mz"]) for item in plan.items],
        "asset_manifest_sha256": sha256(manifest_path), "checkpoint_sha256": manifest["assets"]["checkpoint"]["sha256"],
        "load_verify_seconds": load_seconds, "cold_cpu_canary_seconds": cold_seconds, "cpu_cases": cases,
        "gpu_canary": gpu,
        "environment": {"python": platform.python_version(), "platform": platform.platform(),
                        "torch": torch.__version__, "numpy": np.__version__, "cpu_threads": torch.get_num_threads(),
                        "logical_cpu_count": os.cpu_count(), "processor": platform.processor()},
        "caveats": [
            "Four parallel CPU workers were active for the independent development parity run; timings are contended.",
            "The masked-slot case keeps the same five observed peaks and pads to 160 slots; it is not a new chemistry fixture.",
            "Linear 2000-view estimates cover encoder inference only, excluding candidates, canonicalization, fragment features and setup.",
            "Local Windows CPU/GPU timing does not establish Kaggle CPU throughput or nine-hour completion.",
            "No molecule ranking, quality selection or production fallback decision was made."
        ]
    }
    (ROOT / "cpu-canary-timing.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
