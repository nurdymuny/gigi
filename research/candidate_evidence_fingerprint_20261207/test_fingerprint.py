import sys
from dataclasses import replace
from pathlib import Path
import unittest

import numpy as np

sys.path.insert(0, 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
from casmi.fragment_score import Graph, Node
from fingerprint import describe_spectrum, fingerprint, FEATURE_NAMES

STRATUM = ('[M+H]+', 'positive', 'instrument-A', 'source-A')


def graph(edge=True, reverse=False, root=True):
    if reverse:
        nodes = (Node('a', 0, 0., root, ('b',) if edge else ()), Node('b', 1, 0., False))
    else:
        nodes = (Node('a', 0, 0., root), Node('b', 1, 0., False, ('a',) if edge else ()))
    return Graph((.4, .6), nodes)


def desc(g=None, tokens=None, assignment=('a', 'b')):
    return describe_spectrum(g or graph(), assignment, tokens or {'a': 'parent', 'b': 'child'})


class FingerprintTests(unittest.TestCase):
    def test_api_and_identical_positive_control(self):
        out = fingerprint([desc(), desc()], [[10], [20]], [STRATUM, STRATUM])
        self.assertEqual(len(FEATURE_NAMES), 14)
        np.testing.assert_allclose(out['values'], [1., .4, .6, 0., 0., 0., 1., .6, .4, .4, 1., 1., 1., 1.])
        self.assertEqual(out['pair_count'], 1)

    def test_cross_spectrum_identity_is_not_coverage(self):
        same = fingerprint([desc(), desc()], [[10], [20]], [STRATUM]*2)
        disjoint = fingerprint([desc(), desc(tokens={'a': 'other_parent', 'b': 'other_child'})], [[10], [20]], [STRATUM]*2)
        self.assertEqual(same['values'][0], 1.)
        self.assertEqual(disjoint['values'][0], 0.)
        self.assertEqual(same['values'][2], .6)
        self.assertEqual(disjoint['values'][2], 0.)
        # Per-view total selected/root/edge masses are unchanged.
        for d in (desc(), desc(tokens={'a': 'other_parent', 'b': 'other_child'})):
            self.assertAlmostEqual(sum(d['selected'].values()), 1.)
            self.assertAlmostEqual(sum(d['roots'].values()), .4)
            self.assertAlmostEqual(sum(d['edges'].values()), .6)

    def test_parent_relationship_cannot_be_replaced_by_token_overlap(self):
        linked = fingerprint([desc(), desc()], [[10], [20]], [STRATUM]*2)
        bare = fingerprint([desc(graph(edge=False)), desc(graph(edge=False))], [[10], [20]], [STRATUM]*2)
        self.assertEqual(linked['values'][0], bare['values'][0])
        self.assertEqual(linked['values'][2], .6)
        self.assertEqual(bare['values'][2], 0.)
        self.assertEqual(linked['values'][8], .4)
        self.assertEqual(bare['values'][8], 0.)

    def test_equal_node_overlap_different_parent_pairings(self):
        g = Graph((.25,)*4, (Node('a',0,0.,True), Node('b',1,0.,True),
            Node('c',2,0.,False,('a',)), Node('d',3,0.,False,('b',))))
        swapped = replace(g, nodes=(g.nodes[0],g.nodes[1],replace(g.nodes[2],parents=('b',)),replace(g.nodes[3],parents=('a',))))
        tokens = {n.id:n.id for n in g.nodes}
        first = describe_spectrum(g, tokens, tokens)
        same = fingerprint([first,first], [[10],[20]], [STRATUM]*2)
        other = fingerprint([first,describe_spectrum(swapped,tokens,tokens)], [[10],[20]], [STRATUM]*2)
        self.assertEqual(same['values'][0], other['values'][0])
        self.assertEqual(same['values'][2], .5)
        self.assertEqual(other['values'][2], 0.)

    def test_global_relabeling_invariance(self):
        a = fingerprint([desc(),desc()], [[10],[20]], [STRATUM]*2)
        b = fingerprint([desc(tokens={'a':('renamed',7),'b':('renamed',3)})]*2, [[10],[20]], [STRATUM]*2)
        np.testing.assert_allclose(a['values'],b['values'],atol=1e-14)

    def test_graph_node_and_peak_relabeling_invariance(self):
        renamed = Graph((.6,.4),(Node('x',0,0.,False,('y',)),Node('y',1,0.,True)))
        other = describe_spectrum(renamed,['x','y'],{'x':'child','y':'parent'})
        a = fingerprint([desc(),desc()],[[10],[20]],[STRATUM]*2)
        b = fingerprint([other,desc()],[[10],[20]],[STRATUM]*2)
        np.testing.assert_allclose(a['values'],b['values'],atol=1e-14)

    def test_three_spectrum_permutation_invariance(self):
        descriptors = [desc(assignment=('a',)),desc(),desc(assignment=('b',))]
        energies = [[10],[20],[30]]
        original = fingerprint(descriptors,energies,[STRATUM]*3)
        perm = [2,0,1]
        reordered = fingerprint([descriptors[i] for i in perm],[energies[i] for i in perm],[STRATUM]*3)
        np.testing.assert_allclose(original['values'],reordered['values'],atol=1e-14)

    def test_identity_removal_preserves_within_spectrum_but_erases_correspondence(self):
        descriptors = [desc(),desc()]
        out = fingerprint(descriptors, [[10],[20]], [STRATUM]*2, identity_removed=True)
        np.testing.assert_array_equal(out['values'][:10],np.zeros(10))
        self.assertEqual(sum(descriptors[0]['selected'].values()),1.)
        self.assertEqual(sum(descriptors[0]['edges'].values()),.6)

    def test_distinct_strata_never_pooled(self):
        other = (*STRATUM[:2], 'instrument-B', STRATUM[3])
        out = fingerprint([desc(),desc()], [[10],[20]], [STRATUM,other])
        self.assertEqual(out['pair_count'],0)
        self.assertEqual(out['energy_pair_count'],0)
        self.assertFalse(out['pair_scores_available'])

    def test_unknown_metadata_does_not_match_unknown(self):
        unknown = (*STRATUM[:3], 'unknown')
        out = fingerprint([desc(),desc()], [[10],[20]], [unknown]*2)
        self.assertEqual(out['pair_count'],0)
        self.assertFalse(out['energy_scores_available'])

    def test_nonfinite_metadata_is_unknown(self):
        for value in (float('inf'),float('-inf'),float('nan'),np.float32('inf')):
            with self.subTest(value=value):
                invalid=(*STRATUM[:3],value)
                out=fingerprint([desc(),desc()],[[10],[20]],[invalid]*2)
                self.assertEqual(out['pair_count'],0)
                self.assertFalse(out['pair_scores_available'])

    def test_mixed_missing_equal_energy_not_ordered(self):
        for energies in ([[10,20],[30]], [None,[30]], [[10],[10]]):
            with self.subTest(energies=energies):
                out = fingerprint([desc(),desc()], energies, [STRATUM]*2)
                self.assertEqual(out['pair_count'],1)
                self.assertEqual(out['energy_pair_count'],0)
                self.assertFalse(out['energy_scores_available'])
                self.assertEqual(out['values'][0],1.)

    def test_real_energy_controls_direction_not_row_order(self):
        low = desc(assignment=('a',))
        high = desc(assignment=('b',))
        out = fingerprint([low,high], [[10],[20]], [STRATUM]*2)
        reverse_input = fingerprint([high,low], [[20],[10]], [STRATUM]*2)
        np.testing.assert_array_equal(out['values'],reverse_input['values'])
        self.assertEqual(out['values'][8],.4)
        self.assertEqual(out['values'][9],0.)
        reversed_energy = fingerprint([low,high], [[20],[10]], [STRATUM]*2)
        self.assertEqual(reversed_energy['values'][8],0.)
        self.assertEqual(reversed_energy['values'][9],.4)

    def test_missing_descriptor_keeps_scope_and_disables_block(self):
        complete = fingerprint([desc()]*3, [[10],[20],[30]], [STRATUM]*3)
        missing = fingerprint([desc(),desc(),None], [[10],[20],[30]], [STRATUM]*3)
        self.assertEqual(complete['pair_count'],missing['pair_count'])
        self.assertEqual(missing['pair_count'],3)
        self.assertFalse(missing['pair_scores_available'])
        self.assertFalse(missing['energy_scores_available'])
        np.testing.assert_array_equal(missing['values'][:10],np.zeros(10))

    def test_valid_empty_assignment_is_known_zero(self):
        empty = desc(assignment=())
        out = fingerprint([empty,empty], [[10],[20]], [STRATUM]*2)
        self.assertTrue(out['pair_scores_available'])
        self.assertTrue(out['energy_scores_available'])
        np.testing.assert_array_equal(out['values'][:10],np.zeros(10))

    def test_parent_mass_is_distributed_not_duplicated(self):
        g=Graph((.2,.2,.6),(Node('a',0,0.,True),Node('b',1,0.,True),Node('c',2,0.,False,('a','b'))))
        d=describe_spectrum(g,['a','b','c'],{x:x for x in ['a','b','c']})
        self.assertEqual(d['edges'],{('a','c'):.3,('b','c'):.3})
        self.assertAlmostEqual(sum(d['edges'].values()),.6)

    def test_parse_token_ignores_peak_position(self):
        g=Graph((.4,.6),(Node('000:000123:2',0,0.,True),Node('001:000124:3',1,0.,False,('000:000123:2',))))
        d=describe_spectrum(g,[n.id for n in g.nodes])
        self.assertEqual(d['selected'],{(123,2):.4,(124,3):.6})

    def test_assignment_and_token_contracts(self):
        with self.assertRaises(ValueError):
            describe_spectrum(graph(),['a','a'],{'a':'p','b':'c'})
        with self.assertRaises(ValueError):
            describe_spectrum(graph(),['missing'],{'a':'p','b':'c'})
        with self.assertRaises(ValueError):
            describe_spectrum(graph(),['a'],{'a':'p'})
        with self.assertRaises(ValueError):
            fingerprint([desc()],[],[STRATUM])

    def test_no_observation_does_not_manufacture_pair(self):
        for n in (0,1):
            out=fingerprint([desc()]*n,[[10]]*n,[STRATUM]*n)
            self.assertEqual(out['pair_count'],0)
            self.assertFalse(out['pair_scores_available'])


if __name__=='__main__':
    unittest.main()
