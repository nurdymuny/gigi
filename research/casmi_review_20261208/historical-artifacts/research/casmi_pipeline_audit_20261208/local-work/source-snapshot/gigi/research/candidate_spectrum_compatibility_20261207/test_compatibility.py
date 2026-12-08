"""Planted tests for metadata eligibility and conservative, common-scope bounds."""
import copy
import itertools
import math
import unittest

from compatibility import build_ledger, interval_bounds, strict_preference


H = 1.007276
TABLE = {
    '[M+H]+': (1, 1, H, 1), '[M-H]-': (1, 1, -H, -1),
    '[M+2H]2+': (1, 2, 2 * H, 1), '[M-2H]2-': (1, 2, -2 * H, -1),
    '[M+Na]+': (1, 1, 22.989218, 1),
}


def row(rid, neutral, adduct='[M+H]+', mode='positive'):
    n, z, delta, _ = TABLE[adduct]
    return dict(row_id=rid, precursor_mz=(neutral * n + delta) / z,
                adduct=adduct, ionization_mode=mode)


def planted():
    return build_ledger(['A', 'B'], [100., 100.0015],
        [row('only-A', 99.9998), row('only-B', 100.0017), row('both', 100.00075)], TABLE)


class LedgerTests(unittest.TestCase):
    def test_rectangular_scope_preserves_all_original_ids(self):
        ledger = planted()
        self.assertEqual(ledger['candidate_ids'], ['A', 'B'])
        self.assertEqual(ledger['spectrum_ids'], ['only-A', 'only-B', 'both'])
        for name in ('mass_state', 'metadata_eligible', 'scores', 'score_state', 'graph_state'):
            self.assertEqual([len(v) for v in ledger[name]], [3, 3])

    def test_partial_compatibility_is_per_cell_not_all_candidates(self):
        ledger = planted()
        self.assertEqual(ledger['mass_state'], [
            ['in_window', 'outside_window', 'in_window'],
            ['outside_window', 'in_window', 'in_window']])
        self.assertEqual(ledger['metadata_eligible'], [[True, False, True], [False, True, True]])
        self.assertEqual([all(v) for v in zip(*ledger['metadata_eligible'])], [False, False, True])

    def test_outside_mass_is_flag_not_false_molecule_or_zero_score(self):
        ledger = build_ledger(['far'], [150.], [row('s', 100.)], TABLE)
        self.assertEqual(ledger['mass_state'], [['outside_window']])
        self.assertEqual(ledger['metadata_eligible'], [[False]])
        self.assertEqual(ledger['scores'], [[None]])
        self.assertEqual(ledger['score_state'], [['unknown']])

    def test_supported_annotation_does_not_execute_graph(self):
        ledger = build_ledger(['a'], [100.], [row('s', 100.)], TABLE)
        self.assertEqual(ledger['metadata_eligible'], [[True]])
        self.assertEqual(ledger['scores'], [[None]])
        self.assertEqual(ledger['graph_state'], [['not_computed']])
        self.assertIs(ledger['provenance']['graph_executed'], False)
        self.assertEqual(ledger['annotation_hypotheses'][0]['status'], 'unconfirmed')

    def test_double_charge_known_mass_remains_unsupported(self):
        ledger = build_ledger(['a'], [100.], [row('s', 100., '[M+2H]2+')], TABLE)
        self.assertEqual(ledger['mass_state'], [['in_window']])
        self.assertEqual(ledger['row_capability'], ['unsupported_adduct'])
        self.assertEqual(ledger['metadata_eligible'], [[False]])
        self.assertEqual(ledger['annotation_hypotheses'][0]['adduct'], '[M+2H]2+')

    def test_sodium_remains_unsupported(self):
        ledger = build_ledger(['a'], [100.], [row('s', 100., '[M+Na]+')], TABLE)
        self.assertEqual(ledger['row_capability'], ['unsupported_adduct'])
        self.assertEqual(ledger['metadata_eligible'], [[False]])

    def test_polarity_conflict_is_not_eligible(self):
        ledger = build_ledger(['a'], [100.], [row('s', 100., mode='negative')], TABLE)
        self.assertEqual(ledger['annotation_status'], ['polarity_mismatch'])
        self.assertEqual(ledger['row_capability'], ['invalid_annotation'])
        self.assertEqual(ledger['mass_state'], [['unknown']])
        self.assertEqual(ledger['metadata_eligible'], [[False]])

    def test_negative_ion_positive_control(self):
        ledger = build_ledger(['a'], [100.], [row('s', 100., '[M-H]-', 'negative')], TABLE)
        self.assertEqual(ledger['row_capability'], ['supported_annotation'])
        self.assertEqual(ledger['metadata_eligible'], [[True]])

    def test_original_annotation_not_augmented_with_charge_alternatives(self):
        ledger = build_ledger(['a'], [200.], [row('s', 100.)], TABLE)
        self.assertEqual(ledger['annotated_neutral_mass'], [100.])
        self.assertEqual(ledger['mass_state'], [['outside_window']])
        self.assertEqual(ledger['annotation_hypotheses'][0]['origin'], 'annotated')

    def test_unknown_adduct_and_invalid_measurement_remain_rows(self):
        unknown = dict(row_id='u', precursor_mz=101., adduct='unknown', ionization_mode='positive')
        invalid = row('i', 100.)
        invalid['precursor_mz'] = float('nan')
        ledger = build_ledger(['a'], [100.], [unknown, invalid], TABLE)
        self.assertEqual(ledger['spectrum_ids'], ['u', 'i'])
        self.assertEqual(ledger['annotation_status'], ['unknown_adduct', 'invalid_precursor_mz'])
        self.assertEqual(ledger['row_capability'], ['invalid_annotation', 'invalid_annotation'])
        self.assertEqual(ledger['mass_state'], [['unknown', 'unknown']])
        self.assertEqual(ledger['scores'], [[None, None]])

    def test_duplicate_metadata_different_row_ids_are_preserved_not_claimed_independent(self):
        ledger = build_ledger(['a'], [100.], [row(1, 100.), row(2, 100.)], TABLE)
        self.assertEqual(ledger['spectrum_ids'], [1, 2])
        self.assertEqual(ledger['metadata_eligible'], [[True, True]])
        self.assertIs(ledger['provenance']['independent_replicates_claimed'], False)

    def test_exact_f2_mass_formula_at_inclusive_boundary(self):
        table = {'[M+H]+': (1, 1, 0., 1)}
        measured = dict(row_id='s', precursor_mz=1_000_000., adduct='[M+H]+', ionization_mode='positive')
        ledger = build_ledger(['at', 'above'], [1_000_010., math.nextafter(1_000_010., math.inf)], [measured], table)
        self.assertEqual(ledger['mass_state'], [['in_window'], ['outside_window']])

    def test_label_and_structure_fields_are_refused(self):
        for name in ('label', 'answer', 'smiles', 'true_key', 'candidate_key', 'peaks'):
            enriched = row('s', 100.)
            enriched[name] = 'forbidden'
            with self.subTest(name=name), self.assertRaises(ValueError):
                build_ledger(['a'], [100.], [enriched], TABLE)

    def test_missing_measured_field_refused(self):
        missing = row('s', 100.)
        del missing['adduct']
        with self.assertRaises(ValueError):
            build_ledger(['a'], [100.], [missing], TABLE)

    def test_duplicate_ids_refused(self):
        with self.assertRaises(ValueError):
            build_ledger(['a', 'a'], [100., 101.], [row('s', 100.)], TABLE)
        with self.assertRaises(ValueError):
            build_ledger(['a'], [100.], [row('s', 100.), row('s', 101.)], TABLE)

    def test_invalid_candidate_masses_and_shapes_refused(self):
        for mass in (None, float('nan'), float('inf'), -1., 0., True, '100'):
            with self.subTest(mass=mass), self.assertRaises(ValueError):
                build_ledger(['a'], [mass], [row('s', 100.)], TABLE)
        with self.assertRaises(ValueError):
            build_ledger(['a'], [], [row('s', 100.)], TABLE)

    def test_empty_dimensions_are_preserved_without_winner(self):
        no_candidates = build_ledger([], [], [row('s', 100.)], TABLE)
        self.assertEqual(no_candidates['spectrum_ids'], ['s'])
        self.assertEqual(no_candidates['scores'], [])
        no_spectra = build_ledger(['a'], [100.], [], TABLE)
        self.assertEqual(no_spectra['candidate_ids'], ['a'])
        self.assertEqual(no_spectra['scores'], [[]])

    def test_deterministic_no_input_mutation_and_id_renaming(self):
        rows = [row('s', 100.)]
        original = copy.deepcopy(rows)
        first = build_ledger(['a'], [100.], rows, TABLE)
        self.assertEqual(first, build_ledger(['a'], [100.], rows, TABLE))
        renamed = build_ledger(['opaque'], [100.], [row('renamed', 100.)], TABLE)
        self.assertEqual(first['metadata_eligible'], renamed['metadata_eligible'])
        self.assertEqual(rows, original)


