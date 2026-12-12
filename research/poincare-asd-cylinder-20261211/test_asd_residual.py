import math
import unittest

from asd_residual import TS, derivative, diagonal, flow, read_paths, tangent_score


class Controls(unittest.TestCase):
    def test_derivative_uses_nonuniform_ordinates(self):
        x = (.05, .18, .4, .51, .93)
        y = [v**4 - v**3 + 2*v for v in x]
        self.assertAlmostEqual(derivative(x, y), 4*x[2]**3 - 3*x[2]**2 + 2, places=13)

    def test_round_flow_and_reversal(self):
        # lambda' = -2 lambda (1-lambda), with s = -lambda.
        for value in (.2, .5, .8):
            good = tangent_score(1., diagonal(value, value), diagonal(-1., -1.))
            bad = tangent_score(1., diagonal(value, value), diagonal(1., 1.))
            self.assertAlmostEqual(good['speed'], 2*value*(1-value), places=14)
            self.assertAlmostEqual(bad['speed'], -good['speed'], places=14)
            self.assertLess(good['relative'], 1e-14)
            self.assertLess(bad['relative'], 1e-14)
            self.assertTrue(good['forward'])
            self.assertFalse(bad['forward'])

    def test_anisotropic_field_and_metric(self):
        self.assertEqual(flow(4., diagonal(.5, .25)), diagonal(-7/4, -1/8))
        wrong = tangent_score(4., diagonal(.5, .5), diagonal(-1., -1.))
        self.assertAlmostEqual(wrong['speed'], 1/3, places=14)
        self.assertAlmostEqual(wrong['relative'], math.sqrt(1/3), places=14)
        self.assertTrue(wrong['forward'])
        with self.assertRaisesRegex(ValueError, 'vanishing'):
            tangent_score(4., diagonal(1., 1.), diagonal(-1., -1.))

    def test_path_rows_require_complete_and_monotone_samples(self):
        rows = [dict(t=t, a=i/10, b=i/11, kind='path') for t in TS for i in range(1, 8)]
        rows.append(dict(kind='grid'))
        self.assertEqual(len(read_paths({'rows': rows})[1.]), 7)
        with self.assertRaisesRegex(ValueError, 'seven'):
            read_paths({'rows': rows[1:]})
        rows[0]['b'] = .95
        with self.assertRaisesRegex(ValueError, 'monotone'):
            read_paths({'rows': rows})


if __name__ == '__main__':
    unittest.main()
