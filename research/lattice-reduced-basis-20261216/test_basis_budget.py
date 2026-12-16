import unittest

import numpy as np
from flint import arb

from basis_budget import (
    Refusal, check_orbit, disjoint_max, exact_rank, frobenius_defect, seed,
)


class BasisControls(unittest.TestCase):
    def test_left_rotation_enlarges_max_entry_but_not_frobenius(self):
        B = np.array([[3, -4, 0], [4, 3, 0], [0, 0, 5]]) / 5
        R = np.array([[1.0], [1.0], [0.0]])
        self.assertGreater(np.abs(B.T @ R).max(), np.abs(R).max())
        self.assertAlmostEqual(np.linalg.norm(B.T @ R), np.linalg.norm(R))
        T = R[None]
        defect = T @ np.eye(1) - B @ T
        self.assertGreater(float(frobenius_defect(T, np.eye(1)[None], B[None], arb(0), arb(0), arb(2))),
                           np.linalg.norm(defect))

    def test_integer_needs_an_isolating_interval(self):
        self.assertEqual(exact_rank(arb(1, 0.1), 3), 1)
        with self.assertRaises(Refusal):
            exact_rank(arb(1, 1), 3)
        with self.assertRaises(Refusal):
            exact_rank(arb(1.4, 0.1), 3)

    def test_nontrivial_orbit_and_wrong_proposal(self):
        D = np.ones((2, 1, 1), dtype=complex)
        B = np.array([np.eye(3), np.diag([1, -1, -1])])
        T = np.array([[[1], [0], [0]]], dtype=complex)
        r = check_orbit(T, D, B, np.eye(1), 5, arb(0), arb(0))
        self.assertEqual(r["rank"], 1)
        self.assertLess(r["distance"], 1e-9)
        with self.assertRaisesRegex(Refusal, "Gram"):
            check_orbit(T[:, [1, 0, 2], :], D, B, np.eye(1), 5, arb(0), arb(0))

    def test_duplicate_and_invalid_real_candidate(self):
        D = np.ones((1, 1, 1), dtype=complex)
        B = np.eye(3)[None]
        T = np.eye(3, dtype=complex)[:, :, None]
        T[2] = T[1]
        with self.assertRaisesRegex(Refusal, "Gram"):
            check_orbit(T, D, B, np.eye(1), 2, arb(0), arb(0))
        with self.assertRaisesRegex(Refusal, "real"):
            check_orbit(1j * T, D, B, np.eye(1), 2, arb(0), arb(0))
        with self.assertRaises(Refusal):
            seed(np.array([[0, 1], [-1, 0]]))

    def test_empty_rank_and_disjoint_support(self):
        D = np.array([[[1.0]], [[-1.0]]])
        B = np.repeat(np.eye(3)[None], 2, axis=0)
        r = check_orbit(np.empty((0, 3, 1)), D, B, np.eye(1), 1, arb(0), arb(0))
        self.assertEqual(r, {"rank": 0, "gram": 0.0, "distance": 0.0})
        self.assertEqual(disjoint_max([0.1, 0.2]), 0.2)
        self.assertEqual(disjoint_max([]), 0.0)


if __name__ == "__main__":
    unittest.main()
