"""The Mac helper is tested on a synthetic parquet, not the real raw table."""
import tempfile
from pathlib import Path
import unittest
import pandas as pd
import export_oracle_on_mac as E


class ExportControls(unittest.TestCase):
    def test_filter_and_source_order(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'synthetic.parquet'
            pd.DataFrame([
                dict(ingest_lib='unrelated', inchikey14='excluded', normalized_smiles='never_return'),
                dict(ingest_lib='enveda-np-examples', inchikey14='q', normalized_smiles='first'),
                dict(ingest_lib='enveda-np-examples', inchikey14='q', normalized_smiles='later'),
            ]).to_parquet(path, index=False)
            self.assertEqual(E.collect_np_queries(path), {'q': 'first'})


if __name__ == '__main__':
    unittest.main()
