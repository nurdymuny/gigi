import unittest

import sympy as sp

from slice_audit import X, audit, bordered_count, nullspace_count


class SliceControls(unittest.TestCase):
    def test_a_gauge_only_zero_does_not_pass_the_slice(self):
        R = sp.Matrix([1, 0])
        self.assertEqual(bordered_count(sp.diag(-1, 2), R, 0), (0, 0, 1))
        result = audit(sp.diag(X, 2), R, 0, -1, 1)
        self.assertEqual(result['events'], [])

    def test_moving_gauge_range_not_frozen_at_the_centre(self):
        result = audit(sp.diag(2, -1), sp.Matrix([1, X]), 1, -2, 2)
        self.assertEqual([e['kind'] for e in result['events']], ['floor_loss', 'floor_gain'])
        self.assertAlmostEqual(result['events'][0]['approx'], -2**.5, places=10)
        self.assertAlmostEqual(result['events'][1]['approx'], 2**.5, places=10)

    def test_nullspace_shift_uses_the_physical_gram_matrix(self):
        R = sp.Matrix([1, 2])
        self.assertEqual(bordered_count(sp.diag(2, 2), R, 3), (1, 0, 0))
        self.assertEqual(nullspace_count(sp.diag(2, 2), R, 3), (1, 0, 0))

    def test_refuse_rank_deficiency_at_witness(self):
        with self.assertRaisesRegex(ValueError, 'gauge rank'):
            bordered_count(sp.eye(3), sp.Matrix([[1, 2], [2, 4], [0, 0]]), 0)

    def test_refuse_multiple_physical_root(self):
        with self.assertRaisesRegex(ValueError, 'nonsimple'):
            audit(sp.diag(X**2, 2), sp.Matrix([0, 1]), 0, -1, 1)

    def test_separate_conjugate_and_common_rational_root(self):
        result = audit(sp.diag(X, X-sp.sqrt(3), 2), sp.Matrix([0, 0, 1]), 0, -2, 2)
        roots = [e['approx'] for e in result['events']]
        self.assertEqual(len(roots), 2)
        self.assertAlmostEqual(roots[0], 0, places=10)
        self.assertAlmostEqual(roots[1], 3**.5, places=10)
        self.assertEqual(len(result['rejected_conjugates']), 1)

    def test_refuse_physical_zero_at_window_end(self):
        with self.assertRaisesRegex(ValueError, 'endpoint'):
            audit(sp.diag(X, 2), sp.Matrix([0, 1]), 0, 0, 1)
