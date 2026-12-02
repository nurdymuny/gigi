import unittest
import numpy as np

from audit import certify, curvature, moments, recurrence, segment, spans


def circle(turns=1, center=0, radius=0.3):
    return center + radius * np.exp(2j*np.pi*np.linspace(0, turns, 101))


def judge(z, error=0.0, times=None, traces=(1, 1)):
    return certify(z, np.full(len(z), error), np.arange(len(z)) if times is None else times, traces)


class AxisGate(unittest.TestCase):
    def test_odd(self):
        self.assertEqual(judge(circle())['winding'], 1)
        self.assertTrue(judge(circle())['reverses'])

    def test_backward(self):
        self.assertEqual(judge(circle(-1))['winding'], -1)

    def test_even(self):
        self.assertEqual(judge(circle(2))['winding'], 2)
        self.assertFalse(judge(circle(2))['reverses'])

    def test_offset(self):
        self.assertEqual(judge(circle(center=.5))['winding'], 0)

    def test_round(self):
        self.assertEqual(judge(np.zeros(101, complex))['status'], 'axis unresolved')

    def test_missing_frame(self):
        z = circle()
        self.assertEqual(judge(np.delete(z, 19), times=np.delete(np.arange(101), 19))['status'], 'frame gap')
        self.assertEqual(spans([True, False, True]), [(0, 1), (2, 3)])

    def test_edge_crosses_origin(self):
        z = np.array([.25, -.25, -.25+.001j, .25])
        self.assertEqual(judge(z)['status'], 'axis unresolved')

    def test_alias(self):
        self.assertEqual(judge(circle()[::25])['status'], 'large phase step')

    def test_uncertainty(self):
        self.assertEqual(judge(circle(radius=.05), error=.04)['status'], 'axis unresolved')

    def test_false_return(self):
        self.assertEqual(judge(circle(), traces=(1, 1.2))['status'], 'trace mismatch')
        self.assertEqual(judge(circle()*np.linspace(1, 1.3, 101))['status'], 'endpoint mismatch')

    def test_actual_crossing_selection(self):
        z = circle(3) * np.exp(-.1j)
        candidates = list(recurrence(z, np.zeros(len(z)), np.ones(len(z)), np.ones(len(z), bool)))
        self.assertEqual([x['winding'] for x in candidates], [1, 1])
        self.assertTrue(all(0 < x['start_frame'] < x['end_frame'] < len(z) for x in candidates))
        backwards = list(recurrence(z[::-1], np.zeros(len(z)), np.ones(len(z)), np.ones(len(z), bool)))
        self.assertEqual([x['winding'] for x in backwards], [-1, -1])

    def test_moments_and_loss_of_axis(self):
        m = np.zeros((40, 60), bool)
        m[6:10, 10:19] = True
        base = moments(m)
        self.assertAlmostEqual(moments(np.roll(m, 9, axis=0))['w'].real, base['w'].real)
        # Integer grid rotation exchanges both diagonal entries exactly.
        self.assertAlmostEqual(moments(m.T)['w'].real, -base['w'].real)
        self.assertTrue(np.isclose(moments(m, pixel_size=2)['w'], base['w']))
        m[6:10, 14:19] = False
        self.assertEqual(moments(m)['w'], 0)

    def test_segmentation(self):
        image = np.zeros((60, 60), np.uint8)
        image[20:32, 10:44] = 175
        image[22, 18] = 0
        self.assertEqual(segment(image, 100).sum(), 408)
        image = np.roll(image, -20, axis=0)
        self.assertIsNone(segment(image, 100))

    def test_curvature(self):
        self.assertAlmostEqual(curvature(circle(), 10)[50], 1/.3)
        self.assertAlmostEqual(curvature(circle(-1), 10)[50], -1/.3)
        self.assertTrue(np.isnan(curvature(np.ones(20), 3)).all())

    def test_curvature_does_not_bridge_hidden_gap(self):
        z = circle()
        z[49] = complex(np.nan)
        self.assertTrue(np.isnan(curvature(z, 4)[50]))

    def test_normal_slice_and_displaced_round_point(self):
        u, b = .5, 1.

        def measured(z, v):
            x, y, r, s = z.real, z.imag, v.real, v.imag
            q = np.array([[.5, r, s], [u*r, b+x, y], [u*s, y, b-x]])
            g = q @ q.T
            return g[1, 1]-g[2, 2]+2j*g[1, 2]

        v = .5+.25j
        target = -u**2*v**2/(4*b)
        self.assertAlmostEqual(measured(.125-.07j, v), 4*b*(.125-.07j)+u**2*v**2)
        self.assertAlmostEqual(measured(target, v), 0)
        self.assertEqual(judge(np.array([measured(z, v) for z in circle(radius=.07)]))['winding'], 1)
        self.assertEqual(judge(np.array([measured(z, v) for z in circle(radius=.01)]))['winding'], 0)
        self.assertEqual(judge(np.array([measured(0, v) for v in circle(radius=.6)]))['winding'], 2)


if __name__ == '__main__':
    unittest.main()
