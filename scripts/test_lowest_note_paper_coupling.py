import math
import unittest

import numpy as np

from lowest_note_kinetic_block import Block, Pair, matrix_modes
from check_lowest_note_paper_coupling import audit_scale, paper_gamma, verify_mutants


class PaperCouplingTests(unittest.TestCase):
    def test_canonical_kinetic_term_uses_paper_coupling(self):
        for g2, expected in ((0.002, 0.016), (0.004, 0.032)):
            self.assertEqual(paper_gamma(g2), expected)
            audit_scale(expected, g2)
            with self.assertRaisesRegex(ValueError, "kinetic normalization"):
                audit_scale(g2/(2*math.pi**2*math.sqrt(3)), g2)

    def test_matrix_oracle_reports_mass_normalized_weights(self):
        block = Block(2.1, 0.016, 0.7, (Pair(4, 2.2, 1.),))
        frequencies, weights = matrix_modes(block)
        self.assertLess(frequencies[0], frequencies[1])
        np.testing.assert_allclose(weights.sum(axis=0), [1, 1], rtol=0, atol=1e-14)
        self.assertGreater(weights[1, 0], 0.05)

    def test_mutations_at_both_registered_scales(self):
        for g2 in (0.002, 0.004):
            block = Block(2.21, paper_gamma(g2), 0.24,
                          (Pair(2, 2.2737, 0.0012), Pair(4, 2.2666, 3.47)))
            names = verify_mutants(block, g2/(2*math.pi**2*math.sqrt(3)))
            self.assertEqual(set(names), {"wrong_scale", "omit_static", "forward_only",
                                          "shift_pole", "drop_j2", "identical_pair_factor"})


if __name__ == "__main__":
    unittest.main()
