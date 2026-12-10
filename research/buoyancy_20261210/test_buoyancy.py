import unittest
import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax
import buoyancy as B


class BuoyancyTests(unittest.TestCase):
    def test_endpoint(self):
        s = np.array([40., 1., -1000.])
        r = B.solve(s, np.array([1., 2., 3.]), np.eye(3), 0., 0.)
        np.testing.assert_array_equal(r['logits'], s)

    def test_prior(self):
        r = B.solve(np.array([1., .9]), np.array([-1., 1.]), np.eye(2), .5, 0.)
        self.assertEqual(int(np.argmax(r['logits'])), 1)

    def test_attraction(self):
        k = B.kernel(np.array([[1, 0], [0, 1], [0, 1]], dtype=np.uint8))
        r = B.solve(np.array([1., .9, .9]), np.zeros(3), k, 0., -1.5)
        self.assertGreater(r['logits'][1], r['logits'][0]+.05)
        self.assertLess(r['residual'], 1e-11)

    def test_repulsion(self):
        k = B.kernel(np.array([[1, 0], [1, 0], [0, 1]], dtype=np.uint8))
        r = B.solve(np.array([1., .99, .8]), np.zeros(3), k, 0., 1.5)
        self.assertEqual(int(np.argmax(r['logits'])), 2)

    def test_kernel_sets(self):
        rng = np.random.default_rng(5)
        x = rng.integers(0, 2, (12, 31), dtype=np.uint8)
        k = B.kernel(x)
        for i in range(len(x)):
            for j in range(len(x)):
                a, b = set(np.flatnonzero(x[i])), set(np.flatnonzero(x[j]))
                self.assertAlmostEqual(k[i, j], len(a & b)/len(a | b))
        self.assertGreaterEqual(float(np.linalg.eigvalsh(k).min()), -1e-12)
        with self.assertRaises(ValueError):
            B.kernel(np.zeros((2, 3), np.uint8))

    def test_optimizer(self):
        rng = np.random.default_rng(19)
        for lam in (-1.5, -.75, .75, 1.5):
            x = rng.integers(0, 2, (6, 20), dtype=np.uint8)
            k, s, phi = B.kernel(x), rng.normal(size=6), rng.normal(size=6)
            r = B.solve(s, phi, k, .5, lam)
            a = s+.5*phi
            def fun(p):
                return -a@p + np.sum(p*np.log(p)) + lam/2*p@k@p
            def jac(p):
                return -a + np.log(p)+1 + lam*k@p
            fit = minimize(fun, np.full(6, 1/6), jac=jac, method='SLSQP',
                           bounds=[(1e-12, 1.)]*6,
                           constraints={'type': 'eq', 'fun': lambda p: p.sum()-1, 'jac': lambda p: np.ones(6)},
                           options={'ftol': 1e-12, 'maxiter': 500})
            self.assertTrue(fit.success)
            self.assertLess(abs(fun(r['p'])-fit.fun), 1e-9)
            np.testing.assert_allclose(r['p'], fit.x, atol=2e-6)
            self.assertLess(np.abs(softmax(r['logits'])-r['p']).sum(), 1e-11)

    def test_equivariance(self):
        x = np.array([[1, 1, 0], [0, 1, 1], [1, 0, 0]], np.uint8)
        k = B.kernel(x); s = np.array([.1, .8, .3]); phi = np.array([1., -.4, .8]); order = [2, 0, 1]
        a = B.solve(s, phi, k, .5, -1.5)['logits']
        b = B.solve(s[order], phi[order], k[np.ix_(order, order)], .5, -1.5)['logits']
        np.testing.assert_allclose(a[order], b, atol=1e-11)

    def test_batched_grid_matches_scalar(self):
        x = np.array([[1, 1, 0], [0, 1, 1], [1, 0, 0]], np.uint8)
        k = B.kernel(x); s = np.array([.1, .8, .3]); phi = np.array([1., -.4, .8])
        many = B.solve_many(s, phi, k)
        for j, (beta, lam) in enumerate(B.GRID):
            one = B.solve(s, phi, k, beta, lam)
            np.testing.assert_allclose(many['logits'][:, j], one['logits'], atol=2e-11, rtol=0)

    def test_selection_exclusion(self):
        loss = np.array([[1., 2.], [2., 1.], [1., 2.]])
        with self.assertRaisesRegex(ValueError, 'overlap'):
            B.choose(loss, [0, 1], [1, 2], [0, 1])
        self.assertEqual(B.choose(loss, [0], [1, 2], [0, 1]), 0)
        changed = loss.copy(); changed[1:] = [999., -999.]
        self.assertEqual(B.choose(changed, [0], [1, 2], [0, 1]), 0)

    def test_identity_order(self):
        with self.assertRaisesRegex(ValueError, 'order'):
            B.check_order(['a', 'b'], [2, 3], ['b', 'a'], [3, 2])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            B.check_order(['a', 'a'], [2, 3], ['a', 'a'], [2, 3])

    def test_list_dependence_is_visible(self):
        x = np.array([[1, 0], [0, 1]], np.uint8)
        a = B.solve(np.array([1., .9]), np.zeros(2), B.kernel(x), 0., -1.5)['logits']
        x = np.array([[1, 0], [0, 1], [0, 1]], np.uint8)
        b = B.solve(np.array([1., .9, .9]), np.zeros(3), B.kernel(x), 0., -1.5)['logits']
        self.assertGreater(a[0], a[1])
        self.assertLess(b[0], b[1])

    def test_refusals(self):
        with self.assertRaises(ValueError):
            B.solve(np.zeros(2), np.zeros(2), np.eye(2), 0., 2.)
        with self.assertRaises(ValueError):
            B.solve(np.zeros(2), np.zeros(2), np.array([[1., 2.], [2., 1.]]), 0., 1.)


if __name__ == '__main__':
    unittest.main()
