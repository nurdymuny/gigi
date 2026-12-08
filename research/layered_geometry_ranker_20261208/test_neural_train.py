"""Exact full-query gradients and neural-ranker integration controls."""
import copy
import unittest
from types import SimpleNamespace
import numpy as np
import torch
torch.set_num_threads(2)
import neural_train as neural
from neural_train import chunked_backward,partition_candidates,method_evidence,validate_roles,NeuralScorer,PreparedGraphCache,NeuralConfig,evaluate,fit
from layered_model import collate_graphs
from test_layered_model import fixture,trained_fixture


class NeuralTrainTests(unittest.TestCase):
    def test_replay_refusal_names_error_and_query_context(self):
        parameter=torch.nn.Parameter(torch.tensor([1.,2.],dtype=torch.float64));calls=[0]
        def forward(chunk):
            calls[0]+=1
            return parameter+(2e-6 if calls[0]>1 else 0.)
        with self.assertRaisesRegex(ValueError,r'error=.*chunk=1/1.*query.*123.*method.*greedy.*epoch.*3'):
            chunked_backward(forward,[None],0,context=dict(query=123,method='greedy',epoch=3))
        self.assertIsNone(parameter.grad)

    @unittest.skipUnless(torch.cuda.is_available(),'CUDA required for reduction repeatability gate')
    def test_cuda_graph_scores_and_gradients_repeat_exactly(self):
        neural.configure_runtime()
        rng=np.random.default_rng(9017);graph=fixture();repeats=8192
        graph['node_x']=np.tile(graph['node_x'],(repeats,1))
        graph['node_x'][:,1]+=rng.uniform(-.09,.09,len(graph['node_x']))
        graph['node_x'][:,3]+=rng.uniform(-.02,.02,len(graph['node_x']))
        graph['node_peak']=np.tile(np.arange(4),repeats);graph['node_layer']=np.zeros(4*repeats,int)
        graph['incidence_node']=np.r_[np.arange(2,4*repeats,4),np.arange(0,4*repeats,4)]
        graph['incidence_factor']=np.zeros(2*repeats,int)
        graph['incidence_side']=np.r_[np.zeros(repeats,int),np.ones(repeats,int)]
        graph['incidence_weight']=rng.uniform(.1,1.,2*repeats).astype(np.float32)
        torch.manual_seed(57);model=NeuralScorer(np.zeros(1),categorical_sizes=(3,3,3),hidden=12)
        with torch.no_grad():model.graph.readout[-1].weight.copy_(torch.linspace(-.2,.2,12)[None,:])
        model=model.to('cuda');batch=collate_graphs([graph],device='cuda')
        first_score=first_gradient=None
        for repetition in range(6):
            model.zero_grad(set_to_none=True)
            score=model(batch,torch.zeros((1,1),device='cuda',dtype=torch.float64),torch.zeros(1,device='cuda',dtype=torch.float64))
            score.sum().backward()
            gradient=torch.cat([p.grad.detach().flatten() for p in model.parameters() if p.grad is not None]).cpu()
            current=score.detach().cpu()
            if first_score is None:first_score=current.clone();first_gradient=gradient.clone()
            self.assertTrue(torch.equal(current,first_score),'CUDA graph scores changed on identical replay')
            self.assertTrue(torch.equal(gradient,first_gradient),'CUDA graph gradients changed on identical replay')

    def test_chunked_gradient_matches_full_candidate_softmax(self):
        x=torch.tensor([[1.,2.],[3.,-1.],[-2.,.4],[.2,-.3],[1.2,-2.]],dtype=torch.float64)
        full=torch.nn.Linear(2,1,bias=False).double();full.weight.data[:]=torch.tensor([[.3,-.7]])
        split=copy.deepcopy(full);offset=torch.tensor([.1,.5,.2,-.5,.3],dtype=torch.float64)
        expected=torch.nn.functional.cross_entropy((full(x).squeeze(1)+offset)[None,:],torch.tensor([4]))
        expected.backward()
        chunks=[(x[:2],offset[:2]),(x[2:4],offset[2:4]),(x[4:],offset[4:])]
        result=chunked_backward(lambda c:split(c[0]).squeeze(1)+c[1],chunks,4)
        torch.testing.assert_close(split.weight.grad,full.weight.grad,atol=1e-12,rtol=1e-12)
        self.assertAlmostEqual(result['loss'],float(expected.detach()),places=12)
        self.assertEqual(result['candidates'],5)

    def test_all_candidates_survive_oversized_chunk(self):
        a=fixture();big=copy.deepcopy(a);big['node_x']=np.zeros((21,6));big['incidence_node']=np.zeros(51,int)
        chunks=partition_candidates([a,big,a,None],max_nodes=10,max_incidences=20)
        self.assertEqual([i for a,b in chunks for i in range(a,b)],[0,1,2,3])
        self.assertIn((1,2),chunks)

    def test_unlinked_removes_edges_and_matches_blind_mask(self):
        graph=fixture();selections={m:[dict(selected=np.array([True,False,False,False]),selected_known=np.ones(4,bool))] for m in ('greedy','voracity','milp','unlinked')}
        selections['unlinked'][0]['selected']=np.array([False,True,False,False])
        selections['unlinked'][0]['selected_known']=np.array([False,True,False,True])
        graphs,selected=method_evidence([graph],selections,'unlinked')
        _,blind=method_evidence([graph],selections,'selection_blind')
        self.assertEqual(len(graphs[0]['factor_type']),0);self.assertEqual(len(graphs[0]['incidence_node']),0)
        np.testing.assert_array_equal(selected[0]['selected'],blind[0]['selected'])
        np.testing.assert_array_equal(selected[0]['selected_known'],blind[0]['selected_known'])
        self.assertFalse(selected[0]['selected'].any());self.assertFalse(selected[0]['selected_known'].any())
        self.assertEqual(len(graph['factor_type']),1)

    def test_selection_blind_erases_selection_knowledge(self):
        graph=fixture();s={m:[dict(selected=np.ones(4,bool),selected_known=np.ones(4,bool))] for m in ('greedy','voracity','milp','unlinked')}
        graphs,selections=method_evidence([graph],s,'selection_blind')
        self.assertEqual(len(graphs[0]['factor_type']),1)
        self.assertFalse(selections[0]['selected'].any());self.assertFalse(selections[0]['selected_known'].any())

    def test_training_validation_overlap_refused(self):
        with self.assertRaisesRegex(ValueError,'overlap'):validate_roles([0,1],[1,2],3)

    def test_graph_correction_promotes_planted_truth(self):
        model,batch=trained_fixture();scorer=NeuralScorer(np.zeros(38),categorical_sizes=(3,3,3),hidden=12)
        scorer.graph=model
        scores=scorer(batch,torch.zeros((2,38),dtype=torch.float64),torch.tensor([0.,1.],dtype=torch.float64))
        self.assertGreater(float((scores[0]-scores[1]).detach()),.4)

    def test_graph_zero_initialization_preserves_common_head(self):
        torch.manual_seed(17);coeff=np.arange(38,dtype=float)/100.
        scorer=NeuralScorer(coeff,categorical_sizes=(3,3,3),hidden=12)
        common=torch.arange(76,dtype=torch.float64).reshape(2,38)/100.
        offset=torch.tensor([2.,-1.],dtype=torch.float64)
        actual=scorer(collate_graphs([fixture(),fixture()]),common,offset)
        torch.testing.assert_close(actual,offset+common@torch.tensor(coeff),atol=0.,rtol=0.)

    def test_prepared_cache_reuses_collation(self):
        count=[0]
        def loader(q):
            count[0]+=1;return [fixture()],{m:[dict(selected=np.zeros(4,bool),selected_known=np.ones(4,bool))] for m in ('greedy','voracity','milp','unlinked')}
        cache=PreparedGraphCache(loader,max_bytes=1<<20)
        a=cache.get(0,'greedy',100,100);b=cache.get(0,'greedy',100,100)
        self.assertIs(a,b);self.assertEqual(count[0],1)

    def test_zero_graph_evaluation_avoids_loading_measurements(self):
        def forbidden(q):raise AssertionError('zero graph must not load graph bank')
        data=SimpleNamespace(starts=np.array([0,2]),groups=[dict(candidates=['a','b'],key='b')])
        scorer=NeuralScorer([1.],categorical_sizes=(3,3,3),hidden=12)
        result=evaluate(scorer,[0],data=data,baseline=np.array([1.,0.]),common=np.array([[0.],[2.]]),
                        cache=PreparedGraphCache(forbidden),config=NeuralConfig(device='cpu'))
        np.testing.assert_array_equal(result['scores'],[1.,2.]);self.assertEqual(result['mrr'],1.)

    def test_nonzero_graph_evaluation_keeps_relationship_ranking(self):
        graph_model,_=trained_fixture();scorer=NeuralScorer(np.zeros(38),categorical_sizes=(3,3,3),hidden=12);scorer.graph=graph_model
        graphs=[fixture(2),fixture(3)]
        def loader(q):return graphs,{m:[dict(selected=np.zeros(4,bool),selected_known=np.zeros(4,bool)) for g in graphs] for m in ('greedy','voracity','milp','unlinked')}
        data=SimpleNamespace(starts=np.array([0,2]),groups=[dict(candidates=['a','b'],key='a')])
        result=evaluate(scorer,[0],data=data,baseline=np.array([0.,1.]),common=np.zeros((2,38)),
                        cache=PreparedGraphCache(loader),config=NeuralConfig(device='cpu'))
        self.assertEqual(result['ranks'][0],1)
        self.assertGreater(result['scores'][0]-result['scores'][1],.4)

    def test_fit_refuses_fractional_query_identity(self):
        data=SimpleNamespace(starts=np.array([0,2]),groups=[dict(candidates=['a','b'],key='a')])
        with self.assertRaisesRegex(ValueError,'outside admitted layout'):
            fit([.5],[],data=data,baseline=np.zeros(2),common=np.zeros((2,1)),head_coefficients=[0.],
                categorical_sizes=(3,3,3),cache=None,config=NeuralConfig(device='cpu',epochs=0))

    def test_fit_tracks_later_parameter_gradients(self):
        graphs=[fixture(2),fixture(3)]
        def loader(q):return graphs,{m:[dict(selected=np.zeros(4,bool),selected_known=np.zeros(4,bool)) for g in graphs] for m in ('greedy','voracity','milp','unlinked')}
        data=SimpleNamespace(starts=np.array([0,2,4]),groups=[dict(candidates=['a','b'],key='a')]*2)
        result=fit([0,1],[],data=data,baseline=np.zeros(4),common=np.zeros((4,1)),head_coefficients=[0.],
                   categorical_sizes=(3,3,3),cache=loader,config=NeuralConfig(device='cpu',epochs=1,hidden=12))
        self.assertEqual(result['selected_epoch'],1);self.assertEqual(result['history'][0]['fitted_queries'],2)
        gradients=result['history'][0]
        self.assertEqual(gradients['first_graph_gradient']['node_encoder.0.weight'],0.)
        self.assertGreater(gradients['max_graph_gradient']['node_encoder.0.weight'],0.)


if __name__=='__main__':unittest.main()
