"""Planted F3 representation controls; no spectra/cache/holdout is loaded."""
import sys
from pathlib import Path
import unittest

import numpy as np

sys.dont_write_bytecode = True
WORK = Path("C:/Users/nurdm/OneDrive/Documents/voracity-casmi26")
sys.path.insert(0, str(WORK))
from casmi.fragment_score import Graph, Node, Problem
from casmi.f2_fragment_rank import features as f2_features

from features import (aggregate, per_spectrum, selected_topology,
                      relationship_ablation, FEATURE_NAMES, B1_RICH_INDICES)

STRATUM = ("[M+H]+", "positive", "instrument-a", "source-a")


def paired_graph(chain):
    # Equal unary scores, assignment scores and F2 summaries; different ancestry.
    return Graph((0.4, 0.6), (
        Node("a", 0, 0.0, True),
        Node("b", 1, 0.0, not chain, ("a",) if chain else ()),
    ))


def spectrum_row(graph):
    return per_spectrum(graph, ("a", "b"), (100., 150.), 2, .5)


def planted_pair(ablate=False):
    independent, chain = paired_graph(False), paired_graph(True)
    if ablate:
        independent, chain = relationship_ablation(independent), relationship_ablation(chain)
    low, high = spectrum_row(independent), spectrum_row(chain)
    return np.asarray([low, high]), np.asarray([high, low])


class FeatureTests(unittest.TestCase):
    def test_schema_and_exact_f2_prefix(self):
        graph = paired_graph(True)
        actual = spectrum_row(graph)
        np.testing.assert_array_equal(actual[:8], f2_features(graph, ("a", "b"), (100., 150.), 2, .5))
        self.assertEqual(len(FEATURE_NAMES), 38)
        self.assertEqual(len(set(FEATURE_NAMES)), 38)
        self.assertEqual(len(B1_RICH_INDICES), 14)
        np.testing.assert_allclose(selected_topology(graph, ("a", "b")), [.4, .6, .6, .6], rtol=0, atol=1e-15)

    def test_mean_objective_is_preserved(self):
        a, _ = planted_pair()
        rich = aggregate(a, [10., 30.], [STRATUM] * 2)
        expected = np.mean([Problem(paired_graph(chain), .5).score(("a", "b")) for chain in (False, True)])
        self.assertAlmostEqual(rich[0] + rich[4], expected, places=15)

    def test_equal_mean_candidates_separate_in_fixed_energy_rank(self):
        a, b = planted_pair()
        fa = aggregate(a, [10., 30.], [STRATUM] * 2)
        fb = aggregate(b, [10., 30.], [STRATUM] * 2)
        np.testing.assert_allclose(fa[:24], fb[:24], rtol=0, atol=1e-15)
        # Declared synthetic target: root-connected descendant weight increases
        # with measured energy. The planted ranker reads only that slope; it is
        # not fitted to labels and is not asserted to be useful chemistry.
        coefficient = np.zeros(38)
        coefficient[24 + 10] = 1.0
        scores = np.asarray([fa @ coefficient, fb @ coefficient])
        np.testing.assert_allclose(scores, [.03, -.03], rtol=0, atol=1e-15)
        self.assertEqual(int(np.argmax(scores)), 0)
        self.assertGreater(scores[0], scores[1])

    def test_relationship_removal_destroys_planted_ranking_signal(self):
        a, b = planted_pair(ablate=True)
        fa = aggregate(a, [10., 30.], [STRATUM] * 2)
        fb = aggregate(b, [10., 30.], [STRATUM] * 2)
        self.assertEqual(fa[34], 0.0)
        self.assertEqual(fb[34], 0.0)
        self.assertEqual(fa[34] - fb[34], 0.0)

    def test_actual_energy_values_not_row_order(self):
        a, _ = planted_pair()
        x = aggregate(a, [10., 30.], [STRATUM] * 2)
        scaled = aggregate(a, [20., 60.], [STRATUM] * 2)
        shifted = aggregate(a, [110., 130.], [STRATUM] * 2)
        np.testing.assert_allclose(scaled[24:36], x[24:36] / 2, rtol=0, atol=1e-15)
        np.testing.assert_allclose(shifted[24:36], x[24:36], rtol=0, atol=1e-15)
        permuted_energy = aggregate(a, [30., 10.], [STRATUM] * 2)
        self.assertLess(permuted_energy[34], 0)
        self.assertAlmostEqual(permuted_energy[34], -.03, places=15)

    def test_joint_row_permutation_preserves_features(self):
        a, _ = planted_pair()
        forward = aggregate(a, [10., 30.], [STRATUM] * 2)
        reversed_rows = aggregate(a[::-1], [30., 10.], [STRATUM] * 2)
        np.testing.assert_array_equal(forward, reversed_rows)

    def test_strata_prevent_between_instrument_pseudo_slope(self):
        a, _ = planted_pair()
        other = (STRATUM[0], STRATUM[1], "instrument-b", STRATUM[3])
        x = aggregate(a, [10., 30.], [STRATUM, other])
        np.testing.assert_array_equal(x[24:36], np.zeros(12))
        np.testing.assert_array_equal(x[36:], [1., 0.])

    def test_missing_and_constant_energy_are_explicit(self):
        a, _ = planted_pair()
        for energies, expected in (([None, 30.], [.5, 0.]), ([10., 10.], [1., 0.]), ([-1., np.inf], [0., 0.])):
            with self.subTest(energies=energies):
                x = aggregate(a, energies, [STRATUM] * 2)
                np.testing.assert_array_equal(x[24:36], np.zeros(12))
                np.testing.assert_array_equal(x[36:], expected)
        np.testing.assert_array_equal(aggregate([], [], []), np.zeros(38))

    def test_orphan_support_is_not_root_reachability(self):
        graph = Graph((.2, .3, .5), (Node("a", 0, 0, False), Node("b", 1, 0, False, ("a",)), Node("c", 2, 0, True)))
        np.testing.assert_allclose(selected_topology(graph, ("a", "b", "c")), [.5, .3, 0., 0.], rtol=0, atol=1e-15)

    def test_shortest_root_path_and_parent_orientation(self):
        graph = Graph((.1, .2, .3, .4), (
            Node("a", 0, 0, True), Node("b", 1, 0, False, ("a",)),
            Node("c", 2, 0, False, ("a", "b")), Node("d", 3, 0, False, ("c",)),
        ))
        np.testing.assert_allclose(selected_topology(graph, ("a", "b", "c", "d")), [.1, .9, .9, 1.3], rtol=0, atol=1e-15)
        # a->c is the short path: treating child lists as parents or using max
        # depth would give a different ledger.

    def test_shape_and_nonfinite_refusals(self):
        with self.assertRaisesRegex(ValueError, "12 columns"):
            aggregate(np.zeros((2, 8)), [10., 30.], [STRATUM] * 2)
        with self.assertRaisesRegex(ValueError, "nonfinite"):
            aggregate(np.full((2, 12), np.nan), [10., 30.], [STRATUM] * 2)
        with self.assertRaisesRegex(ValueError, "length mismatch"):
            aggregate(np.zeros((2, 12)), [10.], [STRATUM])


if __name__ == "__main__":
    unittest.main()
