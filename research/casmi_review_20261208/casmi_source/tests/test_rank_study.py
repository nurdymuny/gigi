import unittest
import numpy as np
from scipy import sparse
from casmi.rank_bank import ContrastBank
from casmi.rank_study import BankView,choose_option,assert_partition


class StudyContracts(unittest.TestCase):
    def test_zero_correction_wins_ties_and_worse_validation(self):
        zero=dict(penalty=None,mrr=.8)
        self.assertIs(choose_option([zero,dict(penalty=.1,mrr=.8)]),zero)
        self.assertIs(choose_option([zero,dict(penalty=.1,mrr=.7)]),zero)
        self.assertEqual(choose_option([zero,dict(penalty=.1,mrr=.9)])['penalty'],.1)

    def test_shared_access_across_representations_and_orders(self):
        bank=ContrastBank(np.ones(8),[dict(columns=[0,7],sign=1)],np.arange(8.),tuple(range(8)),[])
        x=sparse.csr_matrix(np.arange(16).reshape(2,8))
        schedules=[]
        for order in ['gradient','hash']:
            raw=BankView(bank,'raw',order);folded=BankView(bank,'folded',order)
            self.assertEqual(raw.blocks(4),folded.blocks(4))
            self.assertEqual(sorted(j for b in raw.blocks(4) for j in b),list(range(8)))
            self.assertTrue(any(0 in b and 7 in b for b in raw.blocks(4)))
            np.testing.assert_array_equal(raw.materialize(x,[0,7]),x[:,[0,7]].toarray())
            self.assertGreater(np.linalg.norm(raw.materialize(x,[0,7])-folded.materialize(x,[0,7])),1.)
            schedules.append(raw.blocks(4))
        self.assertNotEqual(*schedules)

    def test_partition_refuses_external_or_fresh_overlap(self):
        assert_partition({1,2,3},{4,5},{3},{99})
        with self.assertRaisesRegex(ValueError,'external'):
            assert_partition({1,2,3},{3,4},{2},{99})
        with self.assertRaisesRegex(ValueError,'fresh'):
            assert_partition({1,2,99},{3,4},{2},{99})
        with self.assertRaisesRegex(ValueError,'inner'):
            assert_partition({1,2,3},{4,5},{4},{99})
