from fractions import Fraction as Q
import unittest

import sympy as sp

from physical_strip import (COMPETITORS, certify_block, strip_bounds,
                            outward_hull, dyadic_endpoints, validate_inventory)

X = sp.Symbol('x', real=True)


class Controls(unittest.TestCase):
    def test_positive_uniform_block(self):
        A = sp.Matrix([[3+X, 1], [1, 2-X/4]])
        proof = certify_block(A, X, Q(0), Q(1))
        self.assertIsNotNone(proof)
        self.assertEqual(len(proof), 2)
        # The repeated first pivot decorrelates in the interval recurrence.
        self.assertGreaterEqual(min(proof), Q(13,10))

    def test_positive_diagonals_can_have_negative_second_pivot(self):
        self.assertIsNone(certify_block(sp.Matrix([[1,2],[2,1]]), X, Q(0), Q(1)))

    def test_endpoints_and_midpoint_are_not_an_interval(self):
        p = (X-sp.Rational(1,4))**2-sp.Rational(1,64)
        self.assertTrue(all(p.subs(X,q) > 0 for q in (0, sp.S.Half, 1)))
        self.assertLess(p.subs(X,sp.Rational(1,4)), 0)
        self.assertIsNone(certify_block(sp.Matrix([[p]]), X, Q(0), Q(1)))

    def test_zero_pivot_refuses_strict_certificate(self):
        self.assertIsNone(certify_block(sp.diag(1,0), X, Q(1), Q(1)))

    def test_outward_hull_and_endpoint_overlap(self):
        left, right = Q(-2,7), Q(4,13)
        a, b = dyadic_endpoints(outward_hull(left,right))
        self.assertLess(a, left)
        self.assertGreater(b, right)
        self.assertLess(left-a, Q(1,2**90))
        self.assertLess(b-right, Q(1,2**90))
        a = Q(-371582,10**6)
        s = Q(-351581,10**6)
        d = Q(1,10**9)
        self.assertEqual(strip_bounds((a,a+d),(s-d,s)), (a+Q(1,50),s))
        with self.assertRaisesRegex(ValueError, 'gap'):
            strip_bounds((a,a+d), (a+Q(1,50),a+Q(1,50)+2*d))

    def test_inventory_refuses_missing_substituted_and_duplicate(self):
        keys = sorted(COMPETITORS)
        self.assertEqual(len(keys), 116)
        validate_inventory(keys)
        with self.assertRaisesRegex(ValueError, 'coverage'):
            validate_inventory(keys[:-1])
        with self.assertRaisesRegex(ValueError, 'coverage'):
            validate_inventory(keys[:-1]+[(4,0)])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            validate_inventory(keys+[keys[0]])


if __name__ == '__main__':
    unittest.main()
