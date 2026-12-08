import unittest
from types import SimpleNamespace
import numpy as np
from bank import common_available, validate_outputs, select_pilot, verify_digest, reconcile_certificate


class BankTests(unittest.TestCase):
    def test_failed_candidate_disables_entire_query(self):
        self.assertTrue(common_available(True,[True,True],[True,True]))
        self.assertFalse(common_available(True,[True,False],[True,True]))
        self.assertFalse(common_available(True,[True,False,False],[True,True,False]))
    def test_unattempted_cannot_certify(self):
        with self.assertRaises(AssertionError):common_available(True,[True],[False])
    def test_no_pairs_is_not_observed_joint_zero(self):
        self.assertFalse(common_available(False,[False,False],[False,False]))
        self.assertFalse(common_available(True,[],[]))
    def test_attempts_must_be_prefix_and_stop_after_failure(self):
        with self.assertRaises(AssertionError):common_available(True,[False,True],[False,True])
        with self.assertRaises(AssertionError):common_available(True,[False,True],[True,True])
    def test_all_full_candidates_required(self):
        a={m:np.zeros(3) for m in ('greedy','voracity','milp','separable','unlinked')}
        a.update(certified=np.ones(3,bool),attempted=np.ones(3,bool))
        validate_outputs(a,3)
        with self.assertRaises(AssertionError):validate_outputs(a,4)
    def test_nonfinite_is_not_a_score(self):
        a={m:np.zeros(2) for m in ('greedy','voracity','milp','separable','unlinked')}
        a.update(certified=np.ones(2,bool),attempted=np.ones(2,bool))
        a['voracity'][0]=np.nan
        with self.assertRaises(AssertionError):validate_outputs(a,2)
    def test_pilot_uses_metadata_only_and_all_nodes_later(self):
        rows=[dict(index=i,key=str(i),candidates=4,pair_count=int(i!=3)) for i in range(20)]
        selected=select_pilot(rows)
        self.assertEqual(len(selected),16)
        self.assertNotIn(3,[r['index'] for r in selected])
        self.assertEqual(selected,select_pilot(list(reversed(rows))))
        self.assertTrue(all(r['candidate_indices']==[0,1] for r in selected))
    def test_source_digest_mismatch_refused(self):
        verify_digest('abc','abc')
        with self.assertRaises(AssertionError):verify_digest('abc','def')
    def test_false_certificate_is_unavailable_not_accepted_or_fabricated(self):
        from joint import JointProblem
        p=JointProblem(('a','b'),[0,0],[.4,.5])
        oracle=dict(assignment=[0],score=.4,bound=.4,gap=0.,certified=True,status='optimal',nodes=0,
            elapsed_seconds=.1,time_limit=2.,node_limit=100000,component_receipts=[],components=1)
        searched={m:dict(assignment=[1],score=.5) for m in ('greedy','voracity')}
        fixed,witnesses=reconcile_certificate(p,oracle,searched)
        self.assertFalse(fixed['certified'])
        self.assertEqual(fixed['status'],'numerical_refusal')
        self.assertGreaterEqual(fixed['bound'],.5)
        self.assertEqual(fixed['score'],p.score(fixed['assignment']))
        self.assertEqual(witnesses,searched)
        self.assertEqual(oracle['status'],'optimal')
    def test_valid_certificate_is_unchanged(self):
        from joint import JointProblem
        p=JointProblem(('a',),[0],[.5])
        oracle=dict(score=.5,bound=.5,certified=True)
        searched={m:dict(assignment=[0],score=.5) for m in ('greedy','voracity')}
        fixed,witnesses=reconcile_certificate(p,oracle,searched)
        self.assertIs(fixed,oracle)
        self.assertIsNone(witnesses)
    def test_separable_feasible_lower_bound_also_refuses_false_certificate(self):
        from joint import JointProblem
        p=JointProblem(('a','b'),[0,0],[.4,.5])
        oracle=dict(assignment=[0],score=.4,bound=.4,gap=0.,certified=True,status='optimal',nodes=0,
            elapsed_seconds=.1,time_limit=2.,node_limit=100000,component_receipts=[],components=1)
        searched={m:dict(assignment=[0],score=.4) for m in ('greedy','voracity')}
        fixed,_=reconcile_certificate(p,oracle,searched,known_feasible_score=.5)
        self.assertFalse(fixed['certified'])
        self.assertGreaterEqual(fixed['bound'],.5)


if __name__=='__main__':unittest.main()
