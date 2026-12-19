import unittest
from fractions import Fraction as F
from itertools import permutations
from collections import Counter
from quadrature import *

class Tests(unittest.TestCase):
    def test_signed_arithmetic(self):
        for x,y in [(F(-1,3),F(2,7)),(F(1,3),F(-2,7)),(F(-3,5),F(-2,7))]:
            a,b=Ball.rational(x,32),Ball.rational(y,32)
            for z,ref in [(a+b,x+y),(a-b,x-y),(a*b,x*y),(a/b,x/y),(a**3,x**3)]: self.assertTrue(z.contains(ref))
    def test_zero_divisor(self):
        with self.assertRaises(ZeroDivisionError): Ball.rational(1,32)/Ball(-1,1,32)
    def test_moment_reference(self):
        self.assertEqual(exact_moment((0,0,0,0)),1)
        self.assertEqual(exact_moment((1,0,0,0)),F(1,4))
        self.assertEqual(exact_moment((1,1,0,0)),F(1,20))
        self.assertEqual(exact_moment((2,0,0,0)),F(1,10))
    def test_gauss_1d(self):
        for a in (0,1,2):
            t,w=gauss(a,96)
            for d in range(8):self.assertTrue(sum(y*x**d for x,y in zip(t,w)).contains(beta(d,a)))
            self.assertTrue(all(y.lo>0 for y in w))
    def test_rule_symmetry_and_normalization(self):
        r=certified_rule(96);self.assertEqual(len(r),1536)
        self.assertTrue(sum(w for l,w in r).contains(1))
        c=Counter(r)
        for p in permutations(range(4)):self.assertEqual(c,Counter((tuple(l[i] for i in p),w) for l,w in r))
    def test_moment_convergence_and_degree8_control(self):
        a=audit_certified(64,9);b=audit_certified(96,9);c=audit_certified(128,9)
        for r in (a,b,c):
            self.assertTrue(all(x[2] for x in r[:8]));self.assertFalse(r[8][2]);self.assertFalse(r[9][2])
        self.assertLess(max(x[0] for x in b[:8]),max(x[0] for x in a[:8])/10**8)
        self.assertLess(max(x[0] for x in c[:8]),F(1,10**30))
        self.assertTrue(F(7,1000)<c[8][0]<F(8,1000))
    def test_binary64(self):
        b=audit_binary();self.assertLess(max(b[:8]),F(3,10**15));self.assertTrue(F(7,1000)<b[8]<F(8,1000))
if __name__=='__main__':unittest.main()
