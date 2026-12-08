import unittest
import numpy as np
from casmi.peaks import peak_digest


class PeakIdentityTests(unittest.TestCase):
    def test_order_invariant_but_bit_changes_detected(self):
        expected = peak_digest([30., 50.], [.5, 1.])
        self.assertEqual(expected, peak_digest([50., 30.], [1., .5]))
        self.assertNotEqual(expected, peak_digest([30., np.nextafter(50., 51.)], [.5, 1.]))
        self.assertNotEqual(expected, peak_digest([30., 50.], [.5, .9]))
        with self.assertRaises(ValueError):
            peak_digest([30.], [])

    def test_missing_arrays_are_not_empty_arrays(self):
        with self.assertRaises(ValueError):
            peak_digest(None, [])
        self.assertIsInstance(peak_digest([], []), str)
