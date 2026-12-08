"""Synthetic F-order regression; no competition inputs are loaded."""
import os
os.environ['OMP_NUM_THREADS'] = '2'
os.environ['OPENBLAS_NUM_THREADS'] = '2'
import sys
from pathlib import Path
sys.path.append('C:/Users/nurdm/OneDrive/Documents/gigi/research/fragment_f3_20261207')
import unittest
import numpy as np
from replay_layout import predict_preserving_order
from run_ranking import Dataset, B1_INDICES, fit_rank, center_and_scale, score_digest


class ReplayLayoutTests(unittest.TestCase):
    def test_fortran_centering_replays_exact_fitter_semantics(self):
        raw = np.zeros((64, 38))
        raw[:, 0] = 1.
        raw[0, 0] = 2. ** 53
        raw[-1, 0] = -(2. ** 53)
        matrix = raw[:, B1_INDICES]
        self.assertTrue(matrix.flags.f_contiguous)
        self.assertFalse(matrix.flags.c_contiguous)
        data = Dataset([dict(key='truth', candidates=['truth'] + [f'w{i}' for i in range(63)])], [64], np.zeros(64))
        centered, scale = center_and_scale(data, matrix, [], [True])
        theta = np.eye(14)[0]
        expected = data.baseline.copy()
        rows = data.rows([0])
        expected[rows] += centered[rows] @ theta
        replay = predict_preserving_order(data, matrix, data.baseline, [0], [True],
                                         dict(zero=False, scale=scale, coefficients=theta))
        self.assertEqual(centered[1, 0], .140625)
        self.assertEqual(score_digest(replay), score_digest(expected))

    def test_real_fit_replay_for_both_array_orders(self):
        rng = np.random.default_rng(72819)
        raw = rng.normal(size=(512, 14))
        groups = [dict(key=f't{i}', candidates=[f't{i}'] + [f'w{i}-{j}' for j in range(63)]) for i in range(8)]
        data = Dataset(groups, [64] * 8, np.zeros(512))
        for order in ('C', 'F'):
            with self.subTest(order=order):
                matrix = np.array(raw, order=order)
                fitted = fit_rank(data, matrix, data.baseline, list(range(6)), [6, 7], [True] * 8, .1)
                replay = predict_preserving_order(data, matrix, data.baseline, [6, 7], [True] * 8,
                                                 dict(zero=False, scale=fitted['scale'], coefficients=fitted['coefficients']))
                rows = data.rows([6, 7])
                self.assertEqual(score_digest(replay[rows]), score_digest(fitted['scores'][rows]))

    def test_zero_and_unavailable_preserve_baseline_bytes(self):
        data = Dataset([dict(key='t', candidates=['t', 'w'])], [2], [-0., 1.])
        matrix = np.asfortranarray([[1., 2.], [3., 4.]])
        for model, available in [(dict(zero=True), [True]),
                                 (dict(zero=False, scale=[1., 1.], coefficients=[100., 200.]), [False])]:
            result = predict_preserving_order(data, matrix, data.baseline, [0], available, model)
            self.assertEqual(score_digest(result), score_digest(data.baseline))


if __name__ == '__main__':
    unittest.main()
