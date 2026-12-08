"""Synthetic admission/alignment contracts; no molecular inputs read."""
import copy
from dataclasses import asdict, replace
import sys
from pathlib import Path
import unittest

sys.path.insert(0, 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
from casmi.fragment_score import Graph, Node, Problem
from bank import assert_opened_keys, validate_header, verify_graph_record


def example():
    graph = Graph((.4, .6), (Node('000:000001:2', 0, 0., True),
                               Node('001:000002:2', 1, 0., False, ('000:000001:2',))))
    assignment = tuple(n.id for n in graph.nodes)
    bare = replace(graph, nodes=tuple(replace(n, parents=()) for n in graph.nodes))
    results = {}
    for method in ('greedy', 'voracity', 'milp', 'no_edges'):
        used = bare if method == 'no_edges' else graph
        score = Problem(used, .5, .5).score(assignment)
        results[method] = dict(assignment=assignment, score=score)
        if method == 'milp':
            results[method].update(certified=True, status=0, bound=score, gap=0.)
        else:
            results[method].update(graph_sha256=used.digest, work_limit=100000,
                                   kappa=.5, lambda_m=.5)
    return dict(kind='graph', candidate_index=1, pid=23, source_index=4,
                graph=asdict(graph), graph_sha256=graph.digest, results=results)


class BankTests(unittest.TestCase):
    def test_opened_and_reserved_boundary(self):
        assert_opened_keys({'a', 'b'}, {'z'}, ['a', 'b'])
        with self.assertRaisesRegex(AssertionError, 'reserved'):
            assert_opened_keys({'a', 'b'}, {'b'}, ['a', 'b'])
        with self.assertRaisesRegex(AssertionError, 'cohort'):
            assert_opened_keys({'a', 'b'}, {'z'}, ['a', 'c'])
        with self.assertRaisesRegex(AssertionError, 'duplicate'):
            assert_opened_keys({'a', 'b'}, {'z'}, ['a', 'a', 'b'])

    def header(self):
        return dict(kind='query', index=2, key='q', pids=[23, 42],
                    source_indices=[1, 4], row_ids=['r1', 'r4'],
                    strata=[['a', 'p', 'i', 's'], ['a', 'p', 'i', 's']],
                    freeze_sha256='frozen')

    def validate(self, header):
        validate_header(header, dict(index=2, key='q', candidates=2,
            common_indices=[1, 4], common_spectra=2,
            original_solver_freeze_sha256='frozen'), [23, 42], ['r1', 'r4'],
            [['a', 'p', 'i', 's'], ['a', 'p', 'i', 's']])

    def test_header_positive(self):
        self.validate(self.header())

    def test_candidate_order_is_not_a_set(self):
        value = self.header(); value['pids'].reverse()
        with self.assertRaisesRegex(AssertionError, 'candidate'):
            self.validate(value)

    def test_spectrum_order_is_not_a_set(self):
        value = self.header(); value['row_ids'].reverse()
        with self.assertRaisesRegex(AssertionError, 'row'):
            self.validate(value)

    def test_condition_alignment(self):
        value = self.header(); value['strata'][0][1] = 'wrong'
        with self.assertRaisesRegex(AssertionError, 'strat'):
            self.validate(value)

    def test_verified_methods_and_removed_edge_control(self):
        graphs = verify_graph_record(example(), 1, 4, 23)
        self.assertEqual(set(graphs), {'greedy', 'voracity', 'milp', 'no_edges'})
        self.assertTrue(graphs['greedy'].nodes[1].parents)
        self.assertFalse(graphs['no_edges'].nodes[1].parents)

    def test_cell_alignment(self):
        with self.assertRaisesRegex(AssertionError, 'cell'):
            verify_graph_record(example(), 0, 4, 23)

    def test_graph_bytes_verified(self):
        value = example(); value['graph_sha256'] = 'wrong'
        with self.assertRaisesRegex(AssertionError, 'digest'):
            verify_graph_record(value, 1, 4, 23)

    def test_budget_verified(self):
        value = example(); value['results']['voracity']['work_limit'] = 1
        with self.assertRaisesRegex(AssertionError, 'budget'):
            verify_graph_record(value, 1, 4, 23)

    def test_method_graph_identity_verified(self):
        value = example(); value['results']['voracity']['graph_sha256'] = 'wrong'
        with self.assertRaisesRegex(AssertionError, 'shared graph'):
            verify_graph_record(value, 1, 4, 23)

    def test_actual_assignment_score_verified(self):
        value = example(); value['results']['greedy']['score'] = .5
        with self.assertRaisesRegex(AssertionError, 'ledger'):
            verify_graph_record(value, 1, 4, 23)

    def test_optimality_certificate_verified(self):
        value = example(); value['results']['milp']['certified'] = False
        with self.assertRaisesRegex(AssertionError, 'certificate'):
            verify_graph_record(value, 1, 4, 23)

    def test_no_edges_optimum_independently_verified(self):
        value = example()
        value['results']['no_edges']['assignment'] = ['001:000002:2']
        value['results']['no_edges']['score'] = .3
        with self.assertRaisesRegex(AssertionError, 'separable optimum'):
            verify_graph_record(value, 1, 4, 23)


if __name__ == '__main__':
    unittest.main()
