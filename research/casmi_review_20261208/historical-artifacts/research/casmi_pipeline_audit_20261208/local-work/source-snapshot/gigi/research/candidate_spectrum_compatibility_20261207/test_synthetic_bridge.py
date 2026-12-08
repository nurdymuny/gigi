"""Actual frozen-solver integration, written before bridge implementation."""
import unittest
from unittest.mock import patch

import synthetic_bridge as bridge


class BridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = bridge.run_examples()

    def test_actual_pair_mechanism_improves_assignment(self):
        case = self.examples['linked']
        expected = {'greedy': .85, 'voracity': .9, 'milp': .9}
        for method, score in expected.items():
            self.assertAlmostEqual(case['methods'][method]['scores']['A'][0], score)
        self.assertGreater(case['methods']['voracity']['scores']['A'][0],
                           case['methods']['greedy']['scores']['A'][0] + .049)
        self.assertTrue(case['methods']['milp']['calls'][0]['solver_result']['certified'])

    def test_relation_removal_erases_joint_advantage(self):
        bare = self.examples['without_relationship']
        for method in bridge.METHODS:
            self.assertAlmostEqual(bare['methods'][method]['scores']['A'][0], .85)
        self.assertNotEqual(self.examples['linked']['methods']['greedy']['calls'][0]['graph_sha256'],
                            bare['methods']['greedy']['calls'][0]['graph_sha256'])

    def test_missingness_cannot_become_available_only_perfect_score(self):
        for method in bridge.METHODS:
            result = self.examples['linked']['methods'][method]
            known = .85 if method == 'greedy' else .9
            self.assertEqual(result['scores']['A'][1], None)
            self.assertEqual(result['scores']['B'], [.7, .7])
            self.assertAlmostEqual(result['bounds']['A']['lower'], known / 2)
            self.assertAlmostEqual(result['bounds']['A']['upper'], known / 2 + .5)
            self.assertAlmostEqual(result['bounds']['B']['lower'], .7)
            self.assertAlmostEqual(result['bounds']['B']['upper'], .7)
            self.assertEqual(result['dominates'], [])

    def test_all_methods_receive_identical_graphs_ids_and_declared_budgets(self):
        case = self.examples['linked']
        reference = None
        for method in bridge.METHODS:
            result = case['methods'][method]
            signature = [(row['candidate_id'], row['spectrum_id'], row['graph_sha256'],
                          row['kappa'], row['lambda_m'], row['budgets']) for row in result['calls']]
            if reference is None:
                reference = signature
            self.assertEqual(signature, reference)
            self.assertEqual(len(signature), 3)
            self.assertEqual(result['spectrum_ids'], ['s0', 's1'])
            self.assertEqual(result['candidate_ids'], ['A', 'B'])
            self.assertEqual(result['weights'], [.5, .5])
            self.assertTrue(all(row['budgets'] == bridge.BUDGETS for row in result['calls']))
            self.assertTrue(all(row['kappa'] == .5 and row['lambda_m'] == .5 for row in result['calls']))

    def test_dispatch_is_never_called_for_outside_or_unsupported_cells(self):
        with patch.object(bridge, '_dispatch', wraps=bridge._dispatch) as spy:
            result = bridge.run_examples()
        recorded = sum(len(case['methods'][m]['calls']) for case in result.values()
                       for m in bridge.METHODS)
        self.assertEqual(spy.call_count, recorded)
        self.assertEqual(recorded, 33)
        for method in bridge.METHODS:
            blocked = result['unsupported']['methods'][method]
            self.assertEqual(blocked['scores']['A'], [None])
            self.assertEqual(blocked['calls'], [])
            self.assertEqual(blocked['bounds']['A'], {'lower': 0., 'upper': 1.})
            self.assertEqual(blocked['dominates'], [])

    def test_actual_solver_arguments_match_declared_budgets(self):
        with patch.object(bridge, 'solve', wraps=bridge.solve) as search, \
             patch.object(bridge, 'certify_strict', wraps=bridge.certify_strict) as oracle:
            bridge.run_examples()
        self.assertEqual(search.call_count, 22)
        self.assertEqual(oracle.call_count, 11)
        self.assertEqual({call.args[1] for call in search.call_args_list}, {'greedy', 'voracity'})
        for call in search.call_args_list:
            self.assertEqual(call.args[2:], (.5, .5))
            self.assertEqual(call.kwargs['limit'], 100000)
            self.assertEqual(call.kwargs['expected_hash'], call.args[0].digest)
        for call in oracle.call_args_list:
            self.assertEqual(call.args[1:], (.5, .5))
            self.assertEqual(call.kwargs, {'time_limit': 60., 'node_limit': 100000})

    def test_known_zero_is_distinct_from_unavailable(self):
        for method in bridge.METHODS:
            zero = self.examples['zero']['methods'][method]
            self.assertEqual(zero['scores']['A'], [0.])
            self.assertEqual(zero['bounds']['A'], {'lower': 0., 'upper': 0.})
            self.assertEqual(len(zero['calls']), 1)
            missing = self.examples['uncomputed']['methods'][method]
            self.assertEqual(missing['scores']['A'], [None])
            self.assertEqual(missing['bounds']['A'], {'lower': 0., 'upper': 1.})
            self.assertEqual(missing['calls'], [])

    def test_full_measurement_positive_control_can_resolve(self):
        for method in bridge.METHODS:
            full = self.examples['complete']['methods'][method]
            self.assertEqual(full['dominates'], [['B', 'A']])
            self.assertAlmostEqual(full['bounds']['A']['lower'], .5)
            self.assertAlmostEqual(full['bounds']['A']['upper'], .5)
            self.assertAlmostEqual(full['bounds']['B']['lower'], .7)

    def test_score_target_does_not_claim_true_identity_or_uncertified_optimum(self):
        for case in self.examples.values():
            for method in bridge.METHODS:
                result = case['methods'][method]
                self.assertEqual(result['target'], 'normalized_algorithm_output')
                self.assertFalse(result['probability_of_true_identity'])
                self.assertFalse(result['interval_certifies_optimal_graph_score'])
                self.assertIn(method, result['objective_id'])

    def test_nonidentical_shared_graph_hash_refused(self):
        graph = bridge.pair_trap()
        with self.assertRaisesRegex(ValueError, 'hash'):
            bridge.score_graph(graph, 'voracity', expected_hash='changed')


if __name__ == '__main__':
    unittest.main()
