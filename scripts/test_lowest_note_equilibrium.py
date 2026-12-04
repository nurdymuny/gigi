import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from check_lowest_note_equilibrium import neutral_tree, parallel_derivative, richardson, write_evidence


class EquilibriumTests(unittest.TestCase):
    def test_bad_evidence_cannot_leave_a_partial_pass(self):
        with TemporaryDirectory() as directory:
            target = Path(directory)/"receipt.json"
            with self.assertRaises(TypeError):
                write_evidence(target, {"status": "PASS", "invalid": np.int64(1)})
            self.assertFalse(target.exists())

    def test_fixed_sources_hold_the_registered_background(self):
        m = [2*1.15/np.sqrt(3), 2*np.sqrt(2)*1.15]
        grad, hess = neutral_tree(m, 3, 1.15)
        np.testing.assert_allclose(grad, 0, atol=1e-10, rtol=0)
        self.assertAlmostEqual(np.linalg.eigvalsh(hess)[0], 2.21331319850315**2, delta=1e-6)
        self.assertGreater(np.linalg.norm(neutral_tree(m, 3, 1)[0]), 0.1)

    def test_parallel_frame_term_is_observable_off_shell(self):
        V, G, dG = (np.array(x) for x in ([[0.],[1.]], [[1.],[0.]], [[0.],[1.]]))
        H = np.array([[2., 1.], [1., 3.]])
        zero = np.zeros_like(H)
        self.assertAlmostEqual(parallel_derivative(V, G, dG, H, zero)[0, 0], -2.)
        self.assertNotAlmostEqual(parallel_derivative(V, G, 0*dG, H, zero)[0, 0], -2.)

    def test_richardson_removes_cubic_contamination(self):
        small, large = [7 + 3*h*h for h in (0.05, 0.1)]
        self.assertAlmostEqual(richardson(small, large), 7)
        self.assertNotAlmostEqual(small, 7)


if __name__ == "__main__":
    unittest.main()
