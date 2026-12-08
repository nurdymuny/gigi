import unittest
import numpy as np
from scipy import sparse
from casmi.bit_fit import Dataset
from casmi.bit_geometry import screen, pair_problem
from casmi.bit_experiment import compress_pairs
from sklearn.linear_model import ElasticNet


class BitGeometryContracts(unittest.TestCase):
    def fixture(self):
        groups = [dict(key=str(i), candidates=[str(i), 'other']) for i in range(6)]
        data = Dataset(groups, [2]*6, np.tile([.1, -.1], 6))
        x = sparse.csr_matrix(np.array([[1, 2, 0, 1], [-1, -2, 0, 0]]*6, float))
        return data, x

    def test_screen_is_training_only_and_answer_blind(self):
        data, x = self.fixture()
        selected = screen(data, x, [0, 1, 2], 'variance', limit=1)
        self.assertEqual(selected.tolist(), [1])
        changed = x.toarray(); changed[6:, 3] *= 1e9
        for g in data.groups:
            g['key'] = 'other'
        np.testing.assert_array_equal(screen(data, sparse.csr_matrix(changed), [0, 1, 2], 'variance', limit=1), selected)

    def test_residual_target_removes_existing_baseline_margin(self):
        data, x = self.fixture()
        result = pair_problem(data, x, [0, 1, 2], 2., np.array([0, 3]))
        self.assertEqual(result['pairs'], 3)
        # Baseline margin is 2*(.1-(-.1))=.4; remaining desired margin=.6.
        self.assertAlmostEqual(float(result['target'] @ result['target']), 3*.6**2)
        np.testing.assert_allclose(np.linalg.norm(result['dictionary'], axis=0), 1)

    def test_elastic_regularization_uses_original_row_count(self):
        rng = np.random.default_rng(812)
        d = rng.normal(size=(301, 5)); y = d @ np.array([1., -.4, 0, 0, .2]) + rng.normal(size=301)*.1
        a, b = compress_pairs([(d, y)])
        from scripts.run_bit_working_sets import pair_reference
        from types import SimpleNamespace
        direct = ElasticNet(alpha=.03, l1_ratio=.5, fit_intercept=False, tol=1e-11, max_iter=50000).fit(d, y)
        staged = dict(problem=dict(dictionary=a, target=b, pairs=len(y), scales=np.ones(5)), small=sparse.csr_matrix(d), beta=0.)
        actual = pair_reference(staged, SimpleNamespace(baseline=np.zeros(len(y))), 'elastic_pair', .03)
        np.testing.assert_allclose(actual, d @ direct.coef_, rtol=1e-7, atol=1e-8)
