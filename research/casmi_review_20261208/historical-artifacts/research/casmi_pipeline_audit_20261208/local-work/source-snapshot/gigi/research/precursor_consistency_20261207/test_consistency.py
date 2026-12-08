import copy
import math
import unittest

from consistency import neutral_hypotheses, consistency_summary, peak_cutoff_ledger


H = 1.007276
TABLE = {
    '[M+H]+': (1, 1, H, 1),
    '[M+2H]2+': (1, 2, 2 * H, 1),
    '[M+Na]+': (1, 1, 22.9892, 1),
    '[2M+H]+': (2, 1, H, 1),
    '[M-H]-': (1, 1, -H, -1),
    '[M-2H]2-': (1, 2, -2 * H, -1),
}


def row(mass, adduct='[M+H]+', mode='positive'):
    n, z, delta, _ = TABLE[adduct]
    return dict(precursor_mz=(mass * n + delta) / z,
                adduct=adduct, ionization_mode=mode)


class NeutralHypothesisTests(unittest.TestCase):
    def test_original_retained_without_requesting_alternative(self):
        result = neutral_hypotheses(100 + H, '[M+H]+', 'positive', TABLE)
        self.assertEqual(result['status'], 'ok')
        self.assertEqual(len(result['hypotheses']), 1)
        hypothesis = result['hypotheses'][0]
        self.assertEqual(hypothesis['origin'], 'annotated')
        self.assertEqual(hypothesis['adduct'], '[M+H]+')
        self.assertEqual(hypothesis['status'], 'unconfirmed')
        self.assertAlmostEqual(hypothesis['neutral_mass'], 100.)

    def test_positive_charge_multiplier(self):
        result = neutral_hypotheses(100 + H, '[M+2H]2+', 'positive', TABLE)
        self.assertAlmostEqual(result['hypotheses'][0]['neutral_mass'], 200.)
        self.assertEqual(result['hypotheses'][0]['z'], 2)

    def test_negative_charge_multiplier_and_delta(self):
        result = neutral_hypotheses(100 - H, '[M-2H]2-', 'negative', TABLE)
        self.assertAlmostEqual(result['hypotheses'][0]['neutral_mass'], 200.)
        self.assertEqual(result['hypotheses'][0]['sign'], -1)

    def test_molecular_multiplicity_is_not_charge(self):
        result = neutral_hypotheses(200 + H, '[2M+H]+', 'positive', TABLE)
        self.assertAlmostEqual(result['hypotheses'][0]['neutral_mass'], 100.)
        self.assertEqual(result['hypotheses'][0]['n'], 2)

    def test_positive_double_alternative_keeps_original(self):
        result = neutral_hypotheses(100 + H, '[M+H]+', 'positive', TABLE, include_double=True)
        self.assertEqual([h['adduct'] for h in result['hypotheses']], ['[M+H]+', '[M+2H]2+'])
        self.assertEqual([h['origin'] for h in result['hypotheses']], ['annotated', 'charge_alternative'])
        self.assertAlmostEqual(result['hypotheses'][0]['neutral_mass'], 100.)
        self.assertAlmostEqual(result['hypotheses'][1]['neutral_mass'], 200.)
        self.assertTrue(all(h['status'] == 'unconfirmed' for h in result['hypotheses']))

    def test_negative_double_alternative_keeps_original(self):
        result = neutral_hypotheses(100 - H, '[M-H]-', 'negative', TABLE, include_double=True)
        self.assertEqual([h['adduct'] for h in result['hypotheses']], ['[M-H]-', '[M-2H]2-'])
        self.assertAlmostEqual(result['hypotheses'][1]['neutral_mass'], 200.)

    def test_other_positive_species_does_not_get_double_hypothesis(self):
        result = neutral_hypotheses(122.9892, '[M+Na]+', 'positive', TABLE, include_double=True)
        self.assertEqual([h['adduct'] for h in result['hypotheses']], ['[M+Na]+'])

    def test_dimer_does_not_get_double_hypothesis(self):
        result = neutral_hypotheses(201.007276, '[2M+H]+', 'positive', TABLE, include_double=True)
        self.assertEqual([h['adduct'] for h in result['hypotheses']], ['[2M+H]+'])

    def test_polarity_mismatch_is_explicit(self):
        result = neutral_hypotheses(101., '[M+H]+', 'negative', TABLE, include_double=True)
        self.assertEqual(result['status'], 'polarity_mismatch')
        self.assertEqual(result['hypotheses'], [])

    def test_negative_polarity_mismatch_is_explicit(self):
        result = neutral_hypotheses(101., '[M-H]-', 'positive', TABLE)
        self.assertEqual(result['status'], 'polarity_mismatch')
        self.assertEqual(result['hypotheses'], [])

    def test_unknown_mode_and_adduct_are_explicit(self):
        result = neutral_hypotheses(101., '[unknown]', 'positive', TABLE)
        self.assertEqual(result['status'], 'unknown_adduct')
        self.assertEqual(result['hypotheses'], [])
        result = neutral_hypotheses(101., '[M+H]+', 'unknown', TABLE)
        self.assertEqual(result['status'], 'unknown_mode')
        self.assertEqual(result['hypotheses'], [])

    def test_invalid_precursors_never_create_mass(self):
        for value in [float('nan'), float('inf'), -1., 0., True, '101']:
            with self.subTest(value=value):
                result = neutral_hypotheses(value, '[M+H]+', 'positive', TABLE)
                self.assertEqual(result['status'], 'invalid_precursor_mz')
                self.assertEqual(result['hypotheses'], [])

    def test_invalid_table_and_nonpositive_mass_refused(self):
        broken = dict(TABLE, **{'[M+H]+': (0, 1, H, 1)})
        self.assertEqual(neutral_hypotheses(101., '[M+H]+', 'positive', broken)['status'], 'invalid_adduct_table_entry')
        result = neutral_hypotheses(0.5, '[M+H]+', 'positive', TABLE)
        self.assertEqual(result['status'], 'nonpositive_neutral_mass')
        self.assertEqual(result['hypotheses'], [])

    def test_missing_alternative_does_not_discard_original(self):
        truncated = dict(TABLE)
        del truncated['[M+2H]2+']
        result = neutral_hypotheses(100 + H, '[M+H]+', 'positive', truncated, include_double=True)
        self.assertEqual(len(result['hypotheses']), 1)
        self.assertIn('alternative_unavailable', result['notes'])

    def test_primitive_api_has_no_truth_or_peak_inputs(self):
        with self.assertRaises(TypeError):
            neutral_hypotheses(100 + H, '[M+H]+', 'positive', TABLE, truth_mass=100.)
        with self.assertRaises(TypeError):
            neutral_hypotheses(100 + H, '[M+H]+', 'positive', TABLE, ms2_mzs=[200.])


