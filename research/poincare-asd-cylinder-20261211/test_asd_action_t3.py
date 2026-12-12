import unittest

import numpy as np

from asd_action_t3 import Action, evaluate_piece


class ActionControls(unittest.TestCase):
    def test_polynomial_and_gauss_action(self):
        p = Action([-1., 0., 1.], 4, 3.)
        state = np.r_[p.nodes**2, np.zeros_like(p.nodes)]
        value, _, _ = p.assemble(state)
        self.assertAlmostEqual(value, 8/9 + 8/5, places=13)
        dense = p.export(state)
        for i, tau in enumerate((-.73, .29)):
            coords, rates = evaluate_piece(dense, i, tau)
            np.testing.assert_allclose(coords, (tau*tau, 0.), atol=2e-14, rtol=0)
            np.testing.assert_allclose(rates, (2*tau, 0.), atol=2e-14, rtol=0)

    def test_gradient_and_hessian_by_directional_differences(self):
        p = Action([-1., 0., 1.], 5, 3.)
        state = p.seed()
        direction = np.sin(np.arange(len(state))+.4)
        direction[p.fixed] = 0.
        _, grad, hess = p.assemble(state, 'exact')
        h = 2e-5
        plus, gplus, _ = p.assemble(state + h*direction)
        minus, gminus, _ = p.assemble(state - h*direction)
        self.assertAlmostEqual((plus-minus)/(2*h), np.dot(grad, direction), delta=1e-8)
        np.testing.assert_allclose((gplus-gminus)/(2*h), hess@direction, atol=2e-8, rtol=0)

    def test_seed_and_fixed_coordinates(self):
        p = Action([-20., -4., 0., 4., 20.], 4, 3.)
        seed = p.seed()
        np.testing.assert_array_equal(seed[p.fixed], [1., 0., 1., 0., .5])
        np.testing.assert_array_equal(seed[:p.size], seed[p.size:])
        trial = p.expand(seed[p.free]+.1, seed)
        np.testing.assert_array_equal(trial[p.fixed], seed[p.fixed])
        rising = np.flatnonzero(p.nodes < -4.)
        np.testing.assert_array_equal(seed[rising], np.ones_like(rising))
        self.assertIn(p.size+p.size//2, p.free)


if __name__ == '__main__':
    unittest.main()
