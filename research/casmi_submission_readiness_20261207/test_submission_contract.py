import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_scaffold
import submission_contract as contract


def canon(smiles):
    # Synthetic identities; no claim about chemistry parsing/metric parity.
    return {"CCO": "ethanol", "OCC": "ethanol", "CC": "ethane"}.get(smiles, "")


class SubmissionContractTests(unittest.TestCase):
    def rows(self):
        return [{"molecule_id": "m2", "smiles": "CC;CCO"}, {"molecule_id": "m1", "smiles": "CCO"}]

    def test_valid_csv_preserves_rank_and_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "submission.csv"
            contract.write_submission(path, self.rows(), ["m1", "m2"], canon)
            with path.open(newline="", encoding="utf-8") as stream:
                reader = csv.DictReader(stream)
                self.assertEqual(reader.fieldnames, ["molecule_id", "smiles"])
                self.assertEqual(list(reader), self.rows())

    def test_missing_or_extra_molecule_is_rejected(self):
        for expected in (["m1"], ["m1", "m2", "m3"]):
            with self.subTest(expected=expected), self.assertRaisesRegex(contract.ContractError, "exactly cover"):
                contract.validate_rows(self.rows(), expected, canon)

    def test_duplicate_row_is_rejected(self):
        with self.assertRaisesRegex(contract.ContractError, "duplicate molecule"):
            contract.validate_rows(self.rows() + [self.rows()[0]], ["m1", "m2"], canon)

    def test_empty_invalid_and_duplicate_guesses_are_rejected(self):
        for value in ("", "CCO;", "CCO,CC", "not-a-molecule", "CCO;OCC", " CCO"):
            with self.subTest(value=value), self.assertRaises(contract.ContractError):
                contract.validate_rows([{"molecule_id": "m", "smiles": value}], ["m"], canon)

    def test_rank_limit_has_real_boundary(self):
        valid = [{"molecule_id": "m", "smiles": ";".join(map(str, range(25)))}]
        self.assertEqual(contract.validate_rows(valid, ["m"], lambda s: "id" + s), valid)
        invalid = [{"molecule_id": "m", "smiles": ";".join(map(str, range(26)))}]
        with self.assertRaisesRegex(contract.ContractError, "25"):
            contract.validate_rows(invalid, ["m"], lambda s: "id" + s)

    def test_extra_index_column_is_rejected(self):
        rows = [{**self.rows()[0], "Unnamed: 0": "0"}]
        with self.assertRaisesRegex(contract.ContractError, "exact columns"):
            contract.validate_rows(rows, ["m2"], canon)

    def test_invalid_output_never_overwrites_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "submission.csv"
            path.write_text("previous", encoding="utf-8")
            with self.assertRaises(contract.ContractError):
                contract.write_submission(path, self.rows(), ["wrong"], canon)
            self.assertEqual(path.read_text(encoding="utf-8"), "previous")

    def test_ready_requires_model_and_adapter(self):
        for config in ({}, {"ready": True}, {"ready": True, "adapter_module": "missing"}):
            with self.subTest(config=config), self.assertRaises(contract.ContractError):
                contract.require_ready(config)
        contract.require_ready({"ready": True, "adapter_module": "example", "model_manifest_sha256": "a" * 64})

    def test_false_readiness_refuses_even_with_complete_other_fields(self):
        config = {"ready": False, "adapter_module": "example", "model_manifest_sha256": "a" * 64}
        with self.assertRaises(contract.ContractError):
            contract.require_ready(config)
        contract.require_ready({**config, "ready": True})

    def test_notebook_stops_before_data_reads(self):
        notebook = build_scaffold.build()
        env = {}
        with patch("builtins.open", side_effect=AssertionError("no data should open")):
            exec("".join(notebook["cells"][1]["source"]), env)
            with self.assertRaisesRegex(env["ContractError"], "INCOMPLETE"):
                exec("".join(notebook["cells"][2]["source"]), env)
        for cell in notebook["cells"]:
            if cell["cell_type"] == "code":
                compile("".join(cell["source"]), "scaffold", "exec")
                self.assertEqual(cell["outputs"], [])


if __name__ == "__main__":
    unittest.main()
