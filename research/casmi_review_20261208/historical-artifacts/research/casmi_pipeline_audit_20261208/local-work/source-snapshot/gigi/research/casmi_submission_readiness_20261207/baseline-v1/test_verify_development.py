"""Synthetic guards for local parity instrumentation; no measurement access."""
import unittest
import numpy as np
import pandas as pd
from verify_development import difference, empty_contract, measured_records


class DevelopmentParityTests(unittest.TestCase):
    def test_truth_columns_are_stripped_before_adapter(self):
        row = dict(official_key='SECRET', normalized_smiles='secret structure', row_id=31,
                   precursor_mz=100., adduct='M+H', ionization_mode='positive', collision_energy_ev=[20.],
                   ms2_mzs=[40., 50.], ms2_normalized_intensities=[.4, .6])
        output = measured_records(pd.DataFrame([row]), ['SECRET'])[0]
        self.assertEqual(output['molecule_id'], 'dev-0000')
        self.assertNotIn('official_key', output)
        self.assertNotIn('normalized_smiles', output)
        self.assertEqual(output['row_id'], 31)

    def test_real_difference_and_nonfinite_fail(self):
        self.assertTrue(difference([1., 2.], [1., 2.], name='planted')['exact'])
        with self.assertRaisesRegex(ValueError, 'tolerance'):
            difference([1., 2.1], [1., 2.], name='planted')
        with self.assertRaisesRegex(ValueError, 'nonfinite'):
            difference([np.nan], [1.], name='planted')

    def test_empty_candidate_control_can_fail_both_directions(self):
        empty_contract(0, None)
        empty_contract(1, object())
        with self.assertRaisesRegex(ValueError, 'acquired'):
            empty_contract(0, object())
        with self.assertRaisesRegex(ValueError, 'lost'):
            empty_contract(1, None)


if __name__ == '__main__':
    unittest.main()
