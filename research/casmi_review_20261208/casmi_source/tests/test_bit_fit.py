import unittest
import numpy as np
from scipy import sparse
from casmi.bit_fit import Dataset, prepare_training, fit_correction, predict


class BitFitContracts(unittest.TestCase):
    def fixture(self):
        groups = [dict(key=f'key{i}', candidates=[f'key{i}', f'wrong{i}']) for i in range(6)]
        baseline = np.zeros(12)
        x = sparse.csr_matrix(np.tile([[2., 0.], [0., 1.]], (6, 1)))
        return Dataset(groups, np.array([2] * 6), baseline), x

    def test_training_independent_of_heldout_measurements(self):
        data, x = self.fixture()
        first = prepare_training(data, x, [0, 1, 2, 3])
        changed = x.toarray(); changed[8:] *= 1e8
        data.baseline[8:] = 1e8
        second = prepare_training(data, sparse.csr_matrix(changed), [0, 1, 2, 3])
        np.testing.assert_array_equal(first.scale, second.scale)
        self.assertEqual(first.beta, second.beta)
        np.testing.assert_allclose(fit_correction(first, .1)['coefficients'], fit_correction(second, .1)['coefficients'])

    def test_correction_fits_planted_bit_and_zero_retains_baseline(self):
        data, x = self.fixture()
        prepared = prepare_training(data, x, [0, 1, 2, 3])
        model = fit_correction(prepared, .01)
        scores = predict(model, x, data.baseline)
        self.assertTrue(np.all(scores[::2] > scores[1::2] + 1))
        model['coefficients'] = np.zeros(2)
        np.testing.assert_array_equal(predict(model, x, data.baseline), model['beta'] * data.baseline)
