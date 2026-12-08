"""Planted budget, relationship and accounting gates; no measurements loaded."""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest import mock
import numpy as np

OLD=Path('C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_joint_ranking_20261207')
sys.path.insert(0,str(OLD))
from joint import Factor,JointProblem
import budget_search as search


def pair(linked=True,fillers=0):
    names=['a_decoy','b_shared','c_decoy','d_shared']+[f'z{i:04d}' for i in range(fillers)]
    peaks=np.r_[0,0,1,1,np.arange(fillers)+2]
    unary=np.r_[.5,.45,.5,.45,np.full(fillers,.001)]
    factors=(Factor('identity',.25,(1,),(1.,),(3,),(1.,)),) if linked else ()
    return JointProblem(tuple(names),peaks,unary,factors,{})


class BudgetTests(unittest.TestCase):
    def test_pair_escapes_single_local_minimum(self):
        g,v=search.solve_both(pair(),1000)
        self.assertEqual(g['assignment'],[0,2]);self.assertEqual(v['assignment'],[1,3])
        self.assertAlmostEqual(g['score'],1.);self.assertAlmostEqual(v['score'],1.15)
        self.assertGreater(v['accepted_pair_moves'],0)

    def test_geometry_removal_removes_escape(self):
        g,v=search.solve_both(pair(False),1000)
        self.assertEqual(v['assignment'],[0,2]);self.assertEqual(v['score'],1.)
        self.assertEqual(v['accepted_pair_moves'],0)

    def test_reserved_refinement_runs_after_seed_exhaustion(self):
        g,v=search.solve_both(pair(fillers=30),100)
        self.assertTrue(v['seed_exhausted'])
        self.assertGreater(v['stage_work']['single'],0)
        self.assertGreater(v['stage_work']['pair'],0)
        self.assertGreater(v['accepted_pair_moves'],0)
        self.assertGreater(v['score'],v['seed_score'])

    def test_pair_reservation_survives_single_budget_exhaustion(self):
        _,v=search.solve_both(pair(fillers=30),100)
        self.assertTrue(v['single_quota_exhausted'])
        self.assertGreater(v['stage_work']['pair'],0)

    def test_stage_limits_and_every_proposal_are_charged(self):
        _,v=search.solve_both(pair(fillers=30),100)
        self.assertEqual(v['stage_limits'],{'greedy':50,'single':25,'pair':25})
        self.assertEqual(v['work'],sum(v['stage_work'].values()))
        self.assertEqual(v['measured_delta_calls']+1,v['work'])
        self.assertLessEqual(v['work'],100)
        for phase,n in v['stage_work'].items():self.assertLessEqual(n,v['stage_limits'][phase])

    def test_seed_retained_without_refinement_gain(self):
        p=JointProblem(('a','b'),np.array([0,1]),np.array([.5,.3]),(),{})
        _,v=search.solve_both(p,100)
        self.assertEqual(v['assignment'],v['seed_assignment'])
        self.assertEqual(v['score'],.8)
        self.assertEqual(v['seed_score'],.8)

    def test_regressing_refinement_cannot_erase_seed(self):
        p=JointProblem(('a','b'),np.array([0,1]),np.array([.5,.3]),(),{})
        def corrupt_refinement(*args):
            args[11][:]=False
            return -1.
        with mock.patch.object(search,'_refine',side_effect=corrupt_refinement):
            result=search.solve(p,'voracity',100)
        self.assertEqual(result['assignment'],[0,1])
        self.assertEqual(result['score'],.8)

    def test_greedy_gets_full_budget_not_voracity_seed_budget(self):
        g,v=search.solve_both(pair(fillers=30),100)
        self.assertEqual(g['work_limit'],v['work_limit'])
        self.assertGreater(g['stage_work']['greedy'],v['stage_work']['greedy'])
        self.assertFalse(v['dominates_full_budget_greedy_claim'])

    def test_candidate_order_reverses_with_geometry(self):
        wrong=JointProblem(('a','b'),np.array([0,1]),np.array([.525,.525]),(),{})
        g,v=search.solve_both(pair(),1000);_,w=search.solve_both(wrong,1000)
        self.assertLess(g['score'],w['score']);self.assertGreater(v['score'],w['score'])
        self.assertLess(search.solve(pair(False),'voracity',1000)['score'],w['score'])

    def test_no_same_peak_pair(self):
        p=JointProblem(('a','b'),np.array([0,0]),np.array([.4,.5]),(Factor('identity',100.,(0,),(1.,),(1,),(1.,)),),{})
        _,v=search.solve_both(p,100)
        self.assertEqual(v['assignment'],[1]);self.assertEqual(v['score'],.5)

    def test_empty_is_valid(self):
        p=JointProblem((),np.array([],int),np.array([]),(),{})
        _,v=search.solve_both(p,100)
        self.assertEqual(v['assignment'],[]);self.assertEqual(v['score'],0.);self.assertEqual(v['work'],1)

    def test_invalid_budget(self):
        for budget in [0,1,2,3,True,-1,1.5]:
            with self.subTest(budget=budget),self.assertRaises(ValueError):search.solve_both(pair(),budget)

    def test_three_way_escape_is_reported_as_remaining_limit(self):
        p=JointProblem(tuple(f'n{i}' for i in range(6)),np.arange(6)//2,
            np.tile([1./3.,.2],3),tuple(Factor('identity',.15,(a,),(1.,),(b,),(1.,)) for a,b in ((1,3),(3,5),(1,5))),{})
        g,v=search.solve_both(p,1000)
        self.assertAlmostEqual(g['score'],1.)
        self.assertAlmostEqual(v['score'],1.)
        self.assertAlmostEqual(p.score([1,3,5]),1.05)

    def test_direct_objective_and_budget_random(self):
        rng=np.random.default_rng(71829)
        for _ in range(12):
            factors=[]
            for j in range(5):
                left=tuple(int(i) for i in rng.choice(12,3,replace=False));right=tuple(int(i) for i in rng.choice(12,3,replace=False))
                factors.append(Factor('identity',.1,left,tuple(rng.uniform(.1,1.,3)),right,tuple(rng.uniform(.1,1.,3))))
            p=JointProblem(tuple(f'n{i:02d}' for i in range(12)),np.arange(12)//2,rng.uniform(0,.1,12),tuple(factors),{})
            g,v=search.solve_both(p,200)
            for r in (g,v):
                self.assertAlmostEqual(r['score'],p.score(r['assignment']),places=12)
                self.assertLessEqual(r['work'],200)
                self.assertEqual(r['measured_delta_calls']+1,r['work'])
            self.assertGreaterEqual(v['score']+1e-12,v['seed_score'])


if __name__=='__main__':unittest.main()
