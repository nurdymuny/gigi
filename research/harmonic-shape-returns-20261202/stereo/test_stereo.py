import unittest
import numpy as np

from paired import sync_scores, camera_block, fit_window


def synthetic(height=0, rotations=.5, size=61):
    angles = np.linspace(.21, .21+rotations*2*np.pi, size)
    r = np.sqrt(1-height**2)
    n = np.column_stack((r*np.cos(angles), r*np.sin(angles), np.full(size,height)))
    return n, camera_block(n[:, [0,1]]), camera_block(n[:, [0,2]])


class Gates(unittest.TestCase):
    def test_synchronized(self):
        x = np.random.default_rng(8).normal(size=240)
        self.assertTrue(sync_scores(x,x)['pass'])

    def test_shifted(self):
        x = np.random.default_rng(8).normal(size=240)
        audit = sync_scores(x,np.roll(x,1))
        self.assertFalse(audit['pass'])
        self.assertEqual(audit['blocks'][0]['best'], 1)

    def test_midstream_slip(self):
        x = np.random.default_rng(8).normal(size=240)
        y = x.copy(); y[90:170] = np.roll(y[90:170],-1)
        self.assertFalse(sync_scores(x,y)['pass'])

    def test_constant_lag_is_unresolved(self):
        self.assertFalse(sync_scores(np.zeros(240),np.zeros(240))['pass'])

    def test_half_turn_is_odd(self):
        _, a,b = synthetic()
        self.assertEqual(fit_window(a,b,0,60)['status'], 'odd return')

    def test_half_turn_might_be_open(self):
        _, a,b = synthetic(height=.32)
        result = fit_window(a,b,0,60)
        self.assertEqual(result['status'], 'open in 3D')
        self.assertAlmostEqual(result['line_deg'], np.rad2deg(2*np.arcsin(.32)), places=8)

    def test_full_turn_is_even(self):
        _, a,b = synthetic(height=.32,rotations=1)
        self.assertEqual(fit_window(a,b,0,60)['status'], 'even return')

    def test_missing_refuses(self):
        _, a,b = synthetic()
        b[20] = np.nan
        self.assertEqual(fit_window(a,b,0,60)['status'], 'missing paired silhouette')

    def test_fast_path_refuses(self):
        _, a,b = synthetic(size=4)
        self.assertEqual(fit_window(a,b,0,3)['status'], 'unresolved lift')

    def test_oblique_but_round_projection(self):
        self.assertTrue(np.allclose(camera_block(np.array([[0.,0.]])), 0))


if __name__ == '__main__':
    unittest.main()
