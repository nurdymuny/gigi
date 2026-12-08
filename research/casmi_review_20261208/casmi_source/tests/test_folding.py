import unittest
import numpy as np
from scipy import sparse
from casmi.bit_fit import Dataset
from casmi.folding import fit_fold, choose_representation


def fixture(flip=False):
    rng = np.random.default_rng(410)
    groups = [dict(key=str(i), candidates=[str(i), 'other']) for i in range(80)]
    data = Dataset(groups, [2]*80, np.zeros(160))
    common = rng.normal(size=80); contrast = rng.normal(size=80)
    vectors = np.column_stack((common + .04*contrast, common - .04*contrast))
    if flip:
        vectors[1::2, 1] *= -1
    x = np.empty((160, 2)); x[::2] = vectors; x[1::2] = -vectors
    y = np.empty(160); y[::2] = contrast; y[1::2] = -contrast
    return data, sparse.csr_matrix(x), y


class FoldContracts(unittest.TestCase):
    def test_fold_exposes_weak_contrast_to_one_atom_search(self):
        data, x, y = fixture()
        fold = fit_fold(data, x, list(range(80)))
        self.assertEqual(fold.status, 'folded')
        z = fold.transform(x)
        # Target is the actual standardized contrast; no assumption about sample orthogonality.
        target = x.toarray()[:, 0]/fold.scale[0] - x.toarray()[:, 1]/fold.scale[1]
        def best_loss(matrix):
            return min(np.linalg.norm(target-matrix[:, [j]] @ np.linalg.lstsq(matrix[:, [j]], target, rcond=1e-12)[0])**2 for j in range(matrix.shape[1]))
        self.assertLess(best_loss(z.toarray()), 1e-20)
        self.assertGreater(best_loss(x.toarray()), .1)
        np.testing.assert_allclose(fold.inverse(z), x.toarray(), rtol=1e-12, atol=1e-12)
        self.assertEqual(fold.footprint([1]), [0, 1])

    def test_sign_instability_refuses_pair_even_when_pooled_correlation_is_high(self):
        data, x, _ = fixture(flip=True)
        values = x.toarray(); values[2::4] *= .01; values[3::4] *= .01
        fold = fit_fold(data, sparse.csr_matrix(values), list(range(80)))
        self.assertEqual(fold.status, 'unfolded_no_stable_pairs')
        np.testing.assert_array_equal(fold.rotation, np.eye(2))

    def test_training_geometry_ignores_heldout_and_labels(self):
        data, x, _ = fixture()
        first = fit_fold(data, x, list(range(60)))
        changed = x.toarray(); changed[120:] *= 1e9; changed[120:, 1] *= -1
        for group in data.groups:
            group['candidates'] = list(reversed(group['candidates']))
        second = fit_fold(data, sparse.csr_matrix(changed), list(reversed(range(60))))
        np.testing.assert_array_equal(first.rotation, second.rotation)
        np.testing.assert_array_equal(first.scale, second.scale)

    def test_validation_acceptance_and_ties_keep_raw(self):
        self.assertEqual(choose_representation(.9, .8), 'raw')
        self.assertEqual(choose_representation(.8, .8), 'raw')
        self.assertEqual(choose_representation(.8, .9), 'folded')

    def test_reconstruction_and_feature_order_are_binding(self):
        data, x, _ = fixture()
        fold = fit_fold(data, x, list(range(80)), columns=[17, 5])
        transformed = fold.transform(x, columns=[17, 5])
        np.testing.assert_allclose(fold.inverse(transformed), x.toarray(), rtol=1e-12, atol=1e-12)
        with self.assertRaisesRegex(ValueError, 'feature order'):
            fold.transform(x, columns=[5, 17])

    def test_insufficient_evidence_keeps_raw_coordinates(self):
        data, x, _ = fixture()
        fold = fit_fold(data, x, list(range(10)))
        self.assertEqual(fold.status, 'unfolded_insufficient_groups')
        np.testing.assert_array_equal(fold.transform(x).toarray(), x.toarray())
