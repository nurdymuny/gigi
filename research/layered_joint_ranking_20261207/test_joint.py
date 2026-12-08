import itertools
import math
import unittest
from unittest.mock import patch
import numpy as np

from joint import Factor, JointProblem, build, certify, components, exhaustive

STRATUM = ['[M+H]+', 'positive', 'instrument-A', 'source-A']


def observation(nodes, weights=(1.,), energy=10., stratum=None):
    return dict(graph=dict(weights=list(weights), nodes=nodes, provenance='planted'),
                raw_energy=[energy], stratum=STRATUM.copy() if stratum is None else stratum)


def node(peak, token, rho=0., root=True, parents=()):
    return dict(id=f'{peak:03d}:{token:06d}:2', peak=peak, rho=rho, root=root, parents=list(parents))


def pair_fixture():
    first = [node(0, 0, math.sqrt(.2)), node(0, 1)]
    second = [node(0, 0, math.sqrt(.2)), node(0, 2)]
    return build([observation(first, energy=10), observation(second, energy=20)], gamma=0.)


class JointTests(unittest.TestCase):
    def test_identity_pair_escapes_single_reassignment_trap(self):
        p = pair_fixture()
        self.assertAlmostEqual(p.score([1,3]), 1.)
        self.assertAlmostEqual(p.score([0,3]), .95)
        self.assertAlmostEqual(p.score([1,2]), .95)
        self.assertAlmostEqual(p.score([0,2]), 1.15)
        self.assertEqual(exhaustive(p)['assignment'], [0,2])

    def test_identity_removal_reverts_optimum(self):
        p = pair_fixture()
        bare = JointProblem(p.node_ids,p.peaks,p.unary,tuple(f for f in p.factors if f.kind!='identity'),p.metadata)
        self.assertEqual(exhaustive(bare)['assignment'],[1,3])
        self.assertEqual(exhaustive(bare)['score'],1.)

    def test_relationship_changes_candidate_ranking(self):
        true = build([observation([node(0,0,math.sqrt(.2))]),observation([node(0,0,math.sqrt(.2))],energy=20)],gamma=0.)
        wrong = build([observation([node(0,1)]),observation([node(0,2)],energy=20)],gamma=0.)
        self.assertGreater(exhaustive(true)['score'],exhaustive(wrong)['score'])
        no_relation=JointProblem(true.node_ids,true.peaks,true.unary,(),true.metadata)
        self.assertLess(exhaustive(no_relation)['score'],exhaustive(wrong)['score'])

    def test_within_parent_score_matches_planted_ledger(self):
        parent=node(0,0);child=node(1,1,root=False,parents=(parent['id'],))
        p=build([observation([parent,child],(.4,.6))],beta=0.,gamma=0.)
        self.assertAlmostEqual(p.score([1]),.3)
        self.assertAlmostEqual(p.score([0,1]),1.)
        self.assertEqual([f.kind for f in p.factors],['within_parent'])

    def test_parent_link_deletion_changes_support(self):
        parent=node(0,0);child=node(1,1,root=False)
        p=build([observation([parent,child],(.4,.6))],beta=0.,gamma=0.)
        self.assertAlmostEqual(p.score([0,1]),.7)

    def test_energy_orientation_uses_measured_order(self):
        parent=node(0,0);child=node(1,1,root=False,parents=(parent['id'],))
        rows=[observation([parent,child],(.4,.6),10),observation([parent,child],(.4,.6),20)]
        p=build(rows,beta=0.,gamma=.25)
        selection=[0,3]
        base=.4/2+.3/2
        self.assertAlmostEqual(p.score(selection)-base,.25*.4)
        rows[0]['raw_energy']=[30.]
        reverse=build(rows,beta=0.,gamma=.25)
        self.assertAlmostEqual(reverse.score(selection),base)

    def test_unknown_and_different_conditions_cannot_link(self):
        for changed in ([*STRATUM[:3],'unknown'],[*STRATUM[:3],None]):
            p=build([observation([node(0,0)],stratum=changed),observation([node(0,0)],stratum=changed)])
            self.assertEqual(p.factors,())
        p=build([observation([node(0,0)]),observation([node(0,0)],stratum=[*STRATUM[:3],'source-B'])])
        self.assertEqual(p.factors,())

    def test_mixed_missing_and_equal_energy_do_not_make_energy_links(self):
        parent=node(0,0);child=node(1,1,root=False,parents=(parent['id'],))
        for raw in ([10.,30.],None,[float('nan')],[-1.],[40.]):
            rows=[observation([parent,child],(.4,.6),40),observation([parent,child],(.4,.6),40)]
            rows[0]['raw_energy']=raw
            p=build(rows,beta=0.)
            self.assertFalse(any(f.kind=='energy' for f in p.factors))

    def test_shared_pair_denominator_not_matching_token_count(self):
        rows=[observation([node(0,0)]),observation([node(0,0)]),observation([node(0,9)])]
        p=build(rows,gamma=0.)
        self.assertEqual(p.metadata['comparable_pairs'],3)
        self.assertAlmostEqual(p.score([0,1,2]),1.+.25/3)

    def test_missing_graph_is_unavailable_not_zero(self):
        with self.assertRaises(ValueError):build([dict(graph=None,raw_energy=[10],stratum=STRATUM)])
        with self.assertRaises(ValueError):build([])

    def test_peak_exclusivity_and_invalid_assignments(self):
        p=pair_fixture()
        for bad in ([0,1],[0,0],[-1],[999],[True],[.5]):
            with self.subTest(bad=bad),self.assertRaises(ValueError):p.score(bad)

    def test_nonnegative_coupling_contract(self):
        for beta,gamma in ((-.1,.25),(.25,-.1),(float('nan'),.25)):
            with self.assertRaises(ValueError):build([observation([node(0,0)])],beta=beta,gamma=gamma)

    def test_node_token_coordinates_must_agree(self):
        bad=node(0,0);bad['id']='001:000000:2'
        with self.assertRaises(ValueError):build([observation([bad])])

    def test_components_join_across_spectra_and_competing_peaks(self):
        p=pair_fixture()
        self.assertEqual(components(p),[(0,1,2,3)])

    def test_components_leave_independent_peaks_separate(self):
        p=JointProblem(('a','b','c'),np.array([0,0,1]),np.array([1.,.9,.2]),(),{})
        self.assertEqual(components(p),[(0,1),(2,)])
        exact=certify(p)
        self.assertTrue(exact['certified']);self.assertAlmostEqual(exact['score'],1.2)
        self.assertEqual(exact['assignment'],[0,2])

    def test_analytic_components_preserve_cumulative_tiny_positive_gains(self):
        count=201;gain=5e-11
        p=JointProblem(tuple(map(str,range(2*count))),np.repeat(np.arange(count),2),
                       np.tile([0.,gain],count),(),{})
        expected=list(range(1,2*count,2));result=certify(p)
        self.assertEqual(result['assignment'],expected)
        self.assertTrue(result['certified'])
        self.assertGreater(result['score'],1e-8)
        self.assertAlmostEqual(result['score'],math.fsum([gain]*count),delta=1e-22)
        self.assertGreaterEqual(result['bound'],p.score(expected))
        self.assertTrue(all(r['status']=='analytic' for r in result['component_receipts']))

    def test_exhaustive_exact_ties_choose_fewer_then_lexicographic_indices(self):
        # The two-node optimum is visited first; the later equal one-node
        # support must replace it. Approximate equality is deliberately absent.
        p=JointProblem(('b','a','c'),np.array([0,0,1]),np.array([0.,1.,-1.]),
                       (Factor('x',2.,(0,),(1.,),(2,),(1.,)),),{})
        self.assertEqual(exhaustive(p)['assignment'],[1])
        # Peak ordering visits [1,2] before the exactly tied canonical [0,3].
        q=JointProblem(('a','b','c','d'),np.array([1,1,0,0]),np.full(4,-1.),
                       (Factor('x',4.,(1,),(1.,),(2,),(1.,)),
                        Factor('x',4.,(0,),(1.,),(3,),(1.,))),{})
        self.assertEqual(exhaustive(q)['assignment'],[0,3])
        self.assertEqual(exhaustive(q)['score'],2.)

    def test_milp_agrees_with_exhaustive_and_bound(self):
        p=pair_fixture();r=certify(p);e=exhaustive(p)
        self.assertTrue(r['certified']);self.assertAlmostEqual(r['score'],e['score'],places=9)
        self.assertAlmostEqual(r['bound'],r['score'],places=9)
        self.assertAlmostEqual(p.score(r['assignment']),r['score'])

    def test_random_small_generic_factors_agree_with_enumeration(self):
        for seed in range(8):
            rng=np.random.default_rng(seed)
            fs=(Factor('planted',.4,(0,2),(.2,.8),(3,5),(.6,.4)),Factor('planted',.2,(1,),(1.,),(4,),(1.,)))
            p=JointProblem(tuple(map(str,range(6))),np.repeat(np.arange(3),2),rng.uniform(-.1,.4,6),fs,{})
            a=certify(p);e=exhaustive(p)
            self.assertTrue(a['certified']);self.assertAlmostEqual(a['score'],e['score'],places=8)

    def test_singletons_and_empty_node_graph(self):
        p=build([observation([],weights=(1.,))])
        r=certify(p);self.assertEqual(r['score'],0.);self.assertTrue(r['certified'])

    def test_spectrum_permutation_preserves_optimum(self):
        a=[observation([node(0,0),node(0,1,.2)]),observation([node(0,0,.3),node(0,2)],energy=20)]
        self.assertAlmostEqual(exhaustive(build(a))['score'],exhaustive(build(list(reversed(a))))['score'])

    def test_limits_fail_closed(self):
        with self.assertRaises(ValueError):certify(pair_fixture(),time_limit=0.)
        with self.assertRaises(ValueError):certify(pair_fixture(),node_limit=0)

    def test_candidate_budget_is_shared_across_components(self):
        fs=(Factor('x',.25,(0,),(1.,),(1,),(1.,)),Factor('x',.25,(2,),(1.,),(3,),(1.,)))
        p=JointProblem(('a','b','c','d'),np.arange(4),np.full(4,.4),fs,{})
        calls=[]
        def fake(sub,seconds,nodes):
            calls.append((seconds,nodes));score=sub.score([0,1])
            return dict(assignment=[0,1],score=score,bound=score,gap=0.,certified=True,status=0,nodes=min(7,nodes))
        with patch('joint.time.perf_counter',side_effect=[0.,.2,1.5,2.2]),patch('joint._milp_component',side_effect=fake):
            result=certify(p,time_limit=2.,node_limit=10)
        self.assertEqual(calls,[(1.8,10),(.5,3)])
        self.assertEqual(result['nodes'],10)

    def test_exhausted_component_is_unresolved_without_candidate_deletion(self):
        fs=(Factor('x',.25,(0,),(1.,),(1,),(1.,)),Factor('x',.25,(2,),(1.,),(3,),(1.,)))
        p=JointProblem(('a','b','c','d'),np.arange(4),np.full(4,.4),fs,{})
        def fake(sub,seconds,nodes):
            score=sub.score([0,1]);return dict(assignment=[0,1],score=score,bound=score,gap=0.,certified=True,status=0,nodes=0)
        with patch('joint.time.perf_counter',side_effect=[0.,.2,2.1,2.2]),patch('joint._milp_component',side_effect=fake) as solver:
            result=certify(p,time_limit=2.)
        self.assertEqual(solver.call_count,1)
        self.assertFalse(result['certified'])
        self.assertEqual(result['status'],'unresolved')
        self.assertEqual(result['assignment'],[0,1,2,3])
        self.assertAlmostEqual(result['score'],p.score(result['assignment']))
        self.assertGreaterEqual(result['bound'],result['score'])

    def test_factor_contract_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):Factor('x',-.1,(0,),(1.,),(1,),(1.,))
        with self.assertRaises(ValueError):Factor('x',.1,(0,),(-1.,),(1,),(1.,))
        with self.assertRaises(ValueError):JointProblem(('a',),np.array([0]),np.array([1.]),(Factor('x',.1,(0,),(1.,),(1,),(1.,)),),{})


if __name__=='__main__':unittest.main()
