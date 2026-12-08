"""Synthetic contracts for the portable, unchanged eight-evidence B0 scorer."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest

import numpy as np
from scipy import sparse

SOURCE = Path(os.environ.get('BASELINE_HEAD_SOURCE', Path(__file__).with_name('baseline_head.py')))
spec = importlib.util.spec_from_file_location('head_under_test', SOURCE)
head = importlib.util.module_from_spec(spec)
spec.loader.exec_module(head)


def model(fold=0):
    return dict(fold=fold, coefficients=[2., -3., .5, 4., 0., 1., -2., 3.],
                scale=[2., 3., 1., 2., 4., .5, 2., 1.], beta=2.5, penalty=.01)


def package():
    models = [model(i) for i in range(5)]
    for i, item in enumerate(models):
        item['beta'] += i
    return dict(schema=1, kind='frozen_b0_outer_fold_score_mean',
                feature_names=list(head.FEATURE_NAMES), heads=models,
                ensemble=dict(rule='arithmetic_mean_of_scores', fold_order=list(range(5))))


class BaselineHeadTests(unittest.TestCase):
    def test_exact_offset_and_training_scale(self):
        x = np.array([[1., 2., 3., 4., 5., 6., 7., 8.], [0., 0., 2., 0., 0., 0., 0., 1.]])
        baseline = np.array([3., -4.])
        expected = np.array([45., -6.])
        np.testing.assert_array_equal(head.score_head(model(), x, baseline), expected)
        np.testing.assert_array_equal(head.score_head(model(), sparse.csr_matrix(x), baseline), expected)

    def test_ensemble_uses_all_five_heads_equal_weight(self):
        p = package()
        x = np.zeros((2, 8))
        baseline = np.array([2., -3.])
        np.testing.assert_array_equal(head.score_ensemble(p, x, baseline), [9., -13.5])

    def test_feature_order_is_enforced(self):
        p = package()
        p['feature_names'][0], p['feature_names'][1] = p['feature_names'][1], p['feature_names'][0]
        with self.assertRaisesRegex(ValueError, 'feature order'):
            head.score_ensemble(p, np.ones((2, 8)), np.ones(2))

    def test_no_32_column_substitution(self):
        with self.assertRaisesRegex(ValueError, 'eight'):
            head.score_head(model(), np.zeros((2, 32)), np.zeros(2))

    def test_nonfinite_measurement_refused(self):
        x = np.ones((2, 8))
        x[0, 0] = np.nan
        with self.assertRaisesRegex(ValueError, 'finite'):
            head.score_head(model(), x, np.ones(2))
        with self.assertRaisesRegex(ValueError, 'finite'):
            head.score_head(model(), np.zeros((2, 8)), [np.inf, 0.])

    def test_bad_scale_and_alignment_refused(self):
        m = model()
        m['scale'][2] = 0.
        with self.assertRaisesRegex(ValueError, 'scale'):
            head.score_head(m, np.ones((2, 8)), np.ones(2))
        with self.assertRaisesRegex(ValueError, 'alignment'):
            head.score_head(model(), np.ones((2, 8)), np.ones(3))

    def test_identity_tie_break_is_input_order_independent(self):
        self.assertEqual(head.stable_order([2., 2., 1.], ['Z', 'A', 'B']), [1, 0, 2])
        self.assertEqual(head.stable_order([2., 1., 2.], ['A', 'B', 'Z']), [0, 2, 1])

    def test_duplicate_identities_and_empty_candidates_refused(self):
        with self.assertRaisesRegex(ValueError, 'unique'):
            head.stable_order([1., 2.], ['A', 'A'])
        with self.assertRaisesRegex(ValueError, 'nonempty'):
            head.score_head(model(), np.empty((0, 8)), np.empty(0))

    def test_package_integrity_and_five_heads(self):
        p = package()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'head.json'
            path.write_text(json.dumps(p), encoding='utf-8')
            loaded = head.load_package(path, head.sha256(path))
            self.assertEqual(loaded, p)
            with self.assertRaisesRegex(ValueError, 'hash'):
                head.load_package(path, '0' * 64)
        bad = copy.deepcopy(p)
        bad['heads'] = bad['heads'][:4]
        with self.assertRaisesRegex(ValueError, 'five'):
            head.validate_package(bad)


if __name__ == '__main__':
    unittest.main()
