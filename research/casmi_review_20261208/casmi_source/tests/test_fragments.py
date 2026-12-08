import unittest
from dataclasses import replace
import numpy as np
from casmi.fragment_score import Graph,Node,Problem
from casmi.fragment_search import Budget,solve,improve,retain,unary_start
from casmi.fragment_oracle import certify,enumerate_exact
from casmi.fragment_graph import (Fragment,valid_loss,match_mask,coverage,require_opened,
                                 common_usable,enumerate_fragments,unique_masses,build_graph,Refusal,baseline_rows)


def fixture():
    return Graph((.4,.6),tuple(sorted((Node('p',0,2**-.5,True),Node('d',0,0,True),
                    Node('c',1,0,False,('p',)),Node('a',1,2**-.5,True)),key=lambda n:n.id)))


class Fragments(unittest.TestCase):
    def test_planted_edge_and_relative_penalty(self):
        g=fixture();p=Problem(g,.5)
        self.assertAlmostEqual(p.score(('d','a')),.85)
        self.assertAlmostEqual(p.score(('p','c')),.9)
        self.assertAlmostEqual(p.score(('d','c')),.7)
        self.assertAlmostEqual(Problem(g,0).score(('d','c')),1.)
        bare=replace(g,nodes=tuple(replace(n,parents=()) for n in g.nodes))
        self.assertAlmostEqual(enumerate_exact(bare)['score'],.85)
        self.assertAlmostEqual(enumerate_exact(g)['score'],.9)

    def test_relative_scale_with_many_small_peaks(self):
        g=Graph(tuple([.01]*100),(Node('x',0,0,False),))
        self.assertAlmostEqual(Problem(g,.25).score(('x',)),.0075)
        self.assertAlmostEqual(Problem(g,.5).score(('x',)),.005)
        self.assertAlmostEqual(Problem(g,1).score(('x',)),0.)

    def test_pair_stage(self):
        b=Budget(Problem(fixture()),1000)
        self.assertEqual(improve(b,('a','d'),'single'),('a','d'))
        self.assertEqual(improve(b,('a','d'),'pair'),('c','p'))

    def test_single_stage(self):
        b=Budget(Problem(fixture()),1000)
        self.assertEqual(improve(b,('c','d'),'single'),('c','p'))

    def test_backward_stage(self):
        g=Graph((1.,),(Node('a',0,1.,False),))
        b=Budget(Problem(g,1),100)
        self.assertEqual(improve(b,unary_start(b.problem),'backward'),())

    def test_retention(self):
        b=Budget(Problem(fixture()),100)
        self.assertEqual(retain(b,('a','d'),('a','p')),('a','d'))

    def test_exclusivity(self):
        with self.assertRaisesRegex(ValueError,'exclusivity'):Problem(fixture()).score(('p','d'))

    def test_shared_graph(self):
        with self.assertRaisesRegex(ValueError,'hash mismatch'):solve(fixture(),'greedy',expected_hash='bad')

    def test_budget(self):
        for m in ('greedy','greedy_swap','voracity'):
            result=solve(fixture(),m,limit=4)
            self.assertLessEqual(result['evaluations'],4)
            self.assertTrue(result['budget_exhausted'])
            self.assertGreater(result['score'],0.)

    def test_search_and_oracles(self):
        g=fixture()
        self.assertAlmostEqual(solve(g,'greedy')['score'],.85)
        self.assertAlmostEqual(solve(g,'greedy_swap')['score'],.85)
        self.assertAlmostEqual(solve(g,'voracity')['score'],.9)
        for k in (0,.25,.5,1):
            a=certify(g,k);e=enumerate_exact(g,k)
            self.assertTrue(a['certified']);self.assertAlmostEqual(a['score'],e['score'])

    def test_oracle_indicator(self):
        g=Graph((1.,),(Node('x',0,0,False),))
        try:result=certify(g,.5)
        except ValueError as e:self.fail('executed oracle violated ledger: '+str(e))
        self.assertTrue(result['certified'])
        self.assertAlmostEqual(result['score'],.5)

    def test_full_objective_parent_recomputation(self):
        g=Graph((.4,.6),(Node('c',1,0,False,('p',)),Node('d',0,.75,True),Node('p',0,1,True)))
        r=solve(g,'greedy')
        self.assertEqual(r['assignment'],('c','p'))
        self.assertAlmostEqual(r['score'],.8)

    def test_optimal_greedy_and_ties(self):
        g=Graph((1.,),(Node('a',0,0,True),Node('b',0,0,True)))
        for method in ('greedy','greedy_swap','voracity'):
            r=solve(g,method)
            self.assertEqual(r['assignment'],('a',));self.assertAlmostEqual(r['score'],1.)

    def test_oracle_random_dags(self):
        rng=np.random.default_rng(42971)
        for _ in range(30):
            weights=rng.dirichlet(np.ones(4));nodes=[]
            for peak in range(4):
                for j in range(2):
                    parents=tuple(n.id for n in nodes if n.peak<peak and rng.random()<.2)
                    nodes.append(Node(f'{peak}{j}',peak,float(rng.uniform(-1,1)),bool(rng.random()<.3),parents))
            g=Graph(tuple(weights),tuple(nodes))
            for k in (0,.5,1):
                a=certify(g,k);e=enumerate_exact(g,k)
                self.assertTrue(a['certified']);self.assertAlmostEqual(a['score'],e['score'],places=8)
                self.assertGreaterEqual(solve(g,'voracity',k)['score']+1e-9,solve(g,'greedy',k)['score'])

    def test_tolerance(self):
        self.assertEqual(match_mask(np.array([100.]),[100.011],[0],1.007825).tolist(),[False])
        self.assertEqual(match_mask(np.array([100.]),[100.009],[0],1.007825).tolist(),[True])
        self.assertEqual(match_mask(np.array([1000.]),[1000.014],[0],1.007825).tolist(),[True])

    def test_loss_admission(self):
        p=Fragment((0,1,2),(),(('C',3),('H',6)),42.,42.)
        c=Fragment((0,1),(0,),(('C',2),('H',4)),28.,28.)
        self.assertTrue(valid_loss(p,c,0,0,((1,2),),1.))
        self.assertFalse(valid_loss(p,replace(c,atoms=p.atoms),0,0,((1,2),),1.))
        self.assertFalse(valid_loss(p,replace(c,cuts=(0,1)),0,0,((1,2),(0,1)),1.))
        self.assertFalse(valid_loss(p,c,-2,2,((1,2),),1.))
        self.assertFalse(valid_loss(p,c,0,0,((3,4),),1.))

    def test_sealed_boundary(self):
        with self.assertRaisesRegex(Refusal,'sealed holdout'):require_opened({'old','fresh'},{'fresh'},['fresh'])
        with self.assertRaisesRegex(Refusal,'outside opened'):require_opened({'old'},set(),['new'])
        require_opened({'old'},{'fresh'},['old'])

    def test_common_spectrum_mask(self):
        self.assertEqual(common_usable([['ok','ok'],['bad','ok']]),[False,True])

    def test_frozen_spectrum_selection(self):
        import pandas as pd
        frame=pd.DataFrame([dict(row_id=i,ionization_mode='pos' if i%2 else 'neg') for i in reversed(range(20))])
        self.assertEqual([r['row_id'] for r in baseline_rows(frame)],list(range(16)))


class Chemistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from scripts.build_rank_features import load_upstream
        cls.chem,cls.fpnet,_,cls.frag=load_upstream()

    def test_mass_provenance_and_rounding(self):
        for smiles in ('CCCC','CCO','C1CCCCC1','C.C','[Na+]'):
            fs,bonds=enumerate_fragments(smiles,self.chem,self.frag)
            np.testing.assert_array_equal(unique_masses(fs),self.frag.fragments_for_smiles(smiles))
        fs,_=enumerate_fragments('CCCC',self.chem,self.frag)
        self.assertGreater(len(fs),len(unique_masses(fs)))
        with self.assertRaisesRegex(Refusal,'enumeration_limit'):enumerate_fragments('CCCC',self.chem,self.frag,max_out=2)

    def test_graph_observation_and_edges(self):
        fs,bonds=enumerate_fragments('CCCC',self.chem,self.frag)
        masses=unique_masses(fs,dtype=np.float32)
        mz=np.sort(masses.astype(float)+self.chem.PROTON)
        g,records=build_graph(fs,bonds,mz,np.ones(len(mz)),'[M+H]+',self.chem,self.frag)
        self.assertEqual(len(g.weights),len(mz))
        self.assertAlmostEqual(sum(g.weights),1.)
        self.assertGreater(sum(len(n.parents) for n in g.nodes),0)
        self.assertGreater(len(g.nodes),len(mz))
        self.assertAlmostEqual(solve(g,'greedy',0,0)['score'],1.)
        with self.assertRaisesRegex(Refusal,'unsupported_relation_adduct'):
            build_graph(fs,bonds,mz,np.ones(len(mz)),'[M+Na]+',self.chem,self.frag)
        with self.assertRaisesRegex(Refusal,'explanation_node_limit'):
            build_graph(fs,bonds,mz,np.ones(len(mz)),'[M+H]+',self.chem,self.frag,max_nodes=1)
        with self.assertRaisesRegex(Refusal,'relation_edge_limit'):
            build_graph(fs,bonds,mz,np.ones(len(mz)),'[M+H]+',self.chem,self.frag,max_edges=0)

    def test_legacy_coverage_aggregation(self):
        masses=np.array([100.],dtype=np.float32)
        peaks=[(np.array([100.+self.chem.PROTON]),np.array([1.]),'[M+H]+'),
               (np.array([110.,120.,130.]),np.array([1.,1.,1.]),'[M+H]+')]
        value,masks=coverage(masses,peaks,self.frag)
        self.assertAlmostEqual(value,.5)
        self.assertEqual(value,float(self.frag.frag_features(masses,peaks)[1]))


if __name__=='__main__':unittest.main()
