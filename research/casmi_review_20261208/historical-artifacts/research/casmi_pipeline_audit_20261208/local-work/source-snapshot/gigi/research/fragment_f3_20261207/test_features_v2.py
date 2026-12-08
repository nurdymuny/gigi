"""Metadata amendment controls; synthetic values, no dataset/holdout reads."""
import unittest

import numpy as np

import features
import features_v2 as amended
from test_features import planted_pair, STRATUM


class AmendedFeaturesTests(unittest.TestCase):
    def test_singleton_arrays_preserve_real_energy(self):
        for raw in ([20.0], np.asarray([20.0]), 20.0, [20.0, 20.0]):
            with self.subTest(raw=raw):
                decoded = amended.decode_energy(raw)
                self.assertEqual(decoded["scalar"], 20.0)
                self.assertEqual(decoded["status"], "single_energy")
                self.assertTrue(decoded["raw_values"])

    def test_mixed_energies_are_not_averaged(self):
        raw = [20.0, 40.0, 60.0]
        decoded = amended.decode_energy(raw)
        self.assertEqual(decoded["raw_values"], raw)
        self.assertTrue(np.isnan(decoded["scalar"]))
        self.assertEqual(decoded["status"], "mixed_energy")

    def test_invalid_entries_are_not_filtered_into_a_singleton(self):
        for raw in ([20.0, np.nan], [-1.0, 20.0], [np.inf], "invalid"):
            with self.subTest(raw=raw):
                decoded = amended.decode_energy(raw)
                self.assertTrue(np.isnan(decoded["scalar"]))
                self.assertEqual(decoded["status"], "invalid")
        for raw in (None, []):
            self.assertEqual(amended.decode_energy(raw)["status"], "missing")

    def test_ranking_signal_exists_with_array_energies(self):
        a, b = planted_pair()
        fa = amended.aggregate(a, [np.asarray([10.]), np.asarray([30.])], [STRATUM] * 2)
        fb = amended.aggregate(b, [np.asarray([10.]), np.asarray([30.])], [STRATUM] * 2)
        np.testing.assert_array_equal(fa[:24], fb[:24])
        np.testing.assert_allclose([fa[34], fb[34]], [.03, -.03], rtol=0, atol=1e-15)
        self.assertGreater(fa[34], fb[34])
        scaled = amended.aggregate(a, [[20.], [60.]], [STRATUM] * 2)
        self.assertAlmostEqual(scaled[34], fa[34] / 2, places=15)

    def test_relationship_removal_still_erases_array_energy_signal(self):
        a, b = planted_pair(ablate=True)
        fa = amended.aggregate(a, [[10.], [30.]], [STRATUM] * 2)
        fb = amended.aggregate(b, [[10.], [30.]], [STRATUM] * 2)
        self.assertEqual(fa[34], 0.0)
        self.assertEqual(fb[34], 0.0)

    def test_unknown_strata_never_create_slope(self):
        a, _ = planted_pair()
        for unknown in (None, np.nan, "", "nan", "<unknown>", " None "):
            key = (STRATUM[0], STRATUM[1], unknown, STRATUM[3])
            with self.subTest(unknown=unknown):
                result = amended.aggregate(a, [[10.], [30.]], [key] * 2)
                np.testing.assert_array_equal(result[24:36], np.zeros(12))
                np.testing.assert_array_equal(result[36:], [1., 0.])

    def test_known_fraction_separate_from_stratum_completeness(self):
        a, _ = planted_pair()
        key = (STRATUM[0], STRATUM[1], STRATUM[2], "")
        result = amended.aggregate(a, [[10.], [30.]], [key] * 2)
        self.assertEqual(result[36], 1.0)
        self.assertEqual(result[37], 0.0)

    def test_means_and_variability_unchanged_by_amendment(self):
        a, _ = planted_pair()
        old = features.aggregate(a, [10., 30.], [STRATUM] * 2)
        new = amended.aggregate(a, [[10.], [20., 40., 60.]], [STRATUM] * 2)
        np.testing.assert_array_equal(old[:24], new[:24])
        np.testing.assert_array_equal(new[24:36], np.zeros(12))
        np.testing.assert_array_equal(new[36:], [.5, 0.])

    def test_metadata_array_shapes_and_joint_permutation(self):
        a, _ = planted_pair()
        forward = amended.aggregate(a, [[10.], [30.]], [STRATUM] * 2)
        reversed_rows = amended.aggregate(a[::-1], [[30.], [10.]], [STRATUM] * 2)
        np.testing.assert_array_equal(forward, reversed_rows)
        np.testing.assert_array_equal(amended.aggregate([], [], []), np.zeros(38))
        with self.assertRaisesRegex(ValueError, "length mismatch"):
            amended.aggregate(a, [[10.]], [STRATUM] * 2)


if __name__ == "__main__":
    unittest.main()
