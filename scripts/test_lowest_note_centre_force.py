import unittest

import numpy as np

from check_lowest_note_centre_force import cluster_trace, fit_log, heat_force


class CentreForceTests(unittest.TestCase):
    def test_derivative_includes_heat_weight(self):
        eps = np.array([.01,.03,.08])
        mu = np.array([4.])
        slopes = np.array([[3., -5.]])
        got = heat_force(eps, mu, slopes)
        expected = .5*np.exp(-4*eps)[:,None]*(.25-2*eps)[:,None]*slopes
        np.testing.assert_allclose(got, expected, rtol=0, atol=1e-14)
        self.assertGreater(np.max(abs(got-.125*np.exp(-4*eps)[:,None]*slopes)), .1)

    def test_unresolved_eigenspace_is_used_as_a_trace(self):
        diagonal = np.array([[1., 3.],[-2., 5.]])
        rotation = np.array([[.6,-.8],[.8,.6]])
        changed = (rotation**2).T@diagonal
        a = cluster_trace(np.array([5.,5.]),diagonal)
        b = cluster_trace(np.array([5.,5.]),changed)
        np.testing.assert_allclose(a[0], b[0], rtol=0, atol=1e-15)
        np.testing.assert_allclose(a[1], b[1], rtol=0, atol=1e-14)
        self.assertEqual(a[0].size, 1)

    def test_mellin_finite_part_sign_and_unscaled_log(self):
        eps = np.geomspace(.003,.02,72)
        data = 3 - 5*np.log(eps) + .3*(eps/.02)**2*np.log(eps) + .1*eps/.02
        a, b, finite = fit_log(eps, data[:,None], 3)[:3]
        np.testing.assert_allclose([a[0],b[0],finite[0]],
                                   [3,-5,3+5*np.euler_gamma], atol=2e-10, rtol=0)


if __name__ == "__main__":
    unittest.main()
