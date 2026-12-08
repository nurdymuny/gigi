import unittest
import numpy as np
from casmi.rank_certified import RankProblem,rank_search
from casmi.geometry_diagnosis import exhaust_supports,pair_geometry


class DiagnosisContracts(unittest.TestCase):
    def test_exhaustive_audit_catches_a_planted_greedy_miss(self):
        rng=np.random.default_rng(820);u=rng.normal(size=80)
        d=np.column_stack((u+.1,-u+.1,.8+rng.normal(size=80),.8+rng.normal(size=80)))
        x=np.empty((160,4));x[::2]=d/2;x[1::2]=-d/2
        p=RankProblem(x,np.zeros(160),np.arange(0,160,2),np.arange(0,160,2),1e-5)
        greedy=rank_search(p,2,'forward').fit
        audit=exhaust_supports(p,greedy)
        self.assertEqual(audit['supports_checked'],11)
        self.assertEqual(audit['best_support'],[0,1])
        self.assertGreater(audit['measured_improvement'],.01)

    def test_exhaustive_audit_recognizes_a_greedy_optimum(self):
        x=np.array([[1.,0.],[-1.,0.],[1.,1.],[-1.,-1.]])
        p=RankProblem(x,np.zeros(4),np.array([0,2]),np.array([0,2]),.1)
        fit=rank_search(p,2,'forward').fit;result=exhaust_supports(p,fit)
        self.assertEqual(result['supports_checked'],4)
        self.assertLessEqual(result['possible_improvement_upper_bound'],2e-10)

    def test_probability_distance_can_reverse_a_logit_margin(self):
        z=np.array([10.,-2.,-2.]);from scipy.special import expit
        correct=np.ones(3);wrong=np.zeros(3)
        result=pair_geometry(correct,wrong,expit(z),np.eye(3),np.eye(3),np.zeros(3),z)
        self.assertAlmostEqual(result['logit_margin'],6.)
        self.assertLess(result['probability_distance_margin'],0.)
        direct=np.sum((wrong-expit(z))**2)-np.sum((correct-expit(z))**2)
        self.assertAlmostEqual(result['probability_distance_margin'],direct,places=12)

    def test_sketch_alias_is_distinct_from_raw_alias(self):
        r=pair_geometry(np.array([1.,0.]),np.array([0.,1.]),np.zeros(2),np.ones((2,1)),np.ones((1,1)),np.zeros(1),np.zeros(2))
        self.assertEqual(r['raw_squared_separation'],2.)
        self.assertEqual(r['sketch_squared_separation'],0.)

    def test_head_loss_and_squaring_loss_are_distinct(self):
        raw=np.eye(2);head=np.array([[1.],[0.]])
        lost=pair_geometry(np.array([0.,1.]),np.zeros(2),np.zeros(2),raw,head,np.zeros(2),np.zeros(2))
        self.assertEqual(lost['sketch_squared_separation'],1.)
        self.assertEqual(lost['head_squared_separation'],0.)
        reflected=pair_geometry(np.array([1.,0.]),np.zeros(2),np.array([.5,0.]),raw,head,np.zeros(2),np.zeros(2))
        self.assertEqual(reflected['head_squared_separation'],1.)
        self.assertEqual(reflected['energy_difference_norm'],0.)


if __name__=='__main__':unittest.main()
