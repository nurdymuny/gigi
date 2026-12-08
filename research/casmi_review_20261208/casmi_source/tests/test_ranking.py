import unittest
import numpy as np
from casmi.ranking import (canonical_identity, require_excluded, pair_rows,
                           fit_scaler, expand_context, mass_candidates, stable_rank, independent_columns)


class RankingContracts(unittest.TestCase):
    def test_remove_redundancy_but_keep_near_collinearity(self):
        e = np.eye(4)
        x = np.column_stack([e[:, 0], e[:, 1], e[:, 0] + e[:, 1], e[:, 0] + 1e-8 * e[:, 2], np.zeros(4)])
        self.assertEqual(independent_columns(x).tolist(), [0, 1, 3])
        self.assertGreater(np.linalg.cond(x[:, [0, 1, 3]]), 1e6)

    def test_stereo_removed_before_tautomers(self):
        a = 'C=C(C)C1CCC2CCC(=O)C=C2C1'
        b = 'C=C(C)[C@@H]1CCC2CCC(=O)C=C2C1'
        self.assertEqual(canonical_identity(a), canonical_identity(b))
        self.assertNotEqual(canonical_identity('CCO'), canonical_identity('COC'))

    def test_pretraining_alias_refused(self):
        with self.assertRaisesRegex(ValueError, 'pretraining'):
            require_excluded({'a': 'canonical_A'}, {'different_raw_id': 'canonical_A'})
        require_excluded({'a': 'canonical_A'}, {'b': 'canonical_B'})

    def test_group_weight_not_row_weight(self):
        groups = [(np.array([[2., 0.], [0., 0.]]), [True, False]),
                  (np.array([[2., 0.], [0., 0.], [0., 1.], [0., 2.]]), [True, False, False, False])]
        x, y, owners = pair_rows(groups, max_negatives=8)
        self.assertAlmostEqual(float((y[owners == 0] ** 2).sum()), 1.)
        self.assertAlmostEqual(float((y[owners == 1] ** 2).sum()), 1.)
        self.assertEqual(x.shape, (4, 2))

    def test_scaler_fits_training_only(self):
        train = np.array([[3., 0.], [4., 2.]])
        scale = fit_scaler(train)
        test = np.array([[1000., 100.]])
        np.testing.assert_array_equal(scale, [5., 2.])
        np.testing.assert_array_equal(test / scale, [[200., 50.]])

    def test_context_changes_relative_scores(self):
        x = np.array([[1., 0.], [0., 1.]])
        hot = expand_context(x, [1., 0.])
        cold = expand_context(x, [0., 1.])
        w = np.array([0., 0., 1., -1., -1., 1.])
        self.assertGreater(float((hot[0] - hot[1]) @ w), 0.)
        self.assertLess(float((cold[0] - cold[1]) @ w), 0.)

    def test_candidate_window_uses_measurement(self):
        masses = np.array([100., 100.0009, 100.002])
        np.testing.assert_array_equal(mass_candidates(masses, [100.], ppm=10.), [0, 1])
        np.testing.assert_array_equal(mass_candidates(masses, [100.002], ppm=10.), [2])
        self.assertEqual(len(mass_candidates(masses, [], ppm=10.)), 0)

    def test_ties_do_not_look_at_truth(self):
        self.assertEqual(stable_rank([2., 2., 1.], ['b', 'a', 'c']), [1, 0, 2])


if __name__ == '__main__':
    unittest.main()
