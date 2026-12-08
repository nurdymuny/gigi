import unittest
import numpy as np
from scipy import sparse
from casmi.bit_experiment import reserve_keys, compress_pairs, listwise_value_gradient, bit_contributions


class BitContracts(unittest.TestCase):
    def test_reservation_excludes_every_opened_identity(self):
        old = {'old_a', 'old_b'}
        eligible = old | {f'fresh_{i}' for i in range(40)}
        result = reserve_keys(eligible, old, validation=5, test=7)
        self.assertFalse(set(result) & old)
        self.assertEqual(sum(v == 'test' for v in result.values()), 7)
        self.assertEqual(sum(v == 'validation' for v in result.values()), 5)
        self.assertEqual(result, reserve_keys(reversed(sorted(eligible)), old, validation=5, test=7))

    def test_qr_preserves_unexplained_energy_and_every_subset(self):
        rng = np.random.default_rng(773)
        d = rng.normal(size=(103, 5)); y = rng.normal(size=103)
        a, b = compress_pairs([(d[:41], y[:41]), (d[41:], y[41:])])
        self.assertLessEqual(a.shape[0], 6)
        for support in [[], [0], [1, 3], list(range(5))]:
            coef = np.linalg.lstsq(d[:, support], y, rcond=1e-12)[0]
            expected = np.linalg.norm(y - d[:, support] @ coef) ** 2
            compact = np.linalg.lstsq(a[:, support], b, rcond=1e-12)[0]
            actual = np.linalg.norm(b - a[:, support] @ compact) ** 2
            self.assertAlmostEqual(actual, expected, places=10)

    def test_listwise_gradient_and_equal_molecule_weight(self):
        x = sparse.csr_matrix([[2., 0], [0, 1], [0, 0], [0, 0], [0, 0]])
        offset = np.zeros(5); starts = np.array([0, 2]); truth = np.array([0, 3])
        theta = np.array([.2, -.1]); penalty = .3
        value, gradient = listwise_value_gradient(theta, x, offset, starts, truth, penalty)
        expected = .5 * (np.logaddexp(.4, -.1) - .4 + np.log(3)) + penalty * np.dot(theta, theta) / 2
        self.assertAlmostEqual(value, expected)
        for j in range(2):
            delta = np.eye(2)[j] * 1e-6
            plus = listwise_value_gradient(theta + delta, x, offset, starts, truth, penalty)[0]
            minus = listwise_value_gradient(theta - delta, x, offset, starts, truth, penalty)[0]
            self.assertAlmostEqual(gradient[j], (plus - minus) / 2e-6, places=7)

    def test_bits_reconstruct_dot_and_respect_bit_order(self):
        bits = np.array([[1, 0, 1, 0, 0, 0, 0, 0], [0, 1, 0, 1, 0, 0, 0, 0]], dtype=np.uint8)
        packed = np.packbits(bits, axis=1)
        z = np.array([2., 3., -5., 7.])
        x = bit_contributions(packed, z)
        np.testing.assert_array_equal(x.toarray(), bits[:, :4] * z)
        np.testing.assert_array_equal(np.asarray(x.sum(axis=1)).ravel(), [-3, 10])


if __name__ == '__main__':
    unittest.main()
