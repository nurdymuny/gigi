import unittest

import numpy as np
from numpy.testing import assert_allclose
from scipy.linalg import expm

import asd_transverse_t3 as audit


class TransverseControls(unittest.TestCase):
    def setUp(self):
        self.x = np.array([[.7, .2, -.1], [.1, .8, .4], [.2, -.5, .6]]).ravel()
        self.dx = np.array([.3, -.2, .4, .6, .1, -.5, -.3, .2, .7])
        self.v = np.array([.2, -.4, .8, -.7, .1, .6, .3, -.4, .2])
        self.dv = np.array([.3, .6, -.7, .4, -.1, .5, .9, -.6, .2])

    def test_horizontal_frames_and_derivative(self):
        basis, slope, diagnostics = audit.frames(self.x, self.dx)
        self.assertLess(diagnostics['orthogonality'], 1e-12)
        self.assertGreater(diagnostics['basis_min_gram'], .1)
        eps = 1e-5
        plus = audit.frames(self.x + eps*self.dx, self.dx)[0]
        minus = audit.frames(self.x - eps*self.dx, self.dx)[0]
        assert_allclose(slope, (plus-minus)/(2*eps), rtol=0, atol=5e-9)
        assert_allclose(basis.T@audit.gauge(self.x), 0, rtol=0, atol=1e-14)
        assert_allclose(basis[:, 2:].T@audit.PLANE, 0, rtol=0, atol=1e-14)

    def test_exact_reduced_hessian_against_density_and_mutation(self):
        step = 1e-4
        value = audit.density(self.x, self.dx)
        plus = audit.density(self.x+step*self.v, self.dx+step*self.dv)
        minus = audit.density(self.x-step*self.v, self.dx-step*self.dv)
        oracle = (plus-2*value+minus)/step**2
        h, _ = audit.local_hessian(self.x, self.dx, self.v[:, None], self.dv[:, None])
        tol = 2e-6*max(1, abs(oracle))
        self.assertLessEqual(abs(h.item()-oracle), tol)

    def test_color_rotation_invariance(self):
        rot = expm(np.array([[0., -.2, .3], [.2, 0., -.1], [-.3, .1, 0.]]))
        def rotate(vector):
            return (vector.reshape(3, 3)@rot).ravel()
        h, _ = audit.local_hessian(self.x, self.dx, self.v[:, None], self.dv[:, None])
        rh, _ = audit.local_hessian(rotate(self.x), rotate(self.dx),
                                   rotate(self.v)[:, None], rotate(self.dv)[:, None])
        self.assertAlmostEqual(audit.density(self.x, self.dx),
                               audit.density(rotate(self.x), rotate(self.dx)), places=12)
        assert_allclose(h, rh, rtol=0, atol=1e-12)

    def test_clock_constraint_preserves_a_separate_negative_direction(self):
        mass = np.diag([4., 1., 9., 16.])
        hess = np.diag([0., -2., 27., 64.])
        a, lower = audit.whiten(hess, mass)
        time = lower.T @ np.array([.5, 0., 0., 0.])
        reduced, clock_reflector = audit.remove_clock(a, time)
        values, vectors, errors = audit.lowest(reduced)
        assert_allclose(values, [-2., 3., 4.], atol=1e-14)
        lifted = audit.lift_clock(vectors, clock_reflector)
        assert_allclose(time @ lifted, 0., atol=1e-14)
        self.assertLess(max(errors), 1e-12)


if __name__ == '__main__':
    unittest.main()
