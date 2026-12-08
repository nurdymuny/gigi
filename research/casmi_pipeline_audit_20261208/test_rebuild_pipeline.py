"""Planted score/rank gates for the clean runner; invented measurements only."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='2'
import unittest
import numpy as np
import rebuild_inputs as reader
from rebuild_pipeline import compose_design, score_head
from ranking_reference import evaluate


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.data=reader.Layout([dict(key='c',candidates=['a','b','c'])],np.array([3]),np.array([0,3]),np.zeros(3))
        self.common=np.zeros((3,38));self.scalar=np.array([0.,0.,4.]);self.offset=np.array([2.,1.,0.])
        self.model=dict(zero=False,coefficients=np.r_[np.zeros(38),1.],scale=np.ones(39))

    def test_scalar_promotes_planted_truth(self):
        design=compose_design(self.common,self.scalar,np.ones(3,bool))
        score=score_head(self.data,design,self.offset,[0],np.array([True]),self.model)
        np.testing.assert_allclose(score,np.array([2./3.,-1./3.,8./3.]),atol=1e-14,rtol=1e-14)
        self.assertEqual(evaluate(self.data,score,[0])[1][0],1)
        self.assertEqual(evaluate(self.data,self.offset,[0])[1][0],3)

    def test_masked_scalar_does_not_promote_truth(self):
        design=compose_design(self.common,self.scalar,np.zeros(3,bool))
        score=score_head(self.data,design,self.offset,[0],np.array([True]),self.model)
        np.testing.assert_array_equal(score,self.offset)
        self.assertEqual(evaluate(self.data,score,[0])[1][0],3)

    def test_original_unavailable_preserves_exact_offset(self):
        design=compose_design(self.common,self.scalar,np.ones(3,bool))
        score=score_head(self.data,design,self.offset,[0],np.array([False]),self.model)
        np.testing.assert_array_equal(score,self.offset)

    def test_common_columns_and_added_slot_preserved(self):
        common=np.arange(114.).reshape(3,38)
        design=compose_design(common,self.scalar,np.ones(3,bool))
        np.testing.assert_array_equal(design[:,:38],common)
        np.testing.assert_array_equal(design[:,38],self.scalar)

    def test_saved_scale_and_coefficient_are_applied(self):
        model=dict(self.model,coefficients=np.r_[np.zeros(38),3.],scale=np.r_[np.ones(38),2.])
        design=compose_design(self.common,self.scalar,np.ones(3,bool))
        score=score_head(self.data,design,self.offset,[0],np.array([True]),model)
        np.testing.assert_allclose(score,np.array([0.,-1.,4.]),atol=1e-14,rtol=1e-14)

    def test_zero_head_preserves_exact_offset(self):
        design=compose_design(self.common,self.scalar,np.ones(3,bool))
        score=score_head(self.data,design,self.offset,[0],np.array([True]),dict(zero=True))
        np.testing.assert_array_equal(score,self.offset)


if __name__=='__main__':unittest.main()