class ConsistencyTests(unittest.TestCase):
    def test_duplicates_do_not_create_distinct_corroboration(self):
        first = row(100.)
        result = consistency_summary([first, dict(first), dict(first)], TABLE)
        self.assertEqual(result['input_rows'], 3)
        self.assertEqual(result['distinct_rows'], 1)
        self.assertEqual(result['duplicate_rows'], 2)
        self.assertEqual(result['valid_distinct_rows'], 1)
        self.assertEqual(result['original_species_count'], 1)
        self.assertEqual(result['status'], 'single_valid_annotation')
        self.assertEqual(result['row_statuses'][1]['duplicate_of'], 0)

    def test_distinct_species_can_share_a_neutral_mass(self):
        result = consistency_summary([row(100.), row(100., '[M+Na]+')], TABLE)
        self.assertEqual(result['valid_distinct_rows'], 2)
        self.assertEqual(result['original_species_count'], 2)
        self.assertFalse(result['no_common_mass'])
        self.assertAlmostEqual(result['mass_min'], 100.)
        self.assertAlmostEqual(result['mass_max'], 100.)

    def test_seventeen_ppm_separation_has_common_ten_ppm_interval(self):
        result = consistency_summary([row(100.), row(100.0017)], TABLE, ppm=10.)
        self.assertGreater(result['spread_ppm'], 10.)
        self.assertFalse(result['no_common_mass'])
        self.assertFalse(result['outside_tolerance'])
        self.assertLessEqual(result['common_interval_low'], result['common_interval_high'])

    def test_twenty_five_ppm_separation_has_no_common_interval(self):
        result = consistency_summary([row(100.), row(100.0025)], TABLE, ppm=10.)
        self.assertTrue(result['no_common_mass'])
        self.assertTrue(result['outside_tolerance'])
        self.assertGreater(result['common_interval_low'], result['common_interval_high'])

    def test_invalid_rows_reported_without_changing_input(self):
        rows = [row(100.), row(100., mode='negative'),
                dict(precursor_mz=float('inf'), adduct='[M+H]+', ionization_mode='positive')]
        before = copy.deepcopy(rows)
        result = consistency_summary(rows, TABLE)
        self.assertEqual(rows, before)
        self.assertEqual(result['valid_distinct_rows'], 1)
        self.assertEqual([r['status'] for r in result['row_statuses']],
                         ['ok', 'polarity_mismatch', 'invalid_precursor_mz'])

    def test_no_valid_rows_is_unresolved_not_consistent(self):
        result = consistency_summary([row(100., mode='negative')], TABLE)
        self.assertEqual(result['status'], 'no_valid_annotations')
        self.assertIsNone(result['no_common_mass'])
        self.assertIsNone(result['common_interval_low'])
        self.assertIsNone(result['spread_ppm'])

    def test_exact_metadata_dedup_does_not_merge_different_masses(self):
        result = consistency_summary([row(100.), row(100.0000001)], TABLE)
        self.assertEqual(result['distinct_rows'], 2)
        self.assertEqual(result['valid_distinct_rows'], 2)

    def test_extra_columns_rejected(self):
        labelled = row(100.)
        labelled['normalized_smiles'] = 'forbidden label'
        with self.assertRaisesRegex(ValueError, 'only'):
            consistency_summary([labelled], TABLE)

    def test_invalid_ppm_refused(self):
        for ppm in [0., -1., float('nan'), float('inf'), 1e6]:
            with self.subTest(ppm=ppm), self.assertRaises(ValueError):
                consistency_summary([row(100.)], TABLE, ppm=ppm)


