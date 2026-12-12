from math import sqrt
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

import asd_timed_t3_tight as tight


class TightControls(unittest.TestCase):
    def test_one_call_with_original_geometry_and_frozen_tolerances(self):
        stub = SimpleNamespace(status=1, t_events=[[1.]], t=[0., 1.])
        with patch.object(tight, 'solve_ivp', return_value=stub) as solver:
            self.assertIs(tight.solve_tight_t3(), stub)
            solver.assert_called_once()
        (rhs, span, start), settings = solver.call_args
        self.assertEqual(span, [0, 500])
        self.assertEqual(settings['method'], 'DOP853')
        self.assertEqual(settings['rtol'], 3e-14)
        self.assertEqual(settings['atol'], 3e-16)
        self.assertIs(settings['dense_output'], True)
        event = settings['events']
        self.assertIs(event.terminal, True)
        self.assertFalse(hasattr(event, 'direction'))
        self.assertEqual(event(0., (-1e-6, 0.)), 0.)
        ratio = (sqrt(33)+3)/12
        expected = 1 - np.array([1., ratio])*(1e-6/sqrt(1 + ratio**2))
        np.testing.assert_allclose(start, expected, rtol=0, atol=2e-16)
        np.testing.assert_allclose(rhs(0., (.75, .5)), [-sqrt(3), -.25/sqrt(3)], rtol=1e-15, atol=0.)

    def test_relative_cutoff_does_not_exclude_absolute_scores(self):
        rows = [dict(field_norm=1e-6, absolute=1.5e-9, relative=.0015),
                dict(field_norm=1e-5, absolute=1e-11, relative=1e-6)]
        result = tight.summarize(rows)
        self.assertIs(result['worst_absolute'], rows[0])
        self.assertIs(result['worst_gated_relative'], rows[1])
        self.assertIs(result['worst_ungated_relative'], rows[0])
        self.assertEqual(result['gates'], {'absolute': False, 'relative': True})


if __name__ == '__main__':
    unittest.main()
