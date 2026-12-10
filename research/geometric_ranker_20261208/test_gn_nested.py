import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

import gn_nested as N
from gn_b0_reference.baseline_head import FEATURE_NAMES


def package():
    return dict(schema=1, kind='frozen_b0_outer_fold_score_mean', feature_names=list(FEATURE_NAMES),
                heads=[dict(fold=j, coefficients=[-3. if j == 0 else 1.] + [0.]*7,
                            scale=[1.]*8, beta=1.) for j in range(5)],
                ensemble=dict(rule='arithmetic_mean_of_scores', fold_order=list(range(5))))


class NestedTests(unittest.TestCase):
    def test_roles_refuse_overlap(self):
        for train, cal, ev in (([0, 1], [1, 2], [3]), ([0, 1], [2], [1, 3]),
                               ([0, 1], [2], [2, 3]), ([0, 0], [1], [2])):
            with self.subTest(), self.assertRaises(ValueError):
                N.validate_roles(train, cal, ev)

    def test_plan_complete_and_disjoint(self):
        groups = [dict(key=f'key{i:03d}') for i in range(100)]
        blocks = [list(range(k*20, (k+1)*20)) for k in range(5)]
        plan = N.make_plan(groups, blocks)
        self.assertEqual(sorted(i for p in plan for i in p['evaluation']), list(range(100)))
        self.assertEqual(len(plan), 10)
        for p in plan:
            N.validate_roles(p['training'], p['calibration'], p['evaluation'])
            self.assertEqual(len(p['training']), 80)
            self.assertEqual(len(p['calibration']), 10)
        with self.assertRaises(ValueError):
            N.make_plan(groups, blocks[:-1] + [blocks[0]])

    def test_hash_guard_precedes_loading(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'unexpected.json'; p.write_text('wrong cache')
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                N.verify_file(p, '0'*64)

    def test_actual_five_head_mean_reverses_first_head(self):
        x = np.zeros((2, 8)); x[0, 0] = 1.
        actual = N.score_ensemble(package(), x, np.zeros(2))
        np.testing.assert_allclose(actual, [.2, 0.], atol=1e-14)
        self.assertGreater(actual[0], actual[1])

    def test_calibration_never_uses_evaluation_labels(self):
        scores = [np.array([2., 0.]), np.array([0., 3.]), np.array([1., -1.]), np.array([-2., 0.])]
        truth = [0, 1, 0, 1]
        seen = []
        def fit(lists, labels, sign):
            seen.append((lists, labels, sign))
            return dict(T=2., success=True, boundary=False)
        with patch.object(N, 'fit_temperature', side_effect=fit):
            a = N.calibrate(scores, truth, [0, 1], [2, 3], +1)
            b = N.calibrate(scores, [0, 1, 1, 0], [0, 1], [2, 3], +1)
        self.assertEqual(a, b)
        self.assertEqual(seen[0][1], [0, 1])
        self.assertEqual(seen[1][1], [0, 1])
        for call in seen:
            for j, values in enumerate(call[0]):
                np.testing.assert_array_equal(values, scores[j])

    def test_training_subset_has_no_external_labels(self):
        from gn_b0_reference.bit_fit import Dataset
        from scipy import sparse
        groups = [dict(key=str(i), candidates=[str(i), 'other']) for i in range(6)]
        data = Dataset(groups, [2]*6, np.arange(12.))
        x = sparse.csr_matrix(np.zeros((12, 8)))
        cropped, _ = N.training_subset(data, x, [0, 1, 2])
        self.assertEqual([g['key'] for g in cropped.groups], ['0', '1', '2'])
        self.assertEqual(len(cropped.baseline), 6)

    def test_geometry_wrong_model_refused(self):
        p = dict(groups_sha256='g', models_sha256='m', fold_sha256=['f0','f1'], model_for_query=[0, 1])
        N.validate_geometry_binding(p, 'g', 'm', ['f0','f1'], [0, 1])
        for change in (dict(models_sha256='wrong'), dict(model_for_query=[1, 0]),
                       dict(groups_sha256='wrong'), dict(fold_sha256=['f1','f0'])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                N.validate_geometry_binding(dict(p, **change), 'g', 'm', ['f0','f1'], [0, 1])

    def test_calibration_uses_ensemble_scores(self):
        x = np.zeros((4, 8)); x[:, 0] = [1., 0., 2., 0.]
        scores = N.score_ensemble(package(), x, np.zeros(4))
        lists = [scores[:2], scores[2:]]
        def fit(values, truths, sign):
            np.testing.assert_allclose(values[0], [.2, 0.], atol=1e-14)
            return dict(T=1., success=True, boundary=False)
        with patch.object(N, 'fit_temperature', side_effect=fit):
            N.calibrate(lists, [0, 1], [0], [1], +1)


if __name__ == '__main__':
    unittest.main()