class PeakLedgerTests(unittest.TestCase):
    def test_strict_above_boundary_and_intensity_fraction(self):
        result = peak_cutoff_ledger([101., 102., 102.000001, 150.], [1., 2., 3., 0.], 100.)
        self.assertEqual(result['peak_count'], 4)
        self.assertEqual(result['positive_peak_count'], 3)
        self.assertEqual(result['removed_peak_count'], 2)
        self.assertEqual(result['removed_positive_peak_count'], 1)
        self.assertEqual(result['total_positive_intensity'], 6.)
        self.assertEqual(result['removed_positive_intensity'], 3.)
        self.assertEqual(result['removed_intensity_fraction'], 0.5)
        self.assertEqual(result['cutoff_mz'], 102.)

    def test_at_boundary_is_retained(self):
        result = peak_cutoff_ledger([102.], [7.], 100.)
        self.assertEqual(result['removed_peak_count'], 0)
        self.assertEqual(result['removed_intensity_fraction'], 0.)

    def test_below_boundary_is_retained(self):
        result = peak_cutoff_ledger([101.999999], [7.], 100.)
        self.assertEqual(result['removed_peak_count'], 0)
        self.assertEqual(result['removed_intensity_fraction'], 0.)

    def test_all_above_boundary_is_fully_removed(self):
        result = peak_cutoff_ledger([103., 105.], [2., 3.], 100.)
        self.assertEqual(result['removed_peak_count'], 2)
        self.assertEqual(result['removed_intensity_fraction'], 1.)

    def test_zero_intensity_is_unavailable_fraction(self):
        result = peak_cutoff_ledger([103.], [0.], 100.)
        self.assertEqual(result['status'], 'no_positive_intensity')
        self.assertEqual(result['removed_peak_count'], 1)
        self.assertIsNone(result['removed_intensity_fraction'])

    def test_invalid_raw_peaks_refused_not_silently_dropped(self):
        for mz, intensity in [([0.], [1.]), ([-1.], [1.]), ([float('nan')], [1.]),
                              ([1.], [-1.]), ([1.], [float('inf')]), ([1., 2.], [1.])]:
            with self.subTest(mz=mz, intensity=intensity), self.assertRaises(ValueError):
                peak_cutoff_ledger(mz, intensity, 100.)

    def test_invalid_precursor_refused(self):
        for precursor in [0., -1., float('inf'), float('nan')]:
            with self.subTest(precursor=precursor), self.assertRaises(ValueError):
                peak_cutoff_ledger([1.], [1.], precursor)

    def test_ledger_contains_no_charge_inference(self):
        result = peak_cutoff_ledger([150.], [1.], 100.)
        self.assertNotIn('charge', result)
        self.assertNotIn('hypotheses', result)
        self.assertNotIn('confirmed', result.values())


if __name__ == '__main__':
    unittest.main()
