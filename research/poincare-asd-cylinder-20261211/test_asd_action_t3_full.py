import unittest

import numpy as np

from asd_action_t3_full import Action9, plane_distance


class FullActionControls(unittest.TestCase):
    def test_restriction_matches_planar_action_and_gradient(self):
        p = Action9([-1., 0., 1.], 4, 3.)
        plane = p.mesh.seed()
        plane[p.mesh.free] += .08*np.cos(p.mesh.free)
        full = np.zeros((9, p.size))
        full[0], full[4], full[8] = plane[:p.size], plane[p.size:], plane[p.size:]
        ref, refgrad, _ = p.mesh.assemble(plane)
        val, grad, _ = p.assemble(full.ravel())
        g = grad.reshape(9, p.size)
        self.assertAlmostEqual(val, ref, places=13)
        np.testing.assert_allclose(np.r_[g[0], g[4]+g[8]], refgrad, atol=2e-13, rtol=0.)
        np.testing.assert_allclose(g[[1, 2, 3, 5, 6, 7]], 0., atol=2e-13, rtol=0.)
        np.testing.assert_allclose(g[4], g[8], atol=2e-13, rtol=0.)

    def test_gradient_and_hessian_on_off_plane_field(self):
        p = Action9([-1., 0., 1.], 4, 3.)
        state = p.seed()
        indices = np.arange(len(state), dtype=float)
        state[p.free] += .11*np.cos(indices[p.free])
        d = np.sin(.7*indices+.4)
        d[p.fixed] = 0.
        _, grad, hess = p.assemble(state, 'exact')
        h = 2e-5
        fplus, gplus, _ = p.assemble(state+h*d)
        fminus, gminus, _ = p.assemble(state-h*d)
        self.assertAlmostEqual((fplus-fminus)/(2*h), grad@d, delta=3e-8)
        np.testing.assert_allclose((gplus-gminus)/(2*h), hess@d, atol=3e-8, rtol=0.)

    def test_seed_is_normal_and_only_endpoints_and_one_phase_are_fixed(self):
        p = Action9([-20., -4., 0., 4., 20.], 4, 3.)
        seed = p.seed()
        base = p.mesh.seed()[:p.size]
        nudge = seed.reshape(3, 3, p.size) - np.eye(3)[:, :, None]*base
        center = np.flatnonzero(p.mesh.nodes == 0).item()
        at_origin = nudge[:, :, center]
        self.assertAlmostEqual(plane_distance(3., at_origin.ravel()), 1e-3, places=15)
        self.assertAlmostEqual(at_origin[1, 1]+at_origin[2, 2], 0., places=15)
        weighted = at_origin/np.array([3., 1., 1.])[:, None]
        np.testing.assert_allclose(weighted, weighted.T, atol=1e-16, rtol=0.)
        self.assertEqual(len(p.fixed), 19)
        self.assertEqual(len(p.free), 9*p.size-19)
        np.testing.assert_array_equal(seed[p.fixed], p.fixed_values)
        np.testing.assert_array_equal(p.expand(seed[p.free]+.1, seed)[p.fixed], p.fixed_values)


if __name__ == '__main__':
    unittest.main()
