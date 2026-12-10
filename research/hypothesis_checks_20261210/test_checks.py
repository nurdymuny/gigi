import unittest
import numpy as np
from scipy.integrate import solve_ivp

import checks as C


class HypothesisTests(unittest.TestCase):
    def test_depth_counterexample(self):
        r = C.depth_counterexample()
        self.assertLess(r['kendall_tau'], 0.)
        self.assertLess(r['onset_deep'], r['onset_hard_shallow'])
        self.assertLess(r['max_time_generator_norm'], .02)

    def test_remove_branch_barriers(self):
        r = C.depth_counterexample(hard_barriers=(1., 1.))
        self.assertGreater(r['kendall_tau'], 0.)

    def test_conservation_and_ode(self):
        q = C.generator(.5)
        np.testing.assert_allclose(q.sum(axis=0), 0., atol=1e-14)
        p = C.population(.5)
        fit = solve_ivp(lambda t, y: q@y, [0, C.TIME], np.array([1., 0., 0., 0., 0.]), rtol=1e-11, atol=1e-14)
        self.assertTrue(fit.success)
        np.testing.assert_allclose(p, fit.y[:, -1], atol=1e-12)
        self.assertAlmostEqual(p.sum(), 1.)
        self.assertTrue((p >= 0).all())

    def test_unobserved_parent(self):
        r = C.unobserved_parent()
        self.assertLess(r['parent'], r['threshold'])
        self.assertGreater(r['child'], r['threshold'])

    def test_blind_input_guard(self):
        q = {'opaque_id': 'q', 'neutral_masses': [100.], 'fingerprint_logits': [2., -2.]}
        with self.assertRaisesRegex(ValueError, 'forbidden'):
            C.blind_scores(dict(q, true_formula='C5H8O2'), np.array([[1, 0], [0, 1]]))
        with self.assertRaisesRegex(ValueError, 'forbidden'):
            C.blind_scores(dict(q, true_fingerprint=[1, 0]), np.array([[1, 0], [0, 1]]))
        np.testing.assert_allclose(C.blind_scores(q, np.array([[1, 0], [0, 1]])), [2., -2.])

    def test_shifted_mass_pool(self):
        p = C.mass_pool(np.array([50., 84., 100., 116., 150.]), np.array([100.]), np.array([-16., 16.]))
        np.testing.assert_array_equal(p, [1, 3])
        without = C.mass_pool(np.array([50., 84., 100., 116., 150.]), np.array([100.]), np.array([0.]))
        np.testing.assert_array_equal(without, [2])


if __name__ == '__main__':
    unittest.main()
