"""Synthetic result-comparison controls; no local or Kaggle run outputs read."""
from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

import verify_inference_outputs as verifier
from verify_inference_outputs import compare_predictions, read_predictions


def canon(value):
    return {"CCO": "ethanol", "OCC": "ethanol", "CC": "ethane", "O": "water"}.get(value, "")


class OutputComparisonTests(unittest.TestCase):
    def test_rank_swap_is_not_misreported_as_candidate_set_or_runtime_parity(self):
        comparison = compare_predictions({"m": ("CCO", "CC")}, {"m": ("CC", "CCO")}, canon)
        self.assertEqual(comparison["raw_first_choice_differences"], 1)
        self.assertEqual(comparison["canonical_ranked_list_differences"], 1)
        self.assertEqual(comparison["canonical_top25_membership_differences"], 0)
        self.assertFalse(comparison["canonical_ranking_parity"])

    def test_smiles_aliases_are_reported_as_raw_difference_but_canonical_match(self):
        comparison = compare_predictions({"m": ("CCO", "CC")}, {"m": ("OCC", "CC")}, canon)
        self.assertEqual(comparison["raw_ranked_list_differences"], 1)
        self.assertEqual(comparison["canonical_ranked_list_differences"], 0)
        self.assertTrue(comparison["canonical_ranking_parity"])

    def test_identical_predictions_skip_additional_canonical_comparison(self):
        def forbidden(value):
            raise AssertionError("identical raw lists need no additional canonical comparison")
        comparison = compare_predictions({"m": ("CCO", "CC")}, {"m": ("CCO", "CC")}, forbidden)
        self.assertEqual(comparison["canonical_comparisons_on_raw_changed_rows"], 0)
        self.assertTrue(comparison["exact_raw_ranking_parity"])

    def test_csv_schema_and_full_id_coverage_are_checked(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "submission.csv"
            path.write_text("molecule_id,smiles\nm,CCO;CC\n", encoding="utf-8")
            _, predictions = read_predictions(path, ["m"], canon)
            self.assertEqual(predictions, {"m": ("CCO", "CC")})
            with self.assertRaises(ValueError):
                read_predictions(path, ["m", "missing"], canon)
            path.write_text("smiles,molecule_id\nCCO,m\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_predictions(path, ["m"], canon)

    def test_emitted_source_mismatch_is_refused_against_verified_payload(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root, remote = base / "local", base / "remote"
            readback = root / "notebook-readback/inference-v5"
            readback.mkdir(parents=True)
            (root / "assets").mkdir()
            (remote / "baseline-package").mkdir(parents=True)
            names = ["run_baseline.py", "inference_adapter.py", "baseline_head.py", "runtime_assets.py",
                     "submission_contract.py", "asset-manifest.json", "baseline_heads.json"]
            payloads, expected = {}, {}
            for name in names:
                local = base / name if name == "submission_contract.py" else root / "assets" / name if name == "baseline_heads.json" else root / name
                local.write_text(name + "\n", encoding="utf-8", newline="")
                payloads[name] = local.read_text(encoding="utf-8")
                expected[name] = verifier.sha256(local)
                (remote / "baseline-package" / name).write_bytes(local.read_bytes())
            notebook_path = readback / "voracity-casmi-spectrum-relationships.ipynb"
            metadata_path = readback / "kernel-metadata.json"
            code = "FILES = json.loads(" + repr(json.dumps(payloads)) + ")\nEXPECTED = " + repr(expected)
            notebook_path.write_text(json.dumps({"cells": [{"cell_type": "code", "source": [code]}]}), encoding="utf-8")
            metadata_path.write_text("{}", encoding="utf-8")
            proof = dict(source_and_mounts_exact=True, version_requested=5, private=True, internet=False,
                         remote_notebook_sha256=verifier.sha256(notebook_path), remote_metadata_sha256=verifier.sha256(metadata_path))
            (readback / "verification.json").write_text(json.dumps(proof), encoding="utf-8")
            with patch.object(verifier, "ROOT", root):
                self.assertTrue(verifier.verify_emitted_package(remote)["all_seven_files_exact"])
                (remote / "baseline-package/run_baseline.py").write_text("changed", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "production source/package mismatch"):
                    verifier.verify_emitted_package(remote)


if __name__ == "__main__":
    unittest.main()
