import unittest
from types import SimpleNamespace
import numpy as np
from bank import common_available, validate_outputs, select_pilot, verify_digest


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


if __name__=='__main__':unittest.main()
