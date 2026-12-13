import unittest

import numpy as np
from numpy.testing import assert_allclose

from transverse import center, reduced_model, slice_jet


class PlantedControls(unittest.TestCase):
    def test_moving_slice_coefficients(self):
        # G=(e,0,1); the moving first slice column is (1,0,-e)/sqrt(1+e^2).
        h = np.array([[4., 0., 3.], [0., 5., 0.], [3., 0., 7.]])
        g = np.array([[0.], [0.], [1.]])
        ge = np.array([[1.], [0.], [0.]])
        a0, a1, a2 = slice_jet((h, 0*h, 0*h), (g, ge), np.eye(3)[:, :2], g)
        assert_allclose(a0, np.diag([4, 5]))
        assert_allclose(a1, np.diag([-6, 0]))
        assert_allclose(a2, np.diag([3, 0]))

    def test_virtual_correction_is_not_optional(self):
        a0 = np.diag([0., 0., 0., 2.])
        a1 = np.zeros((4, 4))
        a1[:3, 3] = a1[3, :3] = v = np.array([2., 1., 2.])
        m = reduced_model(a0, a1, np.zeros_like(a0), a0, np.eye(4)[:, :3], 0)
        assert_allclose(m["first"], np.zeros((3, 3)))
        assert_allclose(m["second"], -np.outer(v, v)/2)

    def test_three_mode_center_and_both_gaps(self):
        m = dict(first=np.zeros((3, 3)), slope=np.diag([0., 3., 0.]),
                 second=np.array([[5., 3., 0.], [3., -1., 4.], [0., 4., 5.]]))
        c = center(m)
        self.assertEqual(c["offset"], 2)
        self.assertEqual(c["mixing"], 5)
        assert_allclose(c["eigenvalues"], [0, 5, 10], atol=1e-13)
        assert_allclose(c["gaps"], [5, 5])

    def test_zero_mixing_does_not_manufacture_an_opening(self):
        self.assertIsNone(center(dict(first=np.zeros((3, 3)),
                                     slope=np.diag([0., 3., 0.]), second=np.eye(3))))

    def test_refuses_first_order_coupling(self):
        first = np.zeros((3, 3))
        first[0, 1] = first[1, 0] = .1
        with self.assertRaisesRegex(ValueError, "first-order"):
            center(dict(first=first, slope=np.diag([0., 3., 0.]), second=np.eye(3)))

    def test_refuses_nonisolated_cluster(self):
        a = np.diag([0., 0., 0., 1e-5])
        with self.assertRaisesRegex(ValueError, "isolated"):
            reduced_model(a, 0*a, 0*a, 0*a, np.eye(4)[:, :3], 0)


if __name__ == "__main__":
    unittest.main()
