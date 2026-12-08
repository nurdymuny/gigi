"""File-boundary tests on synthetic Parquet only; no research inputs opened."""
from pathlib import Path
import tempfile
import unittest

import pandas as pd

from inference_adapter import MEASURED_COLUMNS, prepare_views
from run_baseline import read_measurements
from test_inference_adapter import helpers, row


class MeasurementBoundaryTests(unittest.TestCase):
    def read(self, records):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.parquet"
            pd.DataFrame(records).to_parquet(path, index=False)
            return read_measurements(path)

    def test_parquet_projection_never_materializes_structure_labels(self):
        record = {**row(mid="007"), "official_key": "synthetic-answer",
                  "normalized_smiles": "CCO", "role": "synthetic-test", "truth": True}
        frame = self.read([record])
        self.assertEqual(list(frame.columns), list(MEASURED_COLUMNS))
        self.assertEqual(frame["molecule_id"].tolist(), ["007"])
        self.assertEqual(prepare_views(frame, helpers()).groups[0].molecule_id, "007")

    def test_file_order_is_source_order_when_row_ids_are_not_input_columns(self):
        records = [row(mid="same", row_id=100 - i, energy=(i,)) for i in range(12)]
        frame = self.read(records)
        self.assertNotIn("row_id", frame.columns)
        plan = prepare_views(frame, helpers())
        self.assertEqual([item["ce"] for item in plan.items[:8]], list(map(float, range(8))))
        self.assertEqual([r["row_id"] for r in plan.groups[0].rows], list(range(8)))

    def test_null_and_empty_identifiers_refuse_before_string_coercion(self):
        for value in (None, ""):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.read([row(mid=value)])

    def test_empty_input_refuses(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.parquet"
            pd.DataFrame(columns=MEASURED_COLUMNS).to_parquet(path, index=False)
            with self.assertRaisesRegex(ValueError, "nonempty"):
                read_measurements(path)


if __name__ == "__main__":
    unittest.main()
