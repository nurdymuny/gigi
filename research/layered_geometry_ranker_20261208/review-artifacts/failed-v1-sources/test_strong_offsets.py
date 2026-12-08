"""Planted role, data-binding, scaling and correction controls."""
import unittest
from types import SimpleNamespace
import numpy as np
from scipy import sparse
import strong_offsets as s


def fixture(n=24):
    groups=[dict(key=f'q{i}',candidates=[f'wrong{i}',f'q{i}']) for i in range(n)]
    data=s.Dataset(groups,np.full(n,2),np.tile([1.,0.],n))
    x=np.zeros((2*n,8)); x[:,0]=np.tile([-1.,1.],n)
    return data,x


class OffsetTests(unittest.TestCase):
    def test_roles_refuse_overlap(self):
        with self.assertRaises(ValueError):s.validate_roles([0,1],[1,2],4)

    def test_roles_refuse_duplicates(self):
        with self.assertRaises(ValueError):s.validate_roles([0,0],[2],4)

    def test_feature_digest_changes_when_values_change(self):
        a=np.arange(8,dtype=float); expected=s.array_digest(a)
        a[3]+=1
        with self.assertRaises(ValueError):s.verify_array(a,expected)

    def test_training_scale_never_reads_external(self):
        data,_=fixture(3); x=np.array([[-1.,-2.],[1.,2.],[-3.,-4.],[3.,4.],[-900.,-700.],[900.,700.]])
        scale=s.fit_scale(data,x,[0,1],np.ones(3,bool))
        np.testing.assert_allclose(scale,np.sqrt([5.,10.]))
        x[4:]*=100
        np.testing.assert_array_equal(scale,s.fit_scale(data,x,[0,1],np.ones(3,bool)))

    def test_correction_changes_planted_rank(self):
        data,_=fixture(1); offset=np.array([1.,0.]); x=np.array([[-2.],[2.]])
        model=dict(zero=False,scale=[2.],coefficients=[1.])
        score=s.apply_common(data,x,offset,[0],model)
        np.testing.assert_allclose(score,[0.,1.]); self.assertEqual(np.argmax(score),1)
        np.testing.assert_array_equal(offset,[1.,0.])

    def test_condition_input_used_and_unavailable_falls_back(self):
        data,x=fixture(24); old=np.arange(48,dtype=float)+1000
        available=np.ones(24,bool);available[0]=False;available[23]=False
        captured={}
        def fit(d,matrix,train,external):
            captured.update(matrix=matrix.toarray(),train=train,external=external)
            tr=np.full(48,np.nan);ex=tr.copy()
            tr[d.rows(train)]=3.;ex[d.rows(external)]=7.
            return SimpleNamespace(training_scores=tr,external_scores=ex,models=[],provenance=[])
        score,record=s.stage_baseline(data,sparse.csr_matrix(x),available,list(range(18)),list(range(18,24)),old,fit)
        np.testing.assert_array_equal(captured['matrix'],x)
        self.assertEqual(captured['train'],list(range(1,18)))
        self.assertEqual(captured['external'],list(range(18,23)))
        np.testing.assert_array_equal(score[:2],old[:2]);np.testing.assert_array_equal(score[-2:],old[-2:])
        np.testing.assert_array_equal(score[2:36],np.full(34,3.))
        self.assertEqual(record['fallback_training_ids'],[0])
        self.assertEqual(record['fallback_external_ids'],[23])

    def test_unassigned_scores_stay_nan(self):
        data,x=fixture(24)
        def fit(d,matrix,train,external):
            tr=np.full(48,np.nan);ex=tr.copy();tr[d.rows(train)]=3;ex[d.rows(external)]=7
            return SimpleNamespace(training_scores=tr,external_scores=ex,models=[],provenance=[])
        score,_=s.stage_baseline(data,sparse.csr_matrix(x),np.ones(24,bool),list(range(18)),[18,19],np.zeros(48),fit)
        self.assertTrue(np.isnan(score[40:]).all())

    def test_zero_wins_inner_ties_then_stronger_penalty(self):
        options=[dict(mrr=.7,zero=False,penalty=.1),dict(mrr=.7,zero=False,penalty=10.),dict(mrr=.7,zero=True)]
        self.assertTrue(s.choose(options)['zero'])
        self.assertEqual(s.choose(options[:2])['penalty'],10.)

    def test_real_crossfit_uses_disjoint_roles_and_condition_feature(self):
        data,x=fixture(24)
        score,record=s.stage_baseline(data,sparse.csr_matrix(x),np.ones(24,bool),list(range(18)),list(range(18,24)),np.zeros(48))
        self.assertTrue(np.isfinite(score).all())
        for r in record['provenance']:
            self.assertFalse(set(r['fit_ids'])&set(r['predicted_ids']))
        self.assertGreater(score[-1],score[-2])


if __name__=='__main__':unittest.main()
