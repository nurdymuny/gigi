import math
import unittest

import numpy as np

from lowest_note_kinetic_block import (
    Block, Pair, bracket_roots, constant_mass, control_block, frequency_roots,
    matrix_frequencies, neutral_direction, ordered_strength, symmetric_strength, verify_parity,
)


class LowBlockTests(unittest.TestCase):
    def test_neutral_projection_recovers_only_roundoff_scale_leakage(self):
        neutral = np.diag([0., 1, 1])/math.sqrt(2)
        charged = np.diag([0., 1, -1])/math.sqrt(2)
        axis = np.array([[0., 0., 0.], [0., 0., -1.], [0., 1., 0.]])
        projected, removed = neutral_direction(neutral+4e-8*charged, axis)
        np.testing.assert_allclose(projected, neutral, atol=1e-14, rtol=0)
        self.assertAlmostEqual(removed, 4e-8, delta=1e-15)
        with self.assertRaisesRegex(ValueError, "neutral contamination"):
            neutral_direction(neutral+1e-3*charged, axis)

    def test_exact_fixture_checks_both_roots(self):
        # K = [[73, 36], [36, 52]] / 25, Z = identity.
        delta = math.sqrt(52/25)
        block = Block(math.sqrt(25/13), 1, 0, (Pair(2, delta, (36/25)**2/(2*delta)),))
        for solver in (frequency_roots, matrix_frequencies):
            np.testing.assert_allclose(solver(block), [1, 2], atol=5e-11, rtol=0)

    def test_resonance_disqualifies_constant_mass(self):
        block = Block(2, 0.002, 0, (Pair(2, 2.001, 0.5),))
        roots = verify_parity(block)
        self.assertGreater(abs(roots[0]-constant_mass(block)), 0.002)

    def test_forbidden_or_missing_channel_fails(self):
        j2, j4 = Pair(2, 2.27367, 0.05), Pair(4, 2.26661, 0.5)
        control_block("H", 2.18021, 0.002, 0, (j2,))
        control_block("C", 2.21331, 0.002, 0, (j2, j4))
        with self.assertRaisesRegex(ValueError, "charge inventory"):
            control_block("H", 2.18021, 0.002, 0, (j2, j4))
        with self.assertRaisesRegex(ValueError, "charge inventory"):
            control_block("C", 2.21331, 0.002, 0, (j4,))

    def test_ordered_and_normalized_pair_counts(self):
        D = np.array([[2., 3.], [3., 4.]])
        target = 3*(2**2 + 4**2 + 2*3**2)/(8*1.5**2)
        self.assertAlmostEqual(ordered_strength(D, 1.5, 3), target)
        self.assertAlmostEqual(symmetric_strength(D, 1.5, 3), target)
        wrong_identical = 3*(2*2**2 + 2*4**2 + 2*3**2)/(8*1.5**2)
        wrong_left_count = 3*target
        control = Block(2, 0.002, 0, (Pair(2, 3, target),))
        for mutant in (wrong_identical, wrong_left_count):
            self.assertNotAlmostEqual(mutant, target)
            wrong = Block(2, 0.002, 0, (Pair(2, 3, mutant),))
            with self.assertRaisesRegex(ValueError, "frequency parity"):
                verify_parity(control, candidate=frequency_roots(wrong))

    def test_root_oracle_rejects_three_physics_mutations(self):
        block = Block(2.1, 0.018, 0.2,
                      (Pair(2, 2.25, 0.35), Pair(4, 2.27, 0.15)))
        j2, j4 = block.pairs
        chi0 = sum(2*p.strength/p.delta for p in block.pairs)
        no_static = Block(math.sqrt(block.slow**2-block.gamma*chi0),
                          block.gamma, block.coulomb, block.pairs)
        shifted = Block(block.slow, block.gamma, block.coulomb,
                        (Pair(2, j2.delta+0.005, j2.strength), j4))
        def forward_only(x):
            z = math.sqrt(x)
            chi = sum(p.strength*(1/(p.delta-z)-1/p.delta) for p in block.pairs)
            return block.slow**2-(1-block.gamma*block.coulomb)*x-block.gamma*chi
        # Use locations where sqrt preserves the sign on each side of the pole.
        forward = bracket_roots([p.delta**2 for p in block.pairs], forward_only, pad=1e-12)
        for reason, actual in (("shift_pole", frequency_roots(shifted)),
                               ("omit_static", frequency_roots(no_static)),
                               ("forward_only", forward)):
            with self.subTest(reason=reason):
                with self.assertRaisesRegex(ValueError, "frequency parity"):
                    verify_parity(block, candidate=actual)

    def test_invalid_resolvents_refuse(self):
        with self.assertRaisesRegex(ValueError, "positive metric"):
            frequency_roots(Block(2, 1, 2, (Pair(2, 2.01, 0.5),)))
        with self.assertRaisesRegex(ValueError, "distinct poles"):
            frequency_roots(Block(2, 0.01, 0, (Pair(2, 2.1, 0.5), Pair(4, 2.1, 0.4))))
        with self.assertRaisesRegex(ValueError, "positive residues"):
            frequency_roots(Block(2, 0.01, 0, (Pair(2, 2.1, 0),)))


if __name__ == "__main__":
    unittest.main()
