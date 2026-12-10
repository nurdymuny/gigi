"""Numerical ranking policy: fixed before the next private run; no query labels."""
import unittest
from unittest.mock import patch

import numpy as np
import m5_submission as M
import run_m5 as R


class TieTests(unittest.TestCase):
    def assert_ulp_fixture(self):
        base = 1.571122274308101
        low, high = np.nextafter(base, -np.inf), np.nextafter(base, np.inf)
        for d in ([low, high, .5], [high, low, .5]):
            s = np.column_stack((np.zeros(3), d))
            order, fallback = M.rank(s, [1., 2., 0.], identities=['a', 'b', 'c'])
            self.assertEqual(order.tolist(), [2, 1, 0])
            self.assertFalse(fallback)

    def test_roundoff_does_not_override_baseline_tiebreak(self):
        self.assert_ulp_fixture()

    def test_removing_quantization_breaks_roundoff_fixture(self):
        with patch.object(M, 'distance_keys', side_effect=lambda d: np.asarray(d)):
            with self.assertRaises(AssertionError):
                self.assert_ulp_fixture()

    def test_resolved_distance_wins_over_baseline(self):
        s = np.array([[0., 1. + 1e-10], [0., 1.]])
        order, _ = M.rank(s, [100., -100.], identities=['a', 'b'])
        self.assertEqual(order.tolist(), [1, 0])

    def test_identity_resolves_exact_double_tie_under_permutation(self):
        for ids in (['b', 'a'], ['a', 'b']):
            order, _ = M.rank(np.ones((2, 2)), [0., 0.], identities=ids)
            self.assertEqual([ids[i] for i in order], ['a', 'b'])

    def test_fallback_matches_baseline_identity_order(self):
        order, fallback = M.rank(np.full((3, 2), np.nan), [2., 3., 3.], identities=['c', 'b', 'a'])
        self.assertEqual(order.tolist(), [2, 1, 0])
        self.assertTrue(fallback)

    def test_raw_distances_are_not_modified(self):
        s = np.array([[0., 1. + 2e-16], [0., 1.]])
        before = s.copy()
        M.rank(s, [1., 2.], identities=['a', 'b'])
        np.testing.assert_array_equal(s, before)

    def test_fixed_grid_is_not_a_pairwise_tolerance_comparator(self):
        # Values straddling a bucket boundary remain distinguishable. No claim of
        # universal perturbation invariance is made at quantization boundaries.
        keys = M.distance_keys(np.array([1. + .49e-12, 1. + .51e-12]))
        self.assertLess(keys[0], keys[1])

    def test_fusion_uses_declared_orders_and_baseline_breaks_equal_sums(self):
        self.assertEqual(R.fuse_orders(np.array([0, 1, 2]), np.array([2, 1, 0])).tolist(), [0, 1, 2])
        self.assertEqual(R.fuse_orders(np.array([0, 1, 2]), np.array([1, 2, 0])).tolist(), [1, 0, 2])


if __name__ == '__main__':
    unittest.main()
