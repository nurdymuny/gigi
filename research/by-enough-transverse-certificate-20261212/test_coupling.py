import unittest

import sympy as sp
from flint import acb_mat, arb

from coupling import (block, coefficients, coupling_entry, interval, pair_norm,
                      normalized_chart, verified_solve, verify_support)


class PlantedControls(unittest.TestCase):
    def test_verified_bounded_solve(self):
        a = acb_mat([[interval("2", "201/100")]])
        z, contraction = verified_solve(a, acb_mat([[1]]))
        self.assertTrue(z[0, 0].real.contains(arb("100/201")))
        self.assertTrue(z[0, 0].real.contains(arb("1/2")))
        self.assertTrue(contraction < arb("1/2"))

    def test_chart_normalizes_field_not_gauge_multiplier(self):
        # Kernel vector (1,0,2); the last coordinate is a gauge multiplier.
        a = acb_mat([[0, -2, 0], [-2, 0, 1], [0, 1, 0]])
        v, pivot, _ = normalized_chart(a, 2)
        self.assertEqual(pivot, 0)
        self.assertEqual(v, acb_mat([[1], [0], [2]]))

    def test_both_moving_gauge_couplings(self):
        field = [-4, 0, 4, -2, 2]
        charges = field + [-2, 2]
        h0, h1, h2 = (sp.zeros(5) for _ in range(3))
        g0, g1 = (sp.zeros(5, 2) for _ in range(2))
        for t, k, a, direct in ((0, 0, 2, 5), (2, 1, 3, 7)):
            middle = k+3
            g0[middle, k] = g1[1, k] = g1[t, k] = 1
            h1[t, middle] = h1[middle, t] = a
            h2[t, 1] = h2[1, t] = direct
        b0, b1, b2 = coefficients((h0, h1, h2), (g0, g1), 0)
        verify_support((b0, b1, b2), charges)
        b0, b1, b2 = [acb_mat([[int(x) for x in row] for row in b.tolist()])
                      for b in (b0, b1, b2)]
        values = []
        for t, charge in ((0, -2), (2, 2)):
            mid = [i for i, q in enumerate(charges) if q == charge]
            c, _ = coupling_entry(block(b2, [t], [1]), block(b1, [t], mid),
                                  block(b0, mid, mid), block(b1, mid, [1]), acb_mat([[1]]))
            values.append(c)
        self.assertEqual(values, [3, 4])
        self.assertTrue(pair_norm(values).contains(arb(5)))
        self.assertTrue(pair_norm(values) > arb("499/100"))

    def test_cancellation_is_not_a_certified_opening(self):
        one = acb_mat([[1]])
        c, _ = coupling_entry(one, one, one, one, one)
        self.assertEqual(c, 0)
        self.assertFalse(pair_norm([c, c]) > arb("1/10"))

    def test_refuses_singular_or_unresolved_inverse(self):
        with self.assertRaisesRegex(ValueError, "invertibility"):
            verified_solve(acb_mat([[interval("-1", "1")]]), acb_mat([[1]]))

    def test_refuses_wrong_charge_support(self):
        a = sp.Matrix([[0, 1], [1, 0]])
        with self.assertRaisesRegex(ValueError, "charge support"):
            verify_support((0*a, a, 0*a), [-4, 0])


if __name__ == "__main__":
    unittest.main()
