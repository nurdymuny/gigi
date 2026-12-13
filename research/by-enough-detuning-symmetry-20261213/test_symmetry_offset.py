import unittest

import sympy as sp

from symmetry_offset import prove_offset
from finite_gaps import joint_bases


class SymmetryControls(unittest.TestCase):
    def setUp(self):
        x = self.x = sp.Symbol("x", real=True)
        self.charges = [-4, -2, 2, 4, -1, 1]
        self.s = sp.zeros(6)
        for i, q in enumerate(self.charges):
            self.s[self.charges.index(-q), i] = -1 if abs(q) == 4 else 1
        self.frames = joint_bases(self.s, self.charges, 6)
        self.b0 = sp.diag(0, x+7, x+7, 0, 11, 11)
        self.b1 = sp.zeros(6)
        self.b1[1, 0], self.b1[0, 1] = 2+sp.I, 2-sp.I
        self.b1[2, 3], self.b1[3, 2] = -2-sp.I, -2+sp.I
        self.b2 = sp.diag(x+3, 0, 0, x+3, 0, 0)

    def prove(self):
        return prove_offset((self.b0, self.b1, self.b2), self.s, self.charges, 6, self.frames)

    def test_matches_exact_inverse(self):
        proof = self.prove()
        twist, bath = [0, 3], [1, 2]
        w = self.b1.extract(bath, twist)
        direct = self.b2.extract(twist, twist)
        virtual = w.H*self.b0.extract(bath, bath).inv()*w
        self.assertNotEqual(direct, sp.zeros(2))
        self.assertNotEqual(virtual, sp.zeros(2))
        want = (self.x+3-5/(self.x+7))*sp.eye(2)
        self.assertEqual((direct-virtual-want).applyfunc(sp.simplify), sp.zeros(2))
        self.assertEqual(proof["model_offset_when_invertible"], "0")
        self.assertEqual(proof["bath_halfturn_dimensions"], {"minus": 1, "plus": 1})

    def test_refuses_cross_sign_response(self):
        self.b1[1, 3] = self.b1[3, 1] = 1
        self.b1[2, 0] = self.b1[0, 2] = -1
        with self.assertRaisesRegex(ValueError, "signed virtual support"):
            self.prove()

    def test_refuses_unequal_virtual_response(self):
        self.b1[2, 3] = self.b1[3, 2] = -1
        with self.assertRaisesRegex(ValueError, "virtual equivariance"):
            self.prove()

    def test_refuses_direct_cross_coupling(self):
        self.b2[0, 3] = self.b2[3, 0] = 1
        with self.assertRaisesRegex(ValueError, "direct twist form"):
            self.prove()

    def test_refuses_mislabelled_folded_twists(self):
        self.frames[0, 1], self.frames[0, -1] = self.frames[0, -1], self.frames[0, 1]
        with self.assertRaisesRegex(ValueError, "folded twist parity"):
            self.prove()


if __name__ == "__main__":
    unittest.main()
