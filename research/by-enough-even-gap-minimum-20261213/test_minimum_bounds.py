from fractions import Fraction as Q
import unittest

from flint import acb, acb_mat, arb, ctx

from minimum_bounds import (derivative, even_gap_lower, exterior_detuning,
                            local_coupling_lower, require_separation, witness_gap)


class PlantedMinimum(unittest.TestCase):
    def setUp(self):
        ctx.prec = 160

    def test_exact_derivative_includes_moving_inverse(self):
        # P is a Hermitian 2x2 model with A=2+x and V=(1+3x, 2+ix).
        direct_prime = acb_mat([[7, 1], [1, 4]])
        v = acb_mat([[1, 2]])
        vp = acb_mat([[3, acb(0, 1)]])
        result = derivative(direct_prime, acb_mat([[1]]), v, vp, acb_mat([[arb("1/2")]]))
        cross = acb(arb("-3/2"), arb("-1/2"))
        self.assertEqual(result, acb_mat([[arb("17/4"), cross], [cross.conjugate(), 5]]))

    def test_signed_fence_includes_center_offset(self):
        # For d(x)=1/8-2x, the weaker side meets the fence at d=-3/8.
        self.assertEqual(exterior_detuning(arb(2), arb("1/8"), Q(1, 4)), arb("3/8"))
        # A 3-4-5 control: sqrt(3^2+4^2)-1/4 = 19/4.
        self.assertEqual(even_gap_lower(arb(3), arb(2), arb("1/4")), arb("19/4"))

    def test_local_coupling_subtracts_variation(self):
        self.assertEqual(local_coupling_lower(arb(2), arb("1/4"), Q(1, 2), arb(1)), arb("15/8"))

    def test_witness_refuses_wrong_inertia(self):
        windows = ((Q(1), Q(2)), (Q(5), Q(6)))
        self.assertEqual(witness_gap(windows, [0, 1, 1, 2]), (Q(3), Q(5)))
        with self.assertRaisesRegex(ValueError, "center inertia"):
            witness_gap(windows, [0, 1, 2, 1])

    def test_exterior_separation_must_be_strict(self):
        self.assertEqual(require_separation(arb(6), Q(5), Q(1, 2)), Q(1))
        with self.assertRaisesRegex(ValueError, "exterior comparison"):
            require_separation(arb(5), Q(5), Q(0))

    def test_fence_refuses_nonpositive_detuning(self):
        with self.assertRaisesRegex(ValueError, "detuning fence"):
            exterior_detuning(arb(2), arb(1), Q(1, 2))


if __name__ == "__main__":
    unittest.main()
