"""Planted ranking controls only; no real measurements or labels are loaded."""
import unittest
import numpy as np

from ranking import (Dataset, candidate_matrix, center_and_scale, choose,
                     evaluate_full_candidates, fit_rank, predict_saved,
                     validate_layout, validate_partition)


def planted():
    groups = [dict(key=f'true{i}', candidates=[f'wrong{i}', f'true{i}']) for i in range(24)]
    data = Dataset(groups, [2] * 24, np.zeros(48))
    rich = np.zeros((48, 38))
    fingerprint = np.zeros((48, 4))
    fingerprint[1::2, 0] = 1.
    fingerprint[1::2, 3] = .25
    return data, rich, fingerprint


class RankingTests(unittest.TestCase):
    def test_fingerprint_reaches_fitted_ranking(self):
        data, rich, fp = planted()
        matrix = candidate_matrix(rich, fp, 'fingerprint')
        fit = fit_rank(data, matrix, data.baseline, list(range(16)), list(range(16, 24)), [True] * 24, .1)
        for i in range(16, 24):
            self.assertGreater(fit['scores'][2*i+1], fit['scores'][2*i] + .1)
        base = fit_rank(data, candidate_matrix(rich, fp, 'rich'), data.baseline,
                        list(range(16)), list(range(16, 24)), [True] * 24, .1)
        np.testing.assert_array_equal(base['scores'][32:], np.zeros(16))

    def test_rich_baseline_excludes_fingerprint(self):
        _, rich, fp = planted()
        fp *= 100
        np.testing.assert_array_equal(candidate_matrix(rich, fp, 'rich'), rich)
        active = candidate_matrix(rich, fp, 'fingerprint')
        np.testing.assert_array_equal(active[:, :38], rich)
        np.testing.assert_array_equal(active[:, 38:], fp)

    def test_scale_uses_training_queries_only(self):
        data, rich, fp = planted()
        matrix = candidate_matrix(rich, fp, 'fingerprint')
        before = center_and_scale(data, matrix, list(range(16)), [True]*24)[1]
        matrix[32:] *= 1e6
        after = center_and_scale(data, matrix, list(range(16)), [True]*24)[1]
        np.testing.assert_array_equal(before, after)

    def test_unavailable_query_keeps_exact_baseline(self):
        data, rich, fp = planted()
        matrix = candidate_matrix(rich, fp, 'fingerprint')
        baseline = np.tile([.11, -.03], 24)
        available = [True]*23 + [False]
        fit = fit_rank(data, matrix, baseline, list(range(16)), list(range(16, 24)), available, .1)
        self.assertGreater(fit['scores'][45], fit['scores'][44])
        np.testing.assert_array_equal(fit['scores'][-2:], baseline[-2:])
        model = dict(zero=False, scale=fit['scale'], coefficients=fit['coefficients'])
        replay = predict_saved(data, matrix, baseline, list(range(16, 24)), available, model)
        np.testing.assert_array_equal(replay[32:], fit['scores'][32:])

    def test_zero_correction_wins_exact_selection_tie(self):
        options = [dict(zero=False, mrr=.7, penalty=10.), dict(zero=True, mrr=.7)]
        self.assertTrue(choose(options)['zero'])

    def test_nonzero_tie_uses_stronger_penalty(self):
        options = [dict(zero=False, mrr=.7, penalty=.1), dict(zero=False, mrr=.7, penalty=10.)]
        self.assertEqual(choose(options)['penalty'], 10.)

    def test_partition_refuses_fresh_identity(self):
        with self.assertRaisesRegex(ValueError, 'fresh identity'):
            validate_partition(['a', 'b'], ['sealed'], ['a'], ['sealed'])

    def test_partition_refuses_train_test_overlap(self):
        with self.assertRaisesRegex(ValueError, 'overlap'):
            validate_partition(['a', 'b'], ['b'], ['a'], [])

    def test_fit_refuses_external_training_overlap(self):
        data, rich, fp = planted()
        with self.assertRaisesRegex(ValueError, 'overlap'):
            fit_rank(data, candidate_matrix(rich, fp, 'fingerprint'), data.baseline, [0, 1], [1], [True]*24, .1)

    def test_candidate_layout_cannot_drop_a_decoy(self):
        data, rich, fp = planted()
        malformed = Dataset(data.groups, [2]*23 + [1], np.zeros(47))
        with self.assertRaisesRegex(ValueError, 'candidate'):
            validate_layout(malformed, np.zeros((47, 42)), [True]*24)

    def test_rank_26_is_not_scored_as_recall_at_25(self):
        candidates = [f'c{i:02d}' for i in range(25)] + ['truth']
        data = Dataset([dict(key='truth', candidates=candidates)], [26], np.zeros(26))
        scores = np.arange(26., 0., -1)
        self.assertEqual(evaluate_full_candidates(data, scores, [0]), {'truth': 0.})

    def test_nonfinite_features_are_refused(self):
        _, rich, fp = planted()
        fp[0, 0] = np.nan
        with self.assertRaisesRegex(ValueError, 'finite'):
            candidate_matrix(rich, fp, 'fingerprint')

    def test_fortran_order_replay_matches_fitter(self):
        data, rich, fp = planted()
        matrix = np.asfortranarray(candidate_matrix(rich, fp, 'fingerprint'))
        rng = np.random.default_rng(627)
        matrix[:, 2:7] = rng.normal(size=(48, 5))
        fit = fit_rank(data, matrix, data.baseline, list(range(16)), list(range(16,24)), [True]*24, .1)
        replay = predict_saved(data, matrix, data.baseline, list(range(16,24)), [True]*24,
                               dict(zero=False, scale=fit['scale'], coefficients=fit['coefficients']))
        np.testing.assert_array_equal(replay[32:], fit['scores'][32:])


if __name__ == '__main__':
    unittest.main()
