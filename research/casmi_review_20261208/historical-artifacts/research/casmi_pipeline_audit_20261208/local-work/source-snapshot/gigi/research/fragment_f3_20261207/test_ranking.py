"""Planted end-to-end F3 ranking checks; no competition data is loaded."""
import unittest
import numpy as np
from run_ranking import (Dataset, candidate_matrix, fit_rank, predict_saved,
                         validate_partition, center_and_scale, choose)


def planted():
    groups = [dict(key=f'true{i}', candidates=[f'wrong{i}', f'true{i}']) for i in range(24)]
    data = Dataset(groups, [2] * 24, np.zeros(48))
    matrix = np.zeros((48, 38))
    # All eight mean summaries coincide. Only retained within-spectrum relation
    # variation (column 16) and energy response (column 28) distinguish identities.
    matrix[1::2, 16] = 1.
    matrix[1::2, 28] = .5
    return data, matrix


class RankingTests(unittest.TestCase):
    def test_retained_relation_pattern_reaches_fitted_ranker(self):
        data, raw = planted()
        rich = candidate_matrix(raw, 'rich')
        result = fit_rank(data, rich, data.baseline, list(range(16)), list(range(16, 24)), [True] * 24, .1)
        for i in range(16, 24):
            self.assertGreater(result['scores'][2 * i + 1], result['scores'][2 * i] + .1)
        mean = fit_rank(data, candidate_matrix(raw, 'mean'), data.baseline,
                        list(range(16)), list(range(16, 24)), [True] * 24, .1)
        np.testing.assert_array_equal(mean['scores'][32:], np.zeros(16))

    def test_energy_ablation_really_removes_energy_signal(self):
        data, raw = planted()
        raw[:, 16] = 0.
        active = fit_rank(data, candidate_matrix(raw, 'rich'), data.baseline,
                          list(range(16)), list(range(16, 24)), [True] * 24, .1)
        removed = fit_rank(data, candidate_matrix(raw, 'rich_noenergy'), data.baseline,
                           list(range(16)), list(range(16, 24)), [True] * 24, .1)
        self.assertGreater(active['scores'][33], active['scores'][32] + .1)
        np.testing.assert_array_equal(removed['scores'][32:], np.zeros(16))

    def test_unary_control_excludes_relationship_columns(self):
        _, raw = planted()
        raw[1::2, 8] = 7.  # Mean root topology is relational too.
        self.assertEqual(candidate_matrix(raw, 'rich', unary=True).shape, (48, 14))
        np.testing.assert_array_equal(candidate_matrix(raw, 'rich', unary=True), np.zeros((48, 14)))

    def test_saved_replay_keeps_unavailable_baseline(self):
        data, raw = planted()
        baseline = np.tile([.11, -.03], 24)
        available = [True] * 23 + [False]
        fitted = fit_rank(data, candidate_matrix(raw, 'rich'), baseline,
                          list(range(16)), list(range(16, 24)), available, .1)
        model = dict(zero=False, scale=fitted['scale'], coefficients=fitted['coefficients'])
        replay = predict_saved(data, raw, baseline, list(range(16, 24)), available, model)
        np.testing.assert_array_equal(replay[32:], fitted['scores'][32:])
        np.testing.assert_array_equal(replay[-2:], baseline[-2:])

    def test_split_guard_rejects_fresh_identity(self):
        with self.assertRaisesRegex(ValueError, 'fresh identity'):
            validate_partition(['a', 'b'], ['sealed'], ['a'], ['sealed'])

    def test_split_guard_rejects_training_external_overlap(self):
        with self.assertRaisesRegex(ValueError, 'overlap'):
            validate_partition(['a', 'b'], ['b'], ['a'], [])

    def test_scale_cannot_read_external_values(self):
        data, raw = planted()
        before = center_and_scale(data, raw, list(range(16)), [True] * 24)[1]
        raw[32:] *= 10000
        after = center_and_scale(data, raw, list(range(16)), [True] * 24)[1]
        np.testing.assert_array_equal(before, after)

    def test_identical_selection_ties_choose_baseline(self):
        self.assertTrue(choose([dict(zero=False, mrr=.7, penalty=10., kappa=.5), dict(zero=True, mrr=.7)])['zero'])

    def test_nonfinite_features_are_refused(self):
        _, raw = planted()
        raw[0, 20] = np.nan
        with self.assertRaisesRegex(ValueError, 'finite'):
            candidate_matrix(raw, 'rich')


if __name__ == '__main__':
    unittest.main()
