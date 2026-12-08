"""Supplementary graph -> energy features -> fitted ranking mechanism gate.

Both candidate hypotheses have identical root flags, unary matches, selected
weights, F2 scores, and feature means/variances. Only root reachability across
measured energies differs. This is synthetic instrumentation, not evidence for
a real chemical energy law or molecule-identification advantage.
"""
import sys
from pathlib import Path
import unittest

import numpy as np

sys.dont_write_bytecode = True
WORK = Path("C:/Users/nurdm/OneDrive/Documents/voracity-casmi26")
sys.path.insert(0, str(WORK))
from casmi.fragment_score import Graph, Node, Problem
from casmi.bit_fit import Dataset
from casmi.f2_fragment_rank import fit_rank
from run_ranking import predict_saved
import features_v2

STRATUM = ("[M+H]+", "positive", "planted-instrument", "planted-source")
ASSIGNMENT = ("c", "o", "r")


def topology(root_connected):
    # r is a selected root; o is a selected orphan. c is supported in either
    # graph, but only c<-r has a selected path back to a precursor root.
    return Graph((.1, .2, .7), (
        Node("c", 2, 0., False, ("r",) if root_connected else ("o",)),
        Node("o", 1, 0., False),
        Node("r", 0, 0., True),
    ))


def candidate_rows(remove_edges=False):
    root_connected, orphan_supported = topology(True), topology(False)
    if remove_edges:
        root_connected = features_v2.relationship_ablation(root_connected)
        orphan_supported = features_v2.relationship_ablation(orphan_supported)
    connected = features_v2.per_spectrum(root_connected, ASSIGNMENT, [100., 150., 200.], 3, .5)
    orphan = features_v2.per_spectrum(orphan_supported, ASSIGNMENT, [100., 150., 200.], 3, .5)
    # True has increasing selected root reachability, wrong has decreasing.
    return np.asarray([orphan, connected]), np.asarray([connected, orphan])


def planted(remove_edges=False):
    true_rows, wrong_rows = candidate_rows(remove_edges)
    true = features_v2.aggregate(true_rows, [[10.], [30.]], [STRATUM] * 2)
    wrong = features_v2.aggregate(wrong_rows, [[10.], [30.]], [STRATUM] * 2)
    groups = [dict(key=f"held_separate_true_{i}",
                   candidates=[f"wrong_{i}", f"held_separate_true_{i}"]) for i in range(24)]
    dataset = Dataset(groups, [2] * 24, np.zeros(48))
    return dataset, np.tile(np.vstack((wrong, true)), (24, 1))


class PipelineControls(unittest.TestCase):
    def test_fixed_roots_and_f2_means_do_not_explain_the_signal(self):
        root_connected, orphan_supported = topology(True), topology(False)
        self.assertEqual([node.root for node in root_connected.nodes],
                         [node.root for node in orphan_supported.nodes])
        self.assertAlmostEqual(Problem(root_connected, .5).score(ASSIGNMENT), .9, places=15)
        self.assertAlmostEqual(Problem(orphan_supported, .5).score(ASSIGNMENT), .9, places=15)
        true_rows, wrong_rows = candidate_rows()
        np.testing.assert_array_equal(true_rows[:, :8], wrong_rows[:, :8])
        # Root and parent-supported weights do not change with energy either.
        np.testing.assert_array_equal(true_rows[:, 8:10], wrong_rows[:, 8:10])
        _, matrix = planted()
        np.testing.assert_array_equal(matrix[0, :24], matrix[1, :24])
        differing = np.flatnonzero(np.abs(matrix[0] - matrix[1]) > 1e-12).tolist()
        self.assertEqual(differing, [34, 35])
        np.testing.assert_allclose(matrix[:2, 34], [-.035, .035], rtol=0, atol=1e-15)

    def test_relationship_energy_path_reaches_fitted_ranker(self):
        data, matrix = planted()
        training, external = list(range(16)), list(range(16, 24))
        self.assertFalse({data.groups[i]["key"] for i in training}
                         & {data.groups[i]["key"] for i in external})
        fit = fit_rank(data, matrix, data.baseline, training, external, [True] * 24, .1)
        self.assertEqual(fit["training_ids"], training)
        self.assertLessEqual(fit["certificate"]["gap_bound"], 1e-10)
        for i in external:
            self.assertGreater(fit["scores"][2 * i + 1] - fit["scores"][2 * i], .1)
        self.assertEqual(set(data.scores(fit["scores"], external).values()), {1.0})

    def test_deleting_relationships_destroys_frozen_head_separation(self):
        data, matrix = planted()
        training, external = list(range(16)), list(range(16, 24))
        fit = fit_rank(data, matrix, data.baseline, training, external, [True] * 24, .1)
        _, deleted = planted(remove_edges=True)
        # Every candidate pair becomes exactly identical after recomputation,
        # not merely less attractive under a different fitted coefficient.
        np.testing.assert_array_equal(deleted[0::2], deleted[1::2])
        model = dict(zero=False, scale=fit["scale"], coefficients=fit["coefficients"])
        scores = predict_saved(data, deleted, data.baseline, external, [True] * 24, model)
        for i in external:
            self.assertEqual(scores[2 * i + 1] - scores[2 * i], 0.0)
        np.testing.assert_array_equal(scores[32:], np.zeros(16))


if __name__ == "__main__":
    unittest.main()
