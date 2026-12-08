import unittest
import numpy as np
import pandas as pd
import run_census as runner

ADDUCTS = {'[M+H]+': (1, 1, 1., 1), '[M+2H]2+': (1, 2, 2., 1),
           '[M-H]-': (1, 1, -1., -1), '[M-2H]2-': (1, 2, -2., -1)}


def frame():
    return pd.DataFrame([
        dict(official_key='ordinary-a', row_id=1, precursor_mz=301., adduct='[M+H]+',
             ionization_mode='positive', ms2_mzs=[100., 304.], ms2_normalized_intensities=[.8, .2]),
        dict(official_key='ordinary-b', row_id=2, precursor_mz=299., adduct='[M-H]-',
             ionization_mode='negative', ms2_mzs=[90.], ms2_normalized_intensities=[1.])])


class RunnerTests(unittest.TestCase):
    def measure(self, data=None, keys=None, counts=None):
        return runner.measure_queries(keys or ['ordinary-a', 'ordinary-b'],
            frame() if data is None else data, np.array([300., 599.99, 600., 600.01]),
            ADDUCTS, [1, 1] if counts is None else counts)

    def test_all_queries_receive_bounded_branch(self):
        result = self.measure()
        self.assertEqual([r['alternative_raw_pids'] for r in result], [[2], [2]])
        self.assertEqual([r['automatic_charge_correction'] for r in result], [False, False])

    def test_opaque_names_have_no_effect(self):
        first = self.measure()
        data = frame().replace({'official_key': {'ordinary-a': 'dev-0283', 'ordinary-b': 'other'}})
        self.assertEqual(first, self.measure(data, ['dev-0283', 'other']))

    def test_truth_columns_rejected(self):
        data = frame()
        data['answer_mass'] = [600., 300.]
        with self.assertRaisesRegex(ValueError, 'measured'):
            self.measure(data)

    def test_cutoff_sees_original_ms2(self):
        rows = self.measure()[0]['measurements']
        self.assertEqual(rows[0]['cutoff']['removed_positive_peak_count'], 1)
        self.assertAlmostEqual(rows[0]['cutoff']['removed_intensity_fraction'], .2)

    def test_source_order_and_first_eight(self):
        data = pd.concat([frame().iloc[:1]] * 9, ignore_index=True)
        data['row_id'] = list(range(9, 0, -1))
        result = self.measure(data, ['ordinary-a'], [8])[0]
        self.assertEqual([r['row_id'] for r in result['measurements']], list(range(1, 9)))
        self.assertEqual(result['excluded_by_view_cap'], 1)
        self.assertEqual(result['consistency']['duplicate_rows'], 7)


if __name__ == '__main__':
    unittest.main()