class BoundTests(unittest.TestCase):
    def test_missingness_keeps_whole_query_denominator(self):
        result = interval_bounds([.9, None], ['s1', 's2'])
        self.assertAlmostEqual(result['lower'], .45)
        self.assertAlmostEqual(result['upper'], .95)
        self.assertAlmostEqual(result['known_coverage'], .5)
        self.assertEqual(result['normalized_weights'], [.5, .5])

    def test_unknown_does_not_create_certified_win(self):
        left = interval_bounds([.9, None], ['s1', 's2'])
        right = interval_bounds([.7, .7], ['s1', 's2'])
        self.assertEqual(strict_preference(left, right), 'unresolved')

    def test_fully_measured_win_and_masked_version(self):
        left = interval_bounds([.9, .1], ['s1', 's2'])
        right = interval_bounds([.7, .7], ['s1', 's2'])
        self.assertEqual(strict_preference(left, right), 'right')
        masked = interval_bounds([.9, None], ['s1', 's2'])
        self.assertEqual(strict_preference(masked, right), 'unresolved')

    def test_known_zero_distinct_from_unknown(self):
        zero = interval_bounds([0.], ['s'])
        unknown = interval_bounds([None], ['s'])
        self.assertEqual((zero['lower'], zero['upper'], zero['known_coverage']), (0., 0., 1.))
        self.assertEqual((unknown['lower'], unknown['upper'], unknown['known_coverage']), (0., 1., 0.))

    def test_fixed_nonuniform_weights(self):
        result = interval_bounds([.8, None, .2], ['a', 'b', 'c'], weights=[2., 1., 1.])
        self.assertAlmostEqual(result['lower'], .45)
        self.assertAlmostEqual(result['upper'], .70)
        self.assertAlmostEqual(result['known_coverage'], .75)

    def test_masking_cannot_create_new_dominance_exhaustively(self):
        ids = ['a', 'b', 'c']
        for left_values, right_values in (([.9, .8, .7], [.2, .3, .4]), ([.9, .1, .6], [.7, .7, .2]), ([0., 1., .2], [.3, .5, .4])):
            original = strict_preference(interval_bounds(left_values, ids), interval_bounds(right_values, ids))
            for mask in itertools.product((False, True), repeat=6):
                left = [None if mask[i] else value for i, value in enumerate(left_values)]
                right = [None if mask[i + 3] else value for i, value in enumerate(right_values)]
                decision = strict_preference(interval_bounds(left, ids), interval_bounds(right, ids))
                if decision != 'unresolved':
                    self.assertEqual(decision, original)

    def test_empty_observations_refused(self):
        with self.assertRaises(ValueError):
            interval_bounds([], [])

    def test_invalid_scores_refused(self):
        for score in (float('nan'), float('inf'), -.01, 1.01, True, '.5'):
            with self.subTest(score=score), self.assertRaises(ValueError):
                interval_bounds([score], ['s'])

    def test_invalid_weights_refused(self):
        for weights in ([-1., 2.], [0., 0.], [float('nan'), 1.], [float('inf'), 1.], [1.], [True, 1.], ['1', 1.]):
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                interval_bounds([.1, .2], ['a', 'b'], weights=weights)

    def test_mismatched_or_duplicate_spectrum_ids_refused(self):
        with self.assertRaises(ValueError):
            interval_bounds([.1, .2], ['s'])
        with self.assertRaises(ValueError):
            interval_bounds([.1, .2], ['s', 's'])

    def test_fingerprint_binds_order_and_ids(self):
        left = interval_bounds([.9, .9], ['a', 'b'])
        for ids in (['b', 'a'], ['a', 'different']):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                strict_preference(left, interval_bounds([.1, .1], ids))

    def test_fingerprint_binds_weights_and_objective(self):
        left = interval_bounds([.9, .9], ['a', 'b'])
        with self.assertRaises(ValueError):
            strict_preference(left, interval_bounds([.1, .1], ['a', 'b'], weights=[1., 2.]))
        with self.assertRaises(ValueError):
            strict_preference(left, interval_bounds([.1, .1], ['a', 'b'], objective_id='different_output'))

    def test_masking_does_not_change_comparison_fingerprint(self):
        full = interval_bounds([.9, .1], ['a', 'b'])
        masked = interval_bounds([.9, None], ['a', 'b'])
        self.assertEqual(full['comparison_fingerprint'], masked['comparison_fingerprint'])

    def test_mutated_fingerprint_payload_refused(self):
        left = interval_bounds([.9, .9], ['a', 'b'])
        right = interval_bounds([.1, .1], ['a', 'b'])
        right['spectrum_ids'] = ['a', 'other']
        with self.assertRaises(ValueError):
            strict_preference(left, right)

    def test_overlapping_or_equal_bounds_unresolved(self):
        self.assertEqual(strict_preference(interval_bounds([.8, None], ['a', 'b']),
            interval_bounds([.6, .6], ['a', 'b'])), 'unresolved')
        equal = interval_bounds([.5], ['a'])
        self.assertEqual(strict_preference(equal, equal), 'unresolved')

    def test_lower_only_comparison_is_not_preference(self):
        left = interval_bounds([.8, .8], ['a', 'b'])
        right = interval_bounds([.9, None], ['a', 'b'])
        self.assertGreater(left['lower'], right['lower'])
        self.assertEqual(strict_preference(left, right), 'unresolved')

    def test_numerical_boundary_tolerance_fixed(self):
        left = interval_bounds([.5 + 5e-13], ['a'])
        right = interval_bounds([.5], ['a'])
        self.assertEqual(strict_preference(left, right), 'unresolved')
        self.assertEqual(strict_preference(interval_bounds([.51], ['a']), right), 'left')

    def test_invalid_bound_payload_refused(self):
        left = interval_bounds([.8], ['a'])
        for lower, upper in ((.9, .2), (float('nan'), .5), (-.1, .5), (.5, 1.1)):
            bad = dict(left, lower=lower, upper=upper)
            with self.subTest(lower=lower, upper=upper), self.assertRaises(ValueError):
                strict_preference(left, bad)

    def test_objective_id_must_name_an_output(self):
        for name in ('', None, 12):
            with self.subTest(name=name), self.assertRaises(ValueError):
                interval_bounds([.5], ['s'], objective_id=name)


if __name__ == '__main__':
    unittest.main()
