from fractions import Fraction
import unittest

import sympy as sp

from penalty import (X, Z, authorize_trace, boundary_events, compact_polynomial,
                     no_collision, station)


class Controls(unittest.TestCase):
    def test_rank_one_exit_and_unit_penalty_normalization(self):
        M, R = sp.diag(-X, 2), sp.Matrix([1, 0])
        F = compact_polynomial(M, R)
        self.assertEqual(sp.expand(F), 2*(X*Z+Z-1))
        left, result = boundary_events(F, M, R)
        self.assertEqual(left, [])
        event, = result
        self.assertEqual(event['kind'], 'exit')
        self.assertEqual(event['rank'], 1)
        self.assertEqual(event['before'], (1, 0, 1))
        self.assertEqual(event['after'], (0, 0, 2))
        self.assertAlmostEqual(event['alpha_approx'], 2, places=10)
        certificate = no_collision(F)
        self.assertTrue(certificate['proved'])
        self.assertEqual(station(F, M, R, sp.S.One)['events'][0]['rank'], 1)
        self.assertEqual(station(F, M, R, sp.S.Zero)['events'], [])
        self.assertEqual(station(F, M, R, sp.Rational(1, 2))['status'], 'boundary_station')

    def test_fold_and_boundary_do_not_authorize_trace(self):
        F = X**2 - 4*(Z-sp.Rational(1, 2))
        certificate = no_collision(F, max_boxes=127, max_depth=12)
        self.assertFalse(certificate['proved'])
        self.assertTrue(certificate['unresolved'])
        # This real boundary zero is not evidence of ancestry across the fold.
        boundary = [{'kind': 'exit', 'rank': 1, 'z_lo': '749/1000', 'z_hi': '751/1000'}]
        with self.assertRaisesRegex(ValueError, 'no-collision'):
            authorize_trace(certificate, boundary, [])

    def test_root_outside_window(self):
        F = X-sp.Integer(2)
        certificate = no_collision(F, bounds=(Fraction(-3), Fraction(1), Fraction(0), Fraction(1)))
        self.assertTrue(certificate['proved'])
        self.assertEqual(certificate['discharged_by_value'], 1)

    def test_exact_z_station_polynomial(self):
        M, R = sp.diag(-X, 2), sp.Matrix([1, 0])
        F = compact_polynomial(M, R)
        event, = station(F, M, R, sp.Rational(2, 3))['events']
        self.assertAlmostEqual(event['x_approx'], .5, places=10)
        self.assertEqual(event['at'], (0, 1, 1))
