"""Synthetic metadata guards; never open spectra or import a fitting module."""
import json
from pathlib import Path
import tempfile
import unittest
from run_energy_ranking import preflight


class EnergyAdmissionTests(unittest.TestCase):
    def test_original_energy_schema_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'full-feature-freeze.json').write_text(json.dumps(dict(schema=1, mode='full')))
            with self.assertRaisesRegex(ValueError, 'corrected energy-v2'):
                preflight(root)

    def test_smoke_cannot_admit_full_ranking(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'full-feature-freeze.json').write_text(json.dumps(dict(schema=2, mode='smoke')))
            with self.assertRaisesRegex(ValueError, 'full audited cohort'):
                preflight(root)

    def test_post_outcome_correction_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'full-feature-freeze.json').write_text(json.dumps(dict(schema=2, mode='full', no_ranking_outcomes_used=False)))
            with self.assertRaisesRegex(ValueError, 'precede ranking outcomes'):
                preflight(root)


if __name__ == '__main__':
    unittest.main()
