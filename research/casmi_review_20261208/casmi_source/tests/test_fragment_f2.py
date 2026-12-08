import unittest
from dataclasses import replace
import numpy as np
from casmi.fragment_score import Node,Graph
from casmi.fragment_search import solve
from casmi.f2_fragment_fast import solve_fast,key_of
from casmi.f2_fragment_rank import features,fit_rank,center_and_scale,choose
from casmi.bit_fit import Dataset
from casmi.f2_fragment_graph import precursor_consistent,invalidate_spectrum
from casmi.f2_fragment_oracle import certify_strict


def pair():
    return Graph((.4,.6),(Node('a',1,2**-.5,True),Node('c',1,0,False,('p',)),Node('d',0,0,True),Node('p',0,2**-.5,True)))


class F2(unittest.TestCase):
    def test_oracle_resolves_small_objective_difference(self):
        g=Graph((1.,),(Node('a',0,.8,True),Node('b',0,float(np.sqrt(.64-8e-8)),True)))
        r=certify_strict(g)
        self.assertTrue(r['certified']);self.assertEqual(r['assignment'],('b',))
        self.assertAlmostEqual(r['score'],1-.5*(.64-8e-8),places=12)

    def test_candidate_wide_common_spectrum(self):
        common=np.array([True,True]);graphs=[[object(),object()],[object(),object()]]
        invalidate_spectrum(graphs,common,0,1)
        self.assertEqual(common.tolist(),[False,True]);self.assertIsNone(graphs[0][0]);self.assertIsNone(graphs[1][0])
        self.assertFalse(precursor_consistent([100.,100.01],100.))
        self.assertTrue(precursor_consistent([100.,100.0005],100.))

    def test_compiled_parent_relationship(self):
        g=pair()
        for method in ('greedy','greedy_swap','voracity'):
            for budget in (1,4,1000):
                expected=solve(g,method,limit=budget)
                try:actual=solve_fast(g,method,limit=budget)
                except ValueError as e:self.fail('compiled independent ledger refusal: '+str(e))
                self.assertEqual(actual['assignment'],expected['assignment'])
                self.assertEqual(actual['evaluations'],expected['evaluations'])
                self.assertEqual(actual['budget_exhausted'],expected['budget_exhausted'])
                self.assertAlmostEqual(actual['score'],expected['score'])

    def test_compiled_wide_key(self):
        a=np.zeros(128,bool);b=a.copy();a[0]=True;b[64]=True
        self.assertNotEqual(key_of(a),key_of(b))

    def test_feature_ledger_relationship(self):
        g=pair();removed=replace(g,nodes=tuple(replace(n,parents=()) for n in g.nodes))
        good=features(g,('c','p'),np.array([100.,200.]),10,.5)
        bad=features(removed,('c','p'),np.array([100.,200.]),10,.5)
        np.testing.assert_array_equal(good[:4],bad[:4])
        self.assertAlmostEqual(good[4]-bad[4],.3)
        self.assertAlmostEqual(good[6]-bad[6],.6)

    def test_relationship_reaches_fitted_ranker(self):
        g=pair();bare=replace(g,nodes=tuple(replace(n,parents=()) for n in g.nodes))
        graphs=[g,bare];values=[];groups=[]
        for i in range(20):
            truth=str(i);wrong='wrong'+str(i)
            good=features(graphs[0],('c','p'),[100.,200.],10,.5)
            bad=features(graphs[1],('c','p'),[100.,200.],10,.5)
            values.extend([bad,good]);groups.append(dict(key=truth,candidates=[wrong,truth]))
        data=Dataset(groups,[2]*20,np.zeros(40));matrix=np.array(values)
        result=fit_rank(data,matrix,data.baseline,list(range(12)),list(range(12,20)),[True]*20,.1)
        for i in range(12,20):self.assertGreater(result['scores'][2*i+1],result['scores'][2*i]+.1)
        # Remove the relationships and regenerate the inputs: identical evidence
        # cannot rank the labels that the fixture planted.
        no_edges=np.tile(values[0],(40,1))
        null=fit_rank(data,no_edges,data.baseline,list(range(12)),list(range(12,20)),[True]*20,.1)
        np.testing.assert_array_equal(null['scores'][24:],np.zeros(16))

    def test_scale_training_only(self):
        data=Dataset([dict(key=str(i),candidates=['a','b']) for i in range(3)],[2]*3,np.zeros(6))
        matrix=np.array([[0.],[2.],[0.],[4.],[0.],[10000.]])
        x,scale=center_and_scale(data,matrix,[0,1],[True]*3)
        self.assertAlmostEqual(scale[0],np.sqrt(2.5))
        other=matrix.copy();other[4:]*=100
        self.assertEqual(center_and_scale(data,other,[0,1],[True]*3)[1][0],scale[0])

    def test_unavailable_baseline_and_denominator(self):
        data=Dataset([dict(key=str(i),candidates=[str(i),'wrong']) for i in range(5)],[2]*5,np.tile([.2,.1],5))
        x=np.tile([[0.],[1.]],(5,1));available=[True,True,True,False,False]
        result=fit_rank(data,x,data.baseline,[0,1,2],[3,4],available,.1)
        np.testing.assert_array_equal(result['scores'][6:],data.baseline[6:])
        self.assertEqual(len(data.scores(result['scores'],[3,4])),2)

    def test_no_training_overlap(self):
        data=Dataset([dict(key='a',candidates=['a','b'])],[2],[0,0])
        with self.assertRaisesRegex(ValueError,'overlap'):fit_rank(data,np.zeros((2,1)),data.baseline,[0],[0],[True],.1)

    def test_selection_ties_prefer_zero(self):
        options=[dict(mrr=.5,zero=False,penalty=10.,kappa=.25),dict(mrr=.5,zero=True)]
        self.assertTrue(choose(options)['zero'])


if __name__=='__main__':unittest.main()
