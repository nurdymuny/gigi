"""Unit checks for gn_fusion (synthetic data only)."""
import unittest
from unittest.mock import patch

import numpy as np

import gn_fusion as GF
import m5_submission as M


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

    def test_w1_recovers_m5_near_ties_at_every_temperature(self):
        # The first two distances tie under M5's decimal-12 policy. The
        # third does not. Probability rounding must not split or merge them.
        D = np.array([1., 1. + 4.9e-13, 1. + 2e-12])
        s = np.array([0., 1., 2.])
        ids = np.array(['a', 'b', 'c'])
        for perm in (np.arange(3), np.array([2, 0, 1])):
            dp, sp, ip = D[perm], s[perm], ids[perm]
            expected, _ = M.rank(dp[:, None], sp, column=0, identities=ip)
            self.assertEqual(ip[expected].tolist(), ['b', 'a', 'c'])
            for temperature in (.001, .019402732167646715, 1., 100.):
                with self.subTest(perm=perm.tolist(), temperature=temperature):
                    actual, available = GF.order(dp, sp, ip, temperature, 1., 1.)
                    self.assertTrue(available)
                    np.testing.assert_array_equal(actual, expected)

    def test_endpoints_do_not_evaluate_mixture(self):
        with patch.object(GF, 'log_mix', side_effect=AssertionError('mixture used at endpoint')):
            for w in (0., 1.):
                o, available = GF.order(self.D, self.s, self.ids, .02, 1., w)
                expected = (M.rank(self.D[:, None], self.s, column=0, identities=self.ids)[0]
                            if w == 1 else np.lexsort((self.ids, -self.s)))
                self.assertTrue(available)
                np.testing.assert_array_equal(o, expected)

    def test_interior_matches_independent_probability_mixture(self):
        # Moderate values permit a separate, linear-space implementation.
        d = np.array([.1, .4, .9]); s = np.array([.2, .8, -.1]); ids = ['c', 'a', 'b']
        p_g = np.exp(-d / .3); p_g /= p_g.sum()
        p_n = np.exp(s / .7); p_n /= p_n.sum()
        expected = np.lexsort((ids, -s, -np.round(np.log(.4*p_g + .6*p_n), GF.KEY_DECIMALS)))
        actual, _ = GF.order(d, s, ids, .3, .7, .4)
        np.testing.assert_array_equal(actual, expected)
        np.testing.assert_allclose(GF.log_mix(d, s, .3, .7, .4), np.log(.4*p_g + .6*p_n), atol=1e-14)

    def test_invalid_parameters_refused(self):
        for tg, tn, w in ((0., 1., .5), (1., np.inf, .5), (np.nan, 1., .5),
                          (1., 1., -.1), (1., 1., 1.1), (1., 1., np.nan)):
            with self.subTest(T_G=tg, T_N=tn, w_G=w), self.assertRaises(ValueError):
                GF.order(self.D, self.s, self.ids, tg, tn, w)

    def test_invalid_score_alignment_refused(self):
        for d, s in ((self.D[:-1], self.s), (self.D, np.full(self.n, np.nan)),
                     (np.r_[np.nan, self.D[1:]], self.s)):
            with self.subTest(), self.assertRaises(ValueError):
                GF.order(d, s, self.ids, .02, 1., .5)

    def test_all_nan_G_is_explicit_unavailable(self):
        actual, available = GF.order(np.full(self.n, np.nan), self.s, self.ids, .02, 1., 1.)
        self.assertFalse(available)
        np.testing.assert_array_equal(actual, np.lexsort((self.ids, -self.s)))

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
