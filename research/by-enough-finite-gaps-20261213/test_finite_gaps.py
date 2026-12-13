from fractions import Fraction as Q
import unittest

from flint import acb_mat, arb
import sympy as sp

from finite_gaps import certified_inertia, isolate_three, joint_bases, structured_remainder


def m(value):
    return acb_mat([[value]])


class PlantedControls(unittest.TestCase):
    def test_joint_basis_covers_all_four_sign_classes(self):
        s = sp.diag(sp.Matrix([[0, 1], [1, 0]]), sp.Matrix([[0, -1], [-1, 0]]))
        bases = joint_bases(s, [-2, 2, -1, 1], 4)
        self.assertEqual(set(bases), {(0, -1), (0, 1), (1, -1), (1, 1)})
        for (qp, sign), (u, charges, nf) in bases.items():
            self.assertEqual((u.cols, nf), (1, 1))
            self.assertEqual(charges[0] % 2, qp)
            self.assertEqual(s*u, sign*u)

    def test_remainder_against_exact_schur_oracle(self):
        # V^2/5 - (2,3) [[3,1],[1,7]]^-1 (2,3)^T = 9/5 - 43/20.
        result, _ = structured_remainder(m(3), m(7), m(1), m(2), m(3),
                                         m(arb("1/5")), m(2))
        self.assertTrue(result[0, 0].real.contains(arb("-7/20")))
        self.assertTrue(result[0, 0].imag.contains(0))

    def test_verified_inertia_under_non_diagonal_congruence(self):
        proof = certified_inertia(acb_mat([[0, 2], [2, 0]]))
        self.assertEqual(proof["negative"], 1)
        self.assertEqual(proof["positive"], 1)

    def test_refuses_unresolved_inertia(self):
        with self.assertRaisesRegex(ValueError, "inertia"):
            certified_inertia(m(arb(0, 1)))

    def test_isolation_with_two_distinct_gaps(self):
        result = isolate_three([arb(1), arb(9)], arb(4), Q(1, 10), Q(1, 20),
                               4, 4, Q(0), Q(10))
        lo, hi = result["gaps"][0]
        self.assertTrue(lo < 3 < hi)
        lo, hi = result["gaps"][1]
        self.assertTrue(lo < 5 < hi)

    def test_refuses_hidden_lower_mode(self):
        with self.assertRaisesRegex(ValueError, "lower mode"):
            isolate_three([arb(1), arb(9)], arb(4), Q(1, 10), Q(1, 20),
                          5, 4, Q(0), Q(10))


if __name__ == "__main__":
    unittest.main()
