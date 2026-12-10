"""Unit checks for gn_fusion (synthetic data only)."""
import unittest

import numpy as np

import gn_fusion as GF


class T(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        self.n = 60
        self.D = rng.uniform(0.5, 2.0, self.n)
        self.s = rng.normal(0, 3, self.n)
        self.ids = [f"ID{k:03d}" for k in range(self.n)]

    def test_w0_is_N(self):
        o, used = GF.order(self.D, self.s, self.ids, 0.02, 1.0, 0.0)
        self.assertTrue(used)
        self.assertTrue(np.array_equal(o, np.lexsort((np.asarray(self.ids), -self.s))))

    def test_w1_is_G(self):
        o, _ = GF.order(self.D, self.s, self.ids, 0.02, 1.0, 1.0)
        self.assertTrue(np.array_equal(o, np.argsort(self.D, kind="stable")))

    def test_no_underflow_ties(self):
        D = np.linspace(1.0, 50.0, self.n)          # exp(-D/0.001) underflows to 0 in linear space
        o, _ = GF.order(D, self.s, self.ids, 0.001, 1.0, 1.0)
        self.assertTrue(np.array_equal(o, np.arange(self.n)))

    def test_unavailable_G_is_N(self):
        o, used = GF.order(None, self.s, self.ids, 0.02, 1.0, 0.7)
        self.assertFalse(used)
        self.assertTrue(np.array_equal(o, np.lexsort((np.asarray(self.ids), -self.s))))

    def test_temperature_recovers_scale(self):
        rng = np.random.default_rng(1)
        lists, truths = [], []
        for _ in range(400):
            z = rng.normal(0, 1, 30); t = int(rng.integers(30))
            p = np.exp(z / 0.5); p /= p.sum(); t = int(rng.choice(30, p=p))
            lists.append(z); truths.append(t)
        T_hat, _, _ = GF.fit_temperature(lists, truths, +1)
        self.assertLess(abs(T_hat - 0.5), 0.1)


if __name__ == "__main__":
    unittest.main()
