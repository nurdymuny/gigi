"""Small planted checks for the retained-bank replay contract; no data loads."""
import unittest
from dataclasses import replace
import numpy as np
import build_bank as bank
from casmi.fragment_score import Graph,Node


def pair():
    return Graph((.4,.6),(Node('a',1,2**-.5,True),Node('c',1,0,False,('p',)),
                          Node('d',0,0,True),Node('p',0,2**-.5,True)))


class BankContract(unittest.TestCase):
    def test_mean_parity_refuses_lost_score(self):
        same=np.array([[.1,.2,.3,.4,.5,.6,.7,.8]])
        bank.check_mean_parity(same,same.copy())
        changed=same.copy();changed[0,4]=0.
        with self.assertRaises(AssertionError):bank.check_mean_parity(changed,same)

    def test_noedge_control_is_separable_optimum(self):
        full=pair();bare=replace(full,nodes=tuple(replace(n,parents=()) for n in full.nodes))
        result=bank.solve_fast(bare,'greedy',.5,limit=100000,expected_hash=bare.digest)
        bank.verify_no_edges_optimum(bare,result)
        self.assertAlmostEqual(result['score'],.85)
        with self.assertRaises(AssertionError):bank.verify_no_edges_optimum(full,result)
        with self.assertRaises(AssertionError):bank.verify_no_edges_optimum(bare,{**result,'score':.84})

    def test_strict_oracle_matches_joint_plant(self):
        graph=pair();greedy=bank.solve_fast(graph,'greedy',.5)
        voracity=bank.solve_fast(graph,'voracity',.5);milp=bank.certify_strict(graph,.5)
        self.assertAlmostEqual(greedy['score'],.85)
        self.assertAlmostEqual(voracity['score'],.9)
        self.assertTrue(milp['certified']);self.assertEqual(milp['assignment'],('c','p'))
        self.assertAlmostEqual(milp['score'],.9)
        self.assertEqual(greedy['work_limit'],voracity['work_limit'])

    def test_strict_oracle_resolves_small_difference(self):
        graph=Graph((1.,),(Node('a',0,.8,True),Node('b',0,float(np.sqrt(.64-8e-8)),True)))
        result=bank.certify_strict(graph,.5)
        self.assertTrue(result['certified']);self.assertEqual(result['assignment'],('b',))
        self.assertAlmostEqual(result['score'],1-.5*(.64-8e-8),places=12)


if __name__=='__main__':unittest.main()
