import unittest

from asd_timed_t3 import evaluate, evaluate_piece, timed_score


class TimedControls(unittest.TestCase):
    def test_dense_value_derivative_and_clipped_step(self):
        # y = y0 + F0*x + F1*x*(1-x) + F2*x^2*(1-x), x=(tau-2)/2.
        piece = {'t_old': 2., 'h': 2., 'y_old': [10., 11.],
                 'F': [[2., -1.], [3., 4.], [-2., 5.]] + [[0., 0.]]*4}
        dense = {'breakpoints': [2., 2.5], 'segments': [piece]}
        for tau in (2., 2.25, 2.5):
            x = (tau-2)/2
            value, slope = evaluate_piece(piece, tau)
            self.assertEqual(evaluate(dense, tau), (0, value, slope))
            for y0, c, d, e, actual, rate in zip(piece['y_old'], *piece['F'][:3], value, slope):
                self.assertAlmostEqual(actual, y0 + c*x + d*x*(1-x) + e*x*x*(1-x), places=14)
                self.assertAlmostEqual(rate, (c + d*(1-2*x) + e*(2*x-3*x*x))/2, places=14)
        with self.assertRaisesRegex(ValueError, 'saved time interval'):
            evaluate(dense, 2.75)

    def test_timed_residual_detects_wrong_speed(self):
        a = .375
        rate = -2*a*(1-a)
        correct = timed_score(1., (a, a), (rate, rate))
        wrong = timed_score(1., (a, a), (2*rate, 2*rate))
        self.assertAlmostEqual(correct['relative'], 0., places=14)
        self.assertAlmostEqual(wrong['relative'], 1., places=14)
        self.assertAlmostEqual(wrong['absolute'], abs(rate)*3**.5, places=14)


if __name__ == '__main__':
    unittest.main()
