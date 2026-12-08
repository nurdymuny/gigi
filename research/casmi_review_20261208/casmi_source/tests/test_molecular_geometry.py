import unittest
from unittest.mock import patch
import numpy as np
from casmi.molecular_geometry import learn_metric, fixed_metric, distance_blocks, fit_geometry, shared_search,materialize


class GeometryContracts(unittest.TestCase):
    def test_learned_geometry_resolves_oblique_contrast(self):
        # Nuisance and identity directions overlap in every raw coordinate.
        nuisance=np.array([1.,1.])/np.sqrt(2);signal=np.array([1.,-1.])/np.sqrt(2)
        positive=np.array([v*nuisance for v in [-8,-4,4,8]])
        negatives=[np.array([p+2*signal,p-2*signal]) for p in positive]
        learned=learn_metric(positive,negatives,20*np.outer(nuisance,nuisance),1)
        fixed=fixed_metric(2,1)
        for p in [6*nuisance,-6*nuisance]:
            residuals=np.stack([p,p+2*signal,p-2*signal])
            distances=np.sum(((residuals-learned['bias'])@learned['head'])**2,axis=1)
            self.assertLess(distances[0]+1.,min(distances[1:]))
        residuals=np.stack([6*nuisance,6*nuisance+2*signal,6*nuisance-2*signal])
        fixed_dist=np.sum((residuals@fixed['head'])**2,axis=1)
        self.assertGreater(fixed_dist[0],min(fixed_dist[1:]))

    def test_negative_scatter_changes_the_selected_direction(self):
        positive=np.array([[1,0],[-1,0],[0,1],[0,-1]],float)
        negatives=[np.array([[5.,0],[-5.,0]]) for _ in positive]
        model=learn_metric(positive,negatives,np.zeros((2,2)),1)
        self.assertGreater(abs(model['head'][0,0]),.99)
        rotated=learn_metric(positive,[v[:,::-1] for v in negatives],np.zeros((2,2)),1)
        self.assertGreater(abs(rotated['head'][1,0]),.99)

    def test_repeated_view_covariance_changes_the_geometry(self):
        positive=np.array([[1,0],[-1,0],[0,1],[0,-1]],float)
        negatives=[np.array([[3.,0],[-3.,0],[0,2],[0,-2]]) for _ in positive]
        model=learn_metric(positive,negatives,np.diag([100.,0]),1)
        self.assertGreater(abs(model['head'][1,0]),.99)
        without=learn_metric(positive,negatives,np.zeros((2,2)),1)
        self.assertGreater(abs(without['head'][0,0]),.99)

    def test_alignment_is_learned_and_frozen(self):
        bias=np.array([3.,-2.]);positive=np.tile(bias,(4,1))
        negatives=[np.stack([bias+[1,0],bias-[1,0]]) for _ in positive]
        model=learn_metric(positive,negatives,np.eye(2),1)
        np.testing.assert_allclose(model['bias'],bias)
        blocks=distance_blocks(np.array([bias,bias+[1.,0.]]),np.zeros(2),np.zeros((1,2)),model)
        self.assertAlmostEqual(blocks[0,0],0.,places=12)
        self.assertLess(blocks[1,0],-.9)

    def test_context_block_preserves_mean_and_measured_reliability(self):
        model=fixed_metric(2,1);c=np.array([[2.,0.],[3.,0.]])
        one=distance_blocks(c,np.zeros(2),np.zeros((1,2)),model)
        many=distance_blocks(c,np.zeros(2),np.array([[-2.,0.],[2.,0.]]),model)
        np.testing.assert_array_equal(one[:,0],many[:,0])
        self.assertLess(abs(many[0,1]),abs(one[0,1])/2)
        np.testing.assert_allclose(many[:,1],many[:,0]/5)

    def fixture(self):
        q=np.zeros((4,2));c=np.tile(np.array([[0.,0.],[2.,1.]]),(4,1))
        return dict(query=q,candidates=c,starts=np.arange(0,10,2),truth=np.zeros(4,dtype=int),
                    views=np.array([[-1.,0.],[1.,0.],[-2.,0.],[2.,0.],[-1.,0.],[1.,0.],[-1.,0.],[1.,0.]]),view_starts=np.arange(0,10,2),
                    keys=['a','b','c','sealed-example'])

    def test_geometry_ignores_external_labels_and_measurements(self):
        data=self.fixture();scores=np.tile([0.,1.],4)
        a=fit_geometry(data,[0,1,2],scores,dimensions=1)
        data['query'][3]=1e9;data['candidates'][6:]=1e9;data['truth'][3]=1
        data['views'][6:]=1e9;scores[6:]=np.nan
        try:b=fit_geometry(data,[0,1,2],scores,dimensions=1)
        except ValueError as error:self.fail('held-out data affected fitting: '+str(error))
        for field in ['head','bias','positive_covariance','negative_scatter','view_covariance']:
            np.testing.assert_array_equal(a[field],b[field])
        self.assertEqual(a['training_keys'],['a','b','c'])

    def test_duplicate_views_do_not_reweight_molecules(self):
        data=self.fixture();scores=np.tile([0.,1.],4)
        a=fit_geometry(data,[0,1,2],scores,dimensions=1)
        data['views']=np.concatenate([np.tile(data['views'][:2],(5,1)),data['views'][2:]])
        data['view_starts']=np.array([0,10,12,14,16])
        b=fit_geometry(data,[0,1,2],scores,dimensions=1)
        np.testing.assert_allclose(a['view_covariance'],b['view_covariance'],atol=1e-12)

    def test_geometry_refuses_nonfinite_or_unmeasured_fit(self):
        with self.assertRaisesRegex(ValueError,'finite'):
            learn_metric(np.array([[np.nan,0],[1,2]]),[np.ones((1,2))]*2,np.eye(2),1)
        with self.assertRaisesRegex(ValueError,'training'):
            fit_geometry(self.fixture(),[],np.ones(8),dimensions=1)

    def test_unmeasured_query_keeps_zero_correction(self):
        data=self.fixture();data['measured']=np.array([True,True,True,False])
        data['query'][3]=np.nan;data['views'][6:]=np.nan
        model=fit_geometry(data,[0,1,2,3],np.ones(8),dimensions=1)
        self.assertEqual(model['training_ids'],[0,1,2])
        try:features=materialize(data,model,[3])
        except ValueError as error:self.fail('unmeasured data entered geometry: '+str(error))
        np.testing.assert_array_equal(features[6:],np.zeros((2,2)))

    def test_greedy_and_voracity_receive_identical_geometry(self):
        rng=np.random.default_rng(34);x=rng.normal(size=(24,4))
        x[::2]+=np.array([1.,-1.,0.,0.]);before=x.copy()
        try:
            results=shared_search(x,np.zeros(24),np.arange(0,24,2),np.arange(0,24,2),.1,
                                  methods=['forward','v2'],budget=2)
        except ValueError as error:self.fail('shared-geometry comparison failed: '+str(error))
        self.assertEqual(results['forward']['geometry_sha256'],results['v2']['geometry_sha256'])
        self.assertEqual(results['forward']['geometry_sha256'],results['input_sha256'])
        np.testing.assert_array_equal(x,before)
        self.assertLessEqual(results['v2']['fit'].loss,results['forward']['fit'].loss+1e-10)
        self.assertGreater(results['v2']['work']['backward_steps'],0)


if __name__=='__main__':unittest.main()
