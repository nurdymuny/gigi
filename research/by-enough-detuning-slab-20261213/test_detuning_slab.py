from fractions import Fraction as Q
import unittest

from flint import acb_mat, arb, ctx

from detuning_slab import (PAD, adjacent_gaps, centered_projection, count_and_box,
                           interval)


class PlantedControls(unittest.TestCase):
    def setUp(self):
        ctx.prec = 160

    def test_centered_contraction_and_off_center_response(self):
        coeffs = tuple(acb_mat(a) for a in
                       ([[2, 0], [0, 3]], [[3, 4], [4, 0]], [[5, 6], [6, 0]]))
        z = acb_mat([[1], [0]])
        reduced, cross = centered_projection(coeffs, z, arb("1/8"), [1])
        self.assertEqual(reduced[0, 0].real, arb("157/64"))
        self.assertEqual(cross[0, 0].real, arb("19/32"))
        _, cross_at_center = centered_projection(coeffs, z, arb(0), [1])
        self.assertTrue(cross_at_center[0, 0].is_zero())
        # The actual slab straddles zero; bound the same exact polynomial there.
        reduced, cross = centered_projection(coeffs, z, interval(Q(-1, 8), Q(1, 8)), [1])
        for ball, known in ((reduced[0, 0].real, ("109/64", "2", "157/64")),
                            (cross[0, 0].real, ("-13/32", "0", "19/32"))):
            self.assertTrue(ball.is_finite())
            self.assertTrue(all(ball.contains(arb(value)) for value in known))

    def test_signed_gap_endpoints(self):
        # sqrt((3/4)^2+1) = 5/4, so the exact extremes are rational.
        d, c = interval(Q(-3, 2), Q(3, 2)), arb("1/8")
        gaps = adjacent_gaps(d, c, arb(1), arb("1/128"), arb("1/256"))
        width = Q(3, 256) + PAD
        for (lo, hi), (expected_lo, expected_hi) in zip(
                gaps, ((Q(3, 8), Q(15, 8)), (Q(5, 8), Q(17, 8))), strict=True):
            self.assertLessEqual(lo, expected_lo-width)
            self.assertGreaterEqual(hi, expected_hi+width)
            self.assertLess(expected_lo-width-lo, Q("1e-7"))
            self.assertLess(hi-expected_hi-width, Q("1e-7"))

    def test_refuses_unresolved_gap(self):
        with self.assertRaisesRegex(ValueError, "adjacent gap separation"):
            adjacent_gaps(arb(2), arb(0), arb(1), arb("1/2"), arb(0))

    def test_refuses_hidden_lower_mode(self):
        with self.assertRaisesRegex(ValueError, "lower mode"):
            count_and_box((Q(-1), Q(1)), 16, 15, Q(-2), Q(2))

    def test_refuses_spectral_box_escape(self):
        with self.assertRaisesRegex(ValueError, "spectral box"):
            count_and_box((Q(-2), Q(1)), 15, 15, Q(-2), Q(2))

    def test_accepts_interior_cluster_at_exact_count(self):
        count_and_box((Q(-1), Q(1)), 15, 15, Q(-2), Q(2))


if __name__ == "__main__":
    unittest.main()
