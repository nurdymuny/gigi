import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
from types import SimpleNamespace

import numpy as np
from scipy.optimize import linprog
from scipy.stats import wasserstein_distance

import circle as C
import run_circle as R


class CircleTests(unittest.TestCase):
    def test_seam(self):
        self.assertAlmostEqual(C.circle_w1([.99], [1], [.01], [1]), .02)

    def test_circle_lp(self):
        rng = np.random.default_rng(421)
        for _ in range(40):
            a, b = rng.random(4), rng.random(5)
            wa, wb = rng.random(4), rng.random(5)
            wa /= wa.sum(); wb /= wb.sum()
            cost = np.abs(a[:, None] - b[None, :])
            cost = np.minimum(cost, 1-cost)
            eq = np.vstack([np.kron(np.eye(4), np.ones((1, 5))),
                            np.kron(np.ones((1, 4)), np.eye(5))])
            fit = linprog(cost.ravel(), A_eq=eq, b_eq=np.r_[wa, wb], bounds=(0, None), method='highs')
            self.assertTrue(fit.success)
            self.assertAlmostEqual(C.circle_w1(a, wa, b, wb), fit.fun, places=10)

    def test_line_scipy(self):
        rng = np.random.default_rng(3)
        for _ in range(20):
            a, b = rng.normal(size=5)*100, rng.normal(size=7)*100
            wa, wb = rng.random(5), rng.random(7)
            self.assertAlmostEqual(C.line_w1(a, wa, b, wb), wasserstein_distance(a, b, wa, wb), places=10)

    def test_geometry_discriminates(self):
        m = C.PERIOD*np.array([100.02, 200.33, 300.71])
        good = m + C.CH2_MASS
        bad = C.PERIOD*np.array([100.15, 200.45, 300.85])
        q, g, b = C.angles(m), C.angles(good), C.angles(bad)
        self.assertLess(C.circle_w1(q, [2, 3, 5], g, [2, 3, 5]) + .05,
                        C.circle_w1(q, [2, 3, 5], b, [2, 3, 5]))

    def test_absolute_mass_retained(self):
        a = C.PERIOD*np.array([100.1, 200.2])
        b = a + C.PERIOD
        circ = C.circle_w1(C.angles(a), [1, 1], C.angles(b), [1, 1])
        self.assertLess(circ, 1e-12)
        self.assertGreater(C.joint_distance(C.line_w1(a, [1, 1], b, [1, 1]), circ), .0004)

    def test_weights(self):
        self.assertAlmostEqual(C.circle_w1([0, .25], [9, 1], [0, .25], [1, 9]), .2)

    def test_symmetry_common_rotation_and_nonalignment(self):
        a, b, wa, wb = np.array([.02, .4, .99]), np.array([.15, .7]), [1, 4, 2], [3, 5]
        d = C.circle_w1(a, wa, b, wb)
        self.assertAlmostEqual(d, C.circle_w1(b, wb, a, wa))
        self.assertAlmostEqual(d, C.circle_w1((a+.37)%1, wa, (b+.37)%1, wb))
        self.assertAlmostEqual(C.circle_w1([.1], [1], [.3], [1]), .2)

    def test_duplicate_and_scramble(self):
        x = [1.1, 1.1, 4.7]
        self.assertEqual(C.scramble(x, 'a', 12)[0], C.scramble(x, 'a', 12)[1])
        np.testing.assert_array_equal(C.scramble(x, 'a', 12), C.scramble(x, 'a', 12))
        self.assertFalse(np.array_equal(C.scramble(x, 'a', 12), C.scramble(x, 'b', 12)))
        self.assertAlmostEqual(C.circle_w1([.1, .1], [1, 1], [.1], [1]), 0.)

    def test_sqrt_and_spectrum_average(self):
        np.testing.assert_allclose(C.peak_weights([1, 9]), [.25, .75])
        self.assertAlmostEqual(C.spectrum_mean([.2, .8]), .5)
        self.assertIsNone(C.spectrum_mean([]))
        self.assertIsNone(C.peak_weights([0, 0]))

    def test_condition_handling(self):
        header = {'source_indices': [0, 1, 2, 3], 'strata': [['plus'], ['double'], ['unknown'], ['minus']],
                  'row_ids': [12, 13, 14, 15], 'spectra': [
                      {'source_index': i, 'mz': [100., 200.], 'intensity': [1., 9.]} for i in range(4)]}
        table = {'plus': (1, 1, 1., 1), 'double': (1, 2, 2., 1), 'minus': (1, 1, -1., -1)}
        spectra, skipped = R.prepare_spectra(header, 7, table)
        self.assertEqual([s['adduct'] for s in spectra], ['plus', 'minus'])
        self.assertEqual(skipped, {'unsupported_charge_or_adduct': 2})
        np.testing.assert_allclose(spectra[0]['w'], [.25, .75])

    def test_b0_exclusion(self):
        receipt = {'prediction': [1, 2], 'training': [3, 4], 'provenance': [
            {'fit_ids': [3], 'tuning_fit': [3], 'tuning_validation': [4]} for _ in range(5)]}
        R.validate_b0(receipt, [1, 2])
        receipt['provenance'][0]['tuning_validation'] = [2]
        with self.assertRaisesRegex(ValueError, 'leaks'):
            R.validate_b0(receipt, [1, 2])

    def test_scorer_transmits_geometry(self):
        masses = C.PERIOD*np.array([100.02, 200.33, 300.71])
        h = {'key': 'query', 'pids': [0, 1], 'source_indices': [0], 'strata': [['plus']], 'row_ids': [1],
             'spectra': [{'source_index': 0, 'mz': masses.tolist(), 'intensity': [1, 1, 1]}]}
        group = {'key': 'query', 'pids': [0, 1], 'candidates': ['good', 'bad']}
        def cand(pid, adduct):
            x = masses + pid*.12
            return x, x, C.angles(x), [C.scramble(x, str(pid), seed) for seed in C.NULL_SEEDS], str(pid), str(pid)
        def mask(x, mz, *unused):
            return (np.min(np.abs(x[:, None]-mz), axis=0) <= np.maximum(.01, 15e-6*mz))
        def features(x, peaks):
            return [0, np.float32(np.mean([C.peak_weights(w)[mask(x, mz)].sum() for mz, w, ad in peaks]))]
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(R, 'WS', Path(directory), create=True), \
             patch.object(R, 'CHEM', SimpleNamespace(ADDUCTS={'plus': (1, 1, 0., 1)}), create=True), \
             patch.object(R, 'FRAG', SimpleNamespace(ion_deltas=lambda ad: [0.], H_MASS=0., frag_features=features), create=True), \
             patch.object(R, 'FG', SimpleNamespace(match_mask=mask), create=True), \
             patch.object(R, 'header', return_value=h), patch.object(R, 'candidate', side_effect=cand):
            info = R.score_query((0, group, directory))
            self.assertEqual(info['masks_checked'], 2)
            with np.load(Path(directory)/'0000.npz', allow_pickle=False) as z:
                scores = z['scores']
                self.assertLess(scores[0, 1]+.05, scores[1, 1])
                self.assertEqual(C.rank_metrics(scores[:, 1], group['candidates'], 0)['rr'], 1.)

    def test_invalid_measures(self):
        for x, w in [([], []), ([.1], [0]), ([.1], [-1]), ([np.nan], [1]), ([.1], [np.inf])]:
            with self.assertRaises(ValueError):
                C.circle_w1(x, w, [.2], [1])

    def test_coverage(self):
        neutral = np.array([50., 100.])
        ions = C.ion_masses(neutral, [1.], 1.)
        np.testing.assert_array_equal(C.coverage_mask(ions, [49., 101.005, 105.]), [True, True, False])
        self.assertEqual(len(ions), 10)

    def test_holdout_guard(self):
        with self.assertRaisesRegex(ValueError, 'sealed'):
            C.validate_membership(['dev', 'sealed'], {'sealed'}, {'dev', 'sealed'})
        C.validate_membership(['dev'], {'sealed'}, {'dev'})
        with self.assertRaises(ValueError):
            C.validate_membership(['unknown'], set(), {'dev'})

    def test_candidate_order_guard(self):
        g = {'key': 'a', 'pids': [3, 5], 'candidates': ['x', 'a']}
        with self.assertRaisesRegex(ValueError, 'alignment'):
            C.validate_alignment(g, {'key': 'a', 'pids': [5, 3]})
        C.validate_alignment(g, {'key': 'a', 'pids': [3, 5]})

    def test_rank_ties_at_cutoff(self):
        ids = [f'{i:02}' for i in range(26)]
        d = np.r_[np.arange(24.), [25., 25.]]
        r = C.rank_metrics(d, ids, 25)
        self.assertEqual(r['rr'], 0.)
        self.assertAlmostEqual(r['expected_rr'], .5/25)
        self.assertEqual(r['ties_with_truth'], 1)
        self.assertAlmostEqual(r['auc'], .5/25)
        self.assertEqual(C.rank_metrics(None, ids, 0)['rr'], 0.)
        self.assertIsNone(C.rank_metrics(None, ids, 0)['auc'])
        self.assertEqual(C.rank_metrics(d, ids, None)['rr'], 0.)


if __name__ == '__main__':
    unittest.main()
