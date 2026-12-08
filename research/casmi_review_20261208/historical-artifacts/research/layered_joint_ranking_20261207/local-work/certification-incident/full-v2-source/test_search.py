"""Planted joint-search mechanisms; no molecule labels or reserved data."""
import unittest
import numpy as np

from joint import Factor, JointProblem
from search import solve, solve_both


def hidden_pair(linked=True):
    factors = (Factor('identity', .25, (1,), (1.,), (3,), (1.,)),) if linked else ()
    return JointProblem(('a_decoy', 'b_shared', 'c_decoy', 'd_shared'),
                        np.array([0, 0, 1, 1]), np.array([.5, .45, .5, .45]), factors, {})


class SearchTests(unittest.TestCase):
    def test_single_swaps_cannot_escape_but_joint_move_does(self):
        problem = hidden_pair()
        self.assertEqual(problem.score([0,2]), 1.)
        self.assertAlmostEqual(problem.score([1,2]), .95)
        self.assertAlmostEqual(problem.score([0,3]), .95)
        greedy, voracity = solve_both(problem)
        self.assertEqual(greedy['assignment'], [0,2])
        self.assertEqual(voracity['assignment'], [1,3])
        self.assertAlmostEqual(greedy['score'], 1.)
        self.assertAlmostEqual(voracity['score'], 1.15)
        self.assertGreater(voracity['accepted_pair_moves'], 0)

    def test_relationship_deletion_removes_group_advantage(self):
        greedy, voracity = solve_both(hidden_pair(False))
        self.assertEqual(greedy['assignment'], [0,2])
        self.assertEqual(voracity['assignment'], [0,2])
        self.assertEqual(voracity['score'], 1.)
        self.assertEqual(voracity['accepted_pair_moves'], 0)

    def test_candidate_ranking_reverses_only_with_joint_relationship(self):
        # Wrong candidate has a convincing but unrelated explanation, score1.05.
        wrong = JointProblem(('a','b'), np.array([0,1]), np.array([.525,.525]), (), {})
        true_g, true_v = solve_both(hidden_pair())
        wrong_g, wrong_v = solve_both(wrong)
        self.assertLess(true_g['score'], wrong_g['score'])
        self.assertGreater(true_v['score'], wrong_v['score'])
        self.assertLess(solve(hidden_pair(False), method='voracity')['score'], wrong_v['score'])

    def test_shared_greedy_work_is_charged_to_voracity(self):
        greedy, voracity = solve_both(hidden_pair())
        self.assertEqual(voracity['greedy_work'], greedy['work'])
        self.assertEqual(voracity['stage_work']['greedy'], greedy['work'])
        self.assertEqual(voracity['work'], sum(voracity['stage_work'].values()))
        self.assertGreater(voracity['work'], greedy['work'])
        self.assertEqual(voracity['greedy_score'], greedy['score'])
        self.assertGreaterEqual(voracity['score'], greedy['score'])

    def test_budget_exhaustion_returns_valid_shared_incumbent(self):
        greedy, voracity = solve_both(hidden_pair(), work_limit=2)
        self.assertEqual(greedy['work'], 2)
        self.assertEqual(voracity['work'], 2)
        self.assertTrue(greedy['exhausted'])
        self.assertTrue(voracity['exhausted'])
        self.assertEqual(voracity['assignment'], greedy['assignment'])
        self.assertEqual(voracity['score'], hidden_pair().score(voracity['assignment']))

    def test_pairs_respect_peak_exclusivity(self):
        problem=JointProblem(('a','b'),np.array([0,0]),np.array([.4,.5]),
            (Factor('identity',10.,(0,),(1.,),(1,),(1.,)),),{})
        result=solve(problem,method='voracity')
        self.assertEqual(result['assignment'],[1])
        self.assertEqual(result['score'],.5)

    def test_factor_weights_and_minimum_are_used(self):
        problem=JointProblem(('a','b'),np.array([0,1]),np.array([.2,.3]),
            (Factor('energy',.4,(0,),(2.,),(1,),(.25,)),),{})
        result=solve(problem,method='voracity')
        self.assertAlmostEqual(result['score'], .6)
        self.assertGreater(result['factor_visits'],0)

    def test_unrelated_dictionary_size_is_not_limited_to_2048(self):
        n=2101
        unary=np.zeros(n);unary[-1]=1.
        problem=JointProblem(tuple(f'n{i:05d}' for i in range(n)),np.arange(n),unary,(),{})
        result=solve(problem,method='greedy',work_limit=n+1)
        self.assertEqual(result['work'],n+1)
        self.assertTrue(result['exhausted'])
        self.assertEqual(result['assignment'],[n-1])
        self.assertEqual(result['score'],1.)

    def test_deterministic_ties_use_canonical_node_identifiers(self):
        problem=JointProblem(('z','a'),np.array([0,0]),np.array([.5,.5]),(),{})
        self.assertEqual(solve(problem,method='greedy')['assignment'],[1])

    def test_empty_problem(self):
        problem=JointProblem((),np.array([],dtype=int),np.array([]),(),{})
        result=solve(problem,method='voracity')
        self.assertEqual(result['assignment'],[])
        self.assertEqual(result['score'],0.)
        self.assertEqual(result['work'],1)

    def test_invalid_budget_and_method_refused(self):
        for value in (0,-1,True,1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError): solve(hidden_pair(),work_limit=value)
        with self.assertRaises(ValueError): solve(hidden_pair(),method='oracle')

    def test_solve_and_shared_execution_agree(self):
        greedy, voracity=solve_both(hidden_pair())
        for method,shared in [('greedy',greedy),('voracity',voracity)]:
            separate=solve(hidden_pair(),method=method)
            for key in ('assignment','score','work','exhausted','greedy_work'):
                self.assertEqual(separate[key],shared[key])

    def test_single_replacement_is_a_real_search_mechanism(self):
        problem=JointProblem(('a','b','c'),np.array([0,0,1]),np.array([.6,.5,.4]),
            (Factor('energy',.3,(1,),(1.,),(2,),(1.,)),),{})
        greedy,voracity=solve_both(problem)
        self.assertEqual(greedy['assignment'],[0,2])
        self.assertEqual(voracity['assignment'],[1,2])
        self.assertAlmostEqual(voracity['score'],1.2)
        self.assertEqual(voracity['accepted_single_moves'],1)

    def test_zero_gain_moves_are_not_accepted(self):
        problem=JointProblem(('a','b'),np.array([0,0]),np.array([.5,.5]),(),{})
        result=solve(problem,method='voracity')
        self.assertEqual(result['assignment'],[0])
        self.assertEqual(result['accepted_single_moves'],0)
        self.assertEqual(result['accepted_pair_moves'],0)
        self.assertFalse(result['exhausted'])

    def test_pair_evaluation_costs_the_same_budget_unit(self):
        greedy=solve(hidden_pair(),method='greedy')
        without_pair=solve(hidden_pair(),method='voracity',work_limit=greedy['work']+4)
        with_pair=solve(hidden_pair(),method='voracity',work_limit=greedy['work']+5)
        self.assertEqual(without_pair['score'],1.)
        self.assertEqual(without_pair['stage_work']['pair'],0)
        self.assertAlmostEqual(with_pair['score'],1.15)
        self.assertEqual(with_pair['stage_work']['pair'],1)
        self.assertEqual(with_pair['work'],greedy['work']+5)
        self.assertEqual(with_pair['work'],sum(with_pair['stage_work'].values()))

    def test_sparse_deltas_match_direct_ledgers_on_overlapping_factors(self):
        rng=np.random.default_rng(71947)
        for seed in range(12):
            factors=[]
            for fi in range(9):
                left=tuple(int(x) for x in rng.choice(12,size=3,replace=False))
                right=tuple(int(x) for x in rng.choice(12,size=3,replace=False))
                factors.append(Factor('energy',float(rng.uniform(.01,.2)),left,tuple(rng.uniform(.1,1.,3)),
                                      right,tuple(rng.uniform(.1,1.,3))))
            problem=JointProblem(tuple(f'n{i:02}' for i in range(12)),np.arange(12)//2,
                rng.uniform(0.,.1,12),tuple(factors),{})
            with self.subTest(seed=seed):
                greedy,voracity=solve_both(problem,work_limit=1000)
                self.assertAlmostEqual(greedy['score'],problem.score(greedy['assignment']),places=12)
                self.assertAlmostEqual(voracity['score'],problem.score(voracity['assignment']),places=12)
                self.assertGreaterEqual(voracity['score']+1e-12,greedy['score'])
                self.assertLessEqual(voracity['work'],1000)


if __name__=='__main__':unittest.main()
