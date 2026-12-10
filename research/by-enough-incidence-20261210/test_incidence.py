import unittest

import sympy as sp

from incidence import X, analyze, direct_inertia, inertia, sector0


class Controls(unittest.TestCase):
    def test_ground_handoff(self):
        report = analyze(sp.diag(X, 2), -1, 1)
        self.assertEqual(report['cells'][0]['inertia'], (1, 0, 1))
        self.assertEqual(report['cells'][1]['inertia'], (0, 0, 2))
        self.assertEqual(report['events'][0]['at'], (0, 1, 1))
        self.assertEqual(report['events'][0]['kind'], 'floor_gain')

    def test_excited_crossing(self):
        report = analyze(sp.diag(X, -2, 3), -1, 1)
        event, = report['events']
        self.assertEqual(event['at'], (1, 1, 1))
        self.assertEqual(event['kind'], 'excited_tie')

    def test_double_root_refused(self):
        with self.assertRaisesRegex(ValueError, 'squarefree'):
            analyze(sp.diag(X, X), -1, 1)

    def test_conjugate_is_not_a_root(self):
        report = analyze(sp.Matrix([[X - sp.sqrt(3)]]), -2, 2)
        event, = report['events']
        self.assertGreater(sp.Rational(event['lo']), 1)
        self.assertLess(sp.Rational(event['hi']), 2)
        conjugate, = report['rejected_conjugates']
        self.assertLess(sp.Rational(conjugate['hi']), -1)

    def test_zero_and_two_by_two_pivot(self):
        matrix = sp.Matrix([[0, 2, 0], [2, 0, 0], [0, 0, 0]])
        self.assertEqual(inertia(matrix), (1, 1, 1))
        self.assertEqual(direct_inertia(matrix), (1, 1, 1))

    def test_refuse_non_symmetric_and_root_at_window_end(self):
        with self.assertRaisesRegex(ValueError, 'symmetric'):
            analyze(sp.Matrix([[0, X], [0, 0]]), -1, 1)
        with self.assertRaisesRegex(ValueError, 'endpoint'):
            analyze(sp.Matrix([[X]]), 0, 1)


class KnownHandoff(unittest.TestCase):
    def test_published_cubic_and_known_handoff(self):
        report = sector0()
        event, = report['events']
        self.assertEqual(event['at'], (0, 1, 1))
        self.assertEqual(event['kind'], 'floor_gain')
        self.assertEqual(report['witnesses'][0]['inertia'], (1, 0, 1))
        self.assertEqual(report['witnesses'][1]['inertia'], (0, 0, 2))
        self.assertTrue(report['published_cubic_exact'])
