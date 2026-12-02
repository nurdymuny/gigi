import unittest
import numpy as np

from observer import half_circle, inspect, view


class Observer(unittest.TestCase):
    def setUp(self):
        self.h = .32
        self.points = half_circle(self.h)

    def test_odd_while_open(self):
        x = inspect(self.points, view(0))
        self.assertEqual(x['projected'], 'odd return')
        self.assertAlmostEqual(x['spatial_gap_deg'], np.degrees(2*np.arcsin(self.h)))

    def test_even_same_open_motion(self):
        a = inspect(self.points, view(0))
        b = inspect(self.points, view(80))
        self.assertEqual(b['projected'], 'even return')
        self.assertEqual(b['spatial_gap_deg'], a['spatial_gap_deg'])

    def test_exact_threshold_is_not_a_parity(self):
        self.assertEqual(inspect(self.points, view(np.degrees(np.arccos(self.h))))['projected'],
                         'axis unresolved')

    def test_closed_odd_survives_two_valid_views(self):
        n = half_circle(0)
        for angle in (0, 80):
            x = inspect(n, view(angle))
            self.assertEqual(x['projected'], 'odd return')
            self.assertAlmostEqual(x['spatial_gap_deg'], 0.)
        self.assertEqual(inspect(n, view(90))['projected'], 'axis unresolved')

    def test_projector_matches_basis(self):
        ns = self.points; axes = view(63)
        normal = np.cross(axes[:,0],axes[:,1])
        self.assertLess(np.max(np.abs(ns@axes@axes.T - ns@(np.eye(3)-np.outer(normal, normal)))),1.e-14)

    def test_no_parity_for_a_nonreturn(self):
        self.assertEqual(inspect(self.points[:-80], view(0))['projected'], 'open projection')


if __name__ == '__main__':
    unittest.main()
