import unittest
import numpy as np
from scipy import sparse
from casmi.observable_fold import quotient_rows, quotient_value_gradient, certify_walks, predict_quotient, prepare_quotient_training, fit_quotient_correction
from casmi.bit_experiment import listwise_value_gradient
from casmi.ranking import stable_rank
from casmi.bit_fit import Dataset, prepare_training, fit_correction


class ObservableFoldContracts(unittest.TestCase):
    def test_quotient_loss_preserves_multiplicity_and_individual_answer(self):
        x = sparse.csr_matrix([[1.,0], [1.,0], [0,1], [0,2], [0,2]])
        b = np.array([.1,.1,.2,.3,.3]); starts=np.array([0,3]); truth=np.array([1,3])
        q = quotient_rows(x,b,starts,truth)
        self.assertEqual(q.x.shape[0], 3)
        theta=np.array([.3,-.2]); penalty=.1
        value, grad = quotient_value_gradient(theta,q.x,q.baseline,q.starts,q.truth,penalty,q.multiplicity)
        full, fullgrad = listwise_value_gradient(theta,x,b,starts,truth,penalty)
        self.assertAlmostEqual(value,full,places=12)
        np.testing.assert_allclose(grad,fullgrad,atol=1e-12)

    def test_near_equal_contrasts_are_not_identified(self):
        x=sparse.csr_matrix([[1.], [1.+1e-10]])
        q=quotient_rows(x,np.zeros(2),np.array([0]),np.array([0]))
        self.assertEqual(q.x.shape[0],2)
        np.testing.assert_array_equal(q.lift(q.x.toarray().ravel()),x.toarray().ravel())

    def test_lift_retains_wrong_candidate_before_answer(self):
        x=sparse.csr_matrix([[1.],[1.],[0.]])
        q=quotient_rows(x,np.zeros(3),np.array([0]),np.array([1]))
        ids=['a_wrong','b_answer','c_wrong']
        values=predict_quotient(dict(beta=0.,coefficients=np.ones(1),scale=np.ones(1)),q)
        self.assertEqual(values.shape,(3,))
        ranked=[ids[i] for i in stable_rank(values,ids)]
        self.assertEqual(ranked.index('b_answer')+1,2)

    def test_quotient_fit_matches_full_fit_and_training_scale(self):
        groups=[dict(key=str(i),candidates=['wrong',str(i),'other']) for i in range(20)]
        data=Dataset(groups,[3]*20,np.tile([.1,.1,-.1],20))
        x=sparse.csr_matrix(np.tile([[1.,2.],[1.,2.],[0.,1.]],(20,1)))
        original=prepare_training(data,x,list(range(15)))
        prepared=prepare_quotient_training(data,x,list(range(15)))
        np.testing.assert_allclose(prepared[0].scale,original.scale,atol=1e-12)
        self.assertAlmostEqual(prepared[0].beta,original.beta,places=5)
        full=fit_correction(original,.1); reduced=fit_quotient_correction(prepared,.1)
        np.testing.assert_allclose(reduced['coefficients'],full['coefficients'],atol=1e-6)

    def test_notebook_query_certificate_and_forbidden_destination(self):
        a=np.array([[0,1,0,1],[1,0,2,1],[0,2,0,0],[1,1,0,0]],dtype=object)
        p,b,c=certify_walks(a,[[0,3],[1],[2]],[0,0,1,0])
        np.testing.assert_array_equal(a@p,p@b)
        self.assertEqual(int((np.linalg.matrix_power(b,4)@c)[0]),14)
        for steps in range(10):
            self.assertEqual(int(np.linalg.matrix_power(a,steps)[0,2]),int((np.linalg.matrix_power(b,steps)@c)[0]))
        with self.assertRaisesRegex(ValueError,'measurement distinguishes'):
            certify_walks(a,[[0,3],[1],[2]],[1,0,0,0])
        with self.assertRaisesRegex(ValueError,'not equitable'):
            certify_walks(a,[[0,1],[2],[3]],[0,0,1,0])
