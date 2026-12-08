"""Independently compare two runs on the pinned, public CASMI demonstration.

Reads only molecule_id from the official demonstration Parquet. Predictions
are validated, never scored against answers. The resulting JSON contains
aggregates and hashes, not predicted structures. This is runtime parity, not
candidate recall, ranking accuracy, leaderboard performance or holdout testing.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from submission_contract import validate_rows
from inference_adapter import canonical_identity
from runtime_assets import sha256

# Frozen before examining either run's output, from the archived intake receipt.
DEMO_SHA256 = "2fa29c4aa06e93b48e0cd6619fd2de3f4e956f0019d242141678b7287f2b43e0"
DEMO_MOLECULES = 400


def verify_emitted_package(remote_directory):
    """Check emitted bytes against both local files and nonexecuted readback AST."""
    readback = ROOT / "notebook-readback/inference-v5"
    verification_path = readback / "verification.json"
    verification = json.loads(verification_path.read_text(encoding="utf-8"))
    if (verification.get("source_and_mounts_exact") is not True or verification.get("version_requested") != 5
            or verification.get("private") is not True or verification.get("internet") is not False):
        raise ValueError("inference-v5 notebook readback verification is missing or incomplete")
    notebook_path = readback / "voracity-casmi-spectrum-relationships.ipynb"
    metadata_path = readback / "kernel-metadata.json"
    if sha256(notebook_path) != verification["remote_notebook_sha256"] or sha256(metadata_path) != verification["remote_metadata_sha256"]:
        raise ValueError("notebook readback files changed after verification")
    notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
    payloads, expected = None, None
    for cell in notebook["cells"]:
        if cell["cell_type"] != "code":
            continue
        for node in ast.parse("".join(cell["source"])).body:
            if not isinstance(node, ast.Assign) or len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
                continue
            name = node.targets[0].id
            if name == "EXPECTED":
                expected = ast.literal_eval(node.value)
            elif name == "FILES":
                if not (isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute)
                        and isinstance(node.value.func.value, ast.Name) and node.value.func.value.id == "json"
                        and node.value.func.attr == "loads" and len(node.value.args) == 1):
                    raise ValueError("unexpected readback file-payload expression")
                payloads = json.loads(ast.literal_eval(node.value.args[0]))
    if not isinstance(payloads, dict) or not isinstance(expected, dict):
        raise ValueError("readback notebook lacks literal file and hash payloads")
    sources = {name: ROOT / name for name in ["run_baseline.py", "inference_adapter.py", "baseline_head.py", "runtime_assets.py"]}
    sources.update({"submission_contract.py": ROOT.parent / "submission_contract.py",
                    "asset-manifest.json": ROOT / "asset-manifest.json",
                    "baseline_heads.json": ROOT / "assets/baseline_heads.json"})
    hashes = {}
    for name, local_path in sources.items():
        emitted = Path(remote_directory) / "baseline-package" / name
        digest = sha256(local_path)
        payload_digest = hashlib.sha256(payloads[name].encode("utf-8")).hexdigest()
        if digest != expected[name] or payload_digest != digest or sha256(emitted) != digest:
            raise ValueError(f"production source/package mismatch: {name}")
        hashes[name] = digest
    return {"all_seven_files_exact": True, "files_sha256": hashes,
            "notebook_version": 5, "readback_verification_sha256": sha256(verification_path),
            "readback_notebook_sha256": sha256(notebook_path), "readback_metadata_sha256": sha256(metadata_path)}


def read_predictions(path, expected_ids, canonicalizer):
    with Path(path).open("r", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["molecule_id", "smiles"]:
            raise ValueError("submission header must be exactly molecule_id,smiles")
        rows = validate_rows(list(reader), expected_ids, canonicalizer)
    return rows, {row["molecule_id"]: tuple(row["smiles"].split(";")) for row in rows}


def compare_predictions(local, remote, canonicalizer):
    if set(local) != set(remote):
        raise ValueError("prediction molecule-ID sets differ")
    raw_changed = [mid for mid in local if local[mid] != remote[mid]]
    raw_top1 = sum(local[mid][0] != remote[mid][0] for mid in local)
    canonical_changed = canonical_top1 = canonical_set_changed = 0
    position_differences = [0] * 25
    for mid in raw_changed:
        left, right = local[mid], remote[mid]
        for position in range(max(len(left), len(right))):
            l = left[position] if position < len(left) else None
            r = right[position] if position < len(right) else None
            position_differences[position] += l != r
        # No repeated canonical work for byte-identical ranked strings.
        canonical_left = tuple(canonicalizer(value) for value in left)
        canonical_right = tuple(canonicalizer(value) for value in right)
        canonical_changed += canonical_left != canonical_right
        canonical_top1 += canonical_left[0] != canonical_right[0]
        canonical_set_changed += set(canonical_left) != set(canonical_right)
    return {
        "molecules_compared": len(local),
        "raw_ranked_list_matches": len(local) - len(raw_changed),
        "raw_ranked_list_differences": len(raw_changed),
        "raw_first_choice_differences": raw_top1,
        "raw_guess_differences_by_rank_1_through_25": position_differences,
        "canonical_comparisons_on_raw_changed_rows": len(raw_changed),
        "canonical_ranked_list_differences": canonical_changed,
        "canonical_first_choice_differences": canonical_top1,
        "canonical_top25_membership_differences": canonical_set_changed,
        "exact_raw_ranking_parity": not raw_changed,
        "canonical_ranking_parity": canonical_changed == 0,
    }


def load_run(directory, expected_ids, source_rows, expected_manifest, expected_heads):
    directory = Path(directory)
    receipt_path = directory / "inference-audit.json"
    output_path = directory / "submission.csv"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    if receipt.get("kind") != "frozen_b0_inference" or receipt.get("schema") != 1 or receipt.get("no_fitting") is not True:
        raise ValueError("unexpected inference receipt contract")
    for field, expected in (("input_sha256", DEMO_SHA256), ("asset_manifest_sha256", expected_manifest),
                            ("head_sha256", expected_heads), ("submission_sha256", sha256(output_path))):
        if receipt.get(field) != expected:
            raise ValueError(f"receipt {field} mismatch")
    if receipt.get("device") != "cpu" or receipt.get("encoder_autocast_dtype") != "torch.float32":
        raise ValueError("this comparison requires CPU float32 inference")
    if receipt.get("environment", {}).get("rdkit") != "2026.03.3":
        raise ValueError("official RDKit version was not used")
    if receipt.get("molecules") != len(expected_ids) or receipt.get("source_spectra") != source_rows:
        raise ValueError("receipt input counts disagree with pinned demonstration")
    if receipt.get("predicted_molecule_coverage") != 1.0:
        raise ValueError("receipt does not declare complete molecule coverage")
    if receipt.get("answer_candidate_recall") != "unknown; inference labels are not read":
        raise ValueError("receipt unexpectedly claims an answer recall measurement")
    seconds = receipt.get("seconds", {})
    required_seconds = ("load_verify_prepare", "encoder", "candidate_features_ranking_csv", "total")
    if any(not isinstance(seconds.get(name), (int, float)) or not math.isfinite(seconds[name]) or seconds[name] < 0 for name in required_seconds):
        raise ValueError("finite nonnegative phase runtime measurements required")
    if not math.isclose(sum(seconds[name] for name in required_seconds[:-1]), seconds["total"], rel_tol=1e-9, abs_tol=1e-6):
        raise ValueError("runtime phases do not sum to total")
    memory = receipt.get("memory", {})
    if not {"process_peak_host_rss_bytes", "gpu_peak_allocated_bytes", "gpu_peak_reserved_bytes", "host_peak_scope"} <= set(memory):
        raise ValueError("memory measurement fields missing")
    rss = memory["process_peak_host_rss_bytes"]
    if rss is not None and (not isinstance(rss, int) or rss <= 0):
        raise ValueError("invalid measured peak host RSS")
    if receipt["environment"]["system"].startswith("Linux") and rss is None:
        raise ValueError("Linux receipt must report peak host RSS")
    if memory["gpu_peak_allocated_bytes"] is not None or memory["gpu_peak_reserved_bytes"] is not None:
        raise ValueError("CPU receipt unexpectedly reports active GPU allocation")
    rows, predictions = read_predictions(output_path, expected_ids, canonical_identity)
    if receipt["candidate_entries"] < sum(len(values) for values in predictions.values()):
        raise ValueError("receipt has fewer candidate entries than exported guesses")
    return receipt, rows, predictions, {
        "receipt_sha256": sha256(receipt_path), "submission_sha256": sha256(output_path),
        "strict_csv_valid": True, "guesses_total": sum(len(value) for value in predictions.values()),
        "guesses_per_molecule_min": min(map(len, predictions.values())),
        "guesses_per_molecule_max": max(map(len, predictions.values())),
        "reported_inference_runtime_within_nine_hours": seconds["total"] <= 9 * 60 * 60,
        "seconds": seconds, "memory": memory, "environment": receipt["environment"],
        "device": receipt["device"], "encoder_autocast_dtype": receipt["encoder_autocast_dtype"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo-input", type=Path, required=True)
    parser.add_argument("--local", type=Path, default=ROOT / "local-work/demo-cpu")
    parser.add_argument("--remote", type=Path, default=ROOT / "kaggle-output/inference-v5")
    args = parser.parse_args()
    source_verification = verify_emitted_package(args.remote)
    # This guard precedes even the allowed molecule_id-only data projection.
    if sha256(args.demo_input) != DEMO_SHA256:
        raise ValueError("input is not the pinned public demonstration Parquet")
    identifiers = pd.read_parquet(args.demo_input, columns=["molecule_id"])["molecule_id"]
    if identifiers.isna().any():
        raise ValueError("public demonstration has null molecule IDs")
    expected_ids = list(dict.fromkeys(identifiers.astype(str)))
    if len(expected_ids) != DEMO_MOLECULES:
        raise ValueError("expected exactly four hundred public demonstration molecules")
    manifest_sha = sha256(ROOT / "asset-manifest.json")
    head_sha = sha256(ROOT / "assets/baseline_heads.json")
    local, local_rows, local_predictions, local_evidence = load_run(args.local, expected_ids, len(identifiers), manifest_sha, head_sha)
    remote, remote_rows, remote_predictions, remote_evidence = load_run(args.remote, expected_ids, len(identifiers), manifest_sha, head_sha)
    comparison = compare_predictions(local_predictions, remote_predictions, canonical_identity)
    candidate_fields = ("candidate_entries", "candidate_count_min", "candidate_count_max", "candidate_count_median")
    local_counts = {field: local[field] for field in candidate_fields}
    remote_counts = {field: remote[field] for field in candidate_fields}
    result = {
        "kind": "public_demonstration_cpu_runtime_parity", "verification_completed": True,
        "comparison_rule_declared_before_output_review": "Report exact ordered raw SMILES and first-choice differences; canonicalize changed raw rows; no accuracy or quality threshold.",
        "comparison": comparison,
        "csv_bytes_identical": local_evidence["submission_sha256"] == remote_evidence["submission_sha256"],
        "csv_molecule_row_order_identical": [row["molecule_id"] for row in local_rows] == [row["molecule_id"] for row in remote_rows],
        "input": {"sha256": DEMO_SHA256, "projected_columns": ["molecule_id"], "spectra": len(identifiers), "molecules": len(expected_ids)},
        "asset_manifest_sha256": manifest_sha, "head_sha256": head_sha,
        "local": local_evidence, "kaggle": remote_evidence,
        "logged_candidate_aggregates": {"local": local_counts, "kaggle": remote_counts, "equal": local_counts == remote_counts},
        "full_candidate_identity_parity": "not established; these inference receipts do not log complete per-query candidate identities",
        "source_hashes": {name: sha256(ROOT / name) for name in ["run_baseline.py", "runtime_assets.py", "inference_adapter.py", "baseline_head.py", "verify_inference_outputs.py"]},
        "emitted_package_and_notebook_source_verification": source_verification,
        "answer_labels_read": False, "fresh_holdout_read": False, "accuracy_scored": False,
        "predicted_structures_in_this_report": False,
        "limitations": [
            "This compares the downloadable public demonstration, not Kaggle's hidden scoring data.",
            "Identical output rankings do not establish identical floating-point scores or complete candidate universes.",
            "Runtime is from each inference receipt, excluding notebook setup before run() and receipt finalization after its timer.",
            "Windows host peak RSS is unavailable in this runner; Kaggle Linux RSS covers its whole notebook process.",
            "Seven emitted source/config files match current pinned files and the verified version-five notebook payload; full per-query candidate identities are not logged."
        ]
    }
    output_path = ROOT / "demo-runtime-parity.json"
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"verification_completed": True, "comparison": comparison, "csv_bytes_identical": result["csv_bytes_identical"],
                      "candidate_aggregate_counts_equal": local_counts == remote_counts}, indent=2), flush=True)


if __name__ == "__main__":
    main()
