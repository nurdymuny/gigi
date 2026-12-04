"""Focused gates for the fixed-field low-block calculation."""

from dataclasses import replace
import unittest

from check_lowest_note_displaced_block import CONFIG, freeze_vertices
from lowest_note_kinetic_block import Pair, control_block, matrix_frequencies, verify_parity


class DisplacedBlockTest(unittest.TestCase):
    def test_frozen_control_preserves_local_frequencies_but_fails_parity(self):
        centre = control_block("C", 2.1, 0.016, 0.6, (Pair(2, 2.4, 0.1), Pair(4, 2.3, 3.0)))
        local = replace(centre, slow=2.15, coulomb=0.5,
                        pairs=(Pair(2, 2.45, 0.12), Pair(4, 2.35, 3.2)))
        frozen = freeze_vertices(local, centre)
        self.assertEqual(frozen.slow, local.slow)
        self.assertEqual(frozen.gamma, local.gamma)
        self.assertEqual(frozen.coulomb, centre.coulomb)
        self.assertEqual([p.delta for p in frozen.pairs], [p.delta for p in local.pairs])
        self.assertEqual([p.strength for p in frozen.pairs], [p.strength for p in centre.pairs])
        self.assertEqual(CONFIG, ((0.002, "0.002"), (0.004, "0.004")))
        verify_parity(local)
        with self.assertRaisesRegex(ValueError, "frequency parity"):
            verify_parity(local, candidate=matrix_frequencies(frozen))


if __name__ == "__main__":
    unittest.main()
