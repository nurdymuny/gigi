"""Planted contracts for a full ragged layered factor-graph ranker."""
import copy
import unittest
import numpy as np
import torch
torch.set_num_threads(2)
from layered_model import collate_graphs, LayeredRanker, validate_graph, validate_category_bounds


def fixture(child=2):
    return dict(node_x=np.array([[.25,.1,1.,.5,.2,1.],[.25,.9,1.,.4,.3,1.],
                                 [.25,.2,0.,.3,.4,1.],[.25,.8,0.,.2,.5,1.]],np.float32),
        node_peak=np.arange(4),node_layer=np.zeros(4,int),
        peak_x=np.array([[.25,.5,1.],[.25,.4,1.],[.25,.3,1.],[.25,.2,1.]],np.float32),
        peak_layer=np.zeros(4,int),layer_x=np.array([[.4,1.,1.,1.,1.,0.]],np.float32),
        layer_categorical=np.array([[1,1,1]]),layer_energy_values=np.array([.4],np.float32),
        layer_energy_index=np.array([0]),factor_type=np.array([0]),
        factor_x=np.array([[.125,0.,0.]],np.float32),incidence_factor=np.array([0,0]),
        incidence_node=np.array([child,0]),incidence_side=np.array([0,1]),
        incidence_weight=np.ones(2,np.float32))


def without_relations(graph):
    g=copy.deepcopy(graph)
    for name in ('factor_type','incidence_factor','incidence_node','incidence_side'):
        g[name]=np.zeros(0,int)
    g['factor_x']=np.empty((0,3),np.float32);g['incidence_weight']=np.zeros(0,np.float32)
    return g


def permuted(graph):
    g=copy.deepcopy(graph);order=np.array([3,1,0,2]);inverse=np.argsort(order)
    g['node_x']=g['node_x'][order];g['node_peak']=g['node_peak'][order];g['node_layer']=g['node_layer'][order]
    g['incidence_node']=inverse[g['incidence_node']]
    return g


def trained_fixture():
    torch.manual_seed(57)
    model=LayeredRanker(hidden=12,layers=2,categorical_sizes=(3,3,3))
    batch=collate_graphs([fixture(2),fixture(3)])
    optimizer=torch.optim.Adam(model.parameters(),lr=.003)
    for _ in range(100):
        optimizer.zero_grad();score=model(batch)
        loss=torch.nn.functional.softplus(1.-(score[0]-score[1]))
        loss.backward();optimizer.step()
    model.eval();return model,batch


class LayeredModelTests(unittest.TestCase):
    def model(self):
        torch.manual_seed(57)
        return LayeredRanker(hidden=12,layers=2,categorical_sizes=(3,3,3)).eval()

    def test_all_alternatives_peaks_layers_factors_retained(self):
        graph=fixture();batch=collate_graphs([graph,graph])
        self.assertEqual(batch.node_x.shape,(8,6));self.assertEqual(batch.peak_x.shape,(8,3))
        self.assertEqual(batch.layer_x.shape,(2,6));self.assertEqual(batch.factor_x.shape,(2,3))
        self.assertEqual(batch.incidence_node.numel(),4)

    def test_same_marginals_different_relationships_change_ranking(self):
        model,batch=trained_fixture();score=model(batch)
        self.assertGreater(float(score[0]-score[1]),.4)
        erased=model(collate_graphs([without_relations(fixture(2)),without_relations(fixture(3))]))
        self.assertLess(float(abs(erased[0]-erased[1])),1e-7)

    def test_node_relabel_invariance(self):
        model=self.model();score=model(collate_graphs([fixture(),permuted(fixture())]))
        torch.testing.assert_close(score[0],score[1],atol=1e-7,rtol=1e-6)

    def test_identity_factor_side_swap_invariance(self):
        a=fixture(3);a['factor_type'][:]=1;a['incidence_weight']=np.array([.2,1.],np.float32)
        b=copy.deepcopy(a);b['incidence_side']=1-b['incidence_side']
        score=self.model()(collate_graphs([a,b]))
        torch.testing.assert_close(score[0],score[1],atol=1e-7,rtol=1e-6)

    def test_raw_energy_multisets_survive_equal_mean(self):
        a=fixture();a['layer_x'][0]=[0.,0.,1.,1.,1.,1.]
        a['layer_energy_values']=np.array([.1,.9],np.float32);a['layer_energy_index']=np.array([0,0])
        b=copy.deepcopy(a);b['layer_energy_values']=np.array([.3,.7],np.float32)
        score=self.model()(collate_graphs([a,b]))
        self.assertGreater(float(abs(score[0]-score[1])),1e-7)

    def test_continuous_energy_gap_is_used(self):
        a=fixture();a['factor_type'][:]=2;a['factor_x'][0,1:]=[.1,1.]
        b=copy.deepcopy(a);b['factor_x'][0,1]=.9
        score=self.model()(collate_graphs([a,b]));self.assertGreater(float(abs(score[0]-score[1])),1e-7)

    def test_condition_categories_reach_score(self):
        a=fixture();b=copy.deepcopy(a);b['layer_categorical'][0,0]=2
        score=self.model()(collate_graphs([a,b]));self.assertGreater(float(abs(score[0]-score[1])),1e-7)

    def test_selection_unknown_is_not_known_false(self):
        graph=fixture();known=dict(selected=np.zeros(4,bool),selected_known=np.ones(4,bool))
        score=self.model()(collate_graphs([graph,graph],selections=[None,known]))
        self.assertGreater(float(abs(score[0]-score[1])),1e-7)

    def test_unknown_selected_true_refused(self):
        with self.assertRaisesRegex(ValueError,'unknown'):
            collate_graphs([fixture()],selections=[dict(selected=np.ones(4,bool),selected_known=np.zeros(4,bool))])

    def test_invalid_peak_reference_refused(self):
        graph=fixture();graph['node_peak'][0]=999
        with self.assertRaisesRegex(ValueError,'node_peak'):validate_graph(graph)

    def test_empty_candidate_exact_zero_correction(self):
        score=self.model()(collate_graphs([None,fixture(),None]))
        self.assertEqual(float(score[0]),0.);self.assertEqual(float(score[2]),0.)

    def test_metric_is_positive_definite_and_learned(self):
        model=self.model();metric=model.metric_matrix()
        self.assertGreater(float(torch.linalg.eigvalsh(metric).min()),0.)
        score=model(collate_graphs([fixture()]));score.sum().backward()
        self.assertIsNotNone(model.metric_raw.grad)
        self.assertGreater(float(model.metric_raw.grad.abs().sum()),1e-10)

    def test_unselected_alternative_can_change_prediction(self):
        a=fixture();b=copy.deepcopy(a);b['node_x'][3,1]=-.6
        selection=dict(selected=np.array([True,False,False,False]),selected_known=np.ones(4,bool))
        score=self.model()(collate_graphs([a,b],selections=[selection,selection]))
        self.assertGreater(float(abs(score[0]-score[1])),1e-7)

    def test_batching_does_not_mix_candidates(self):
        model=self.model();a=fixture(2);b=fixture(3)
        single=torch.cat([model(collate_graphs([a])),model(collate_graphs([b]))])
        combined=model(collate_graphs([a,b]));torch.testing.assert_close(combined,single,atol=1e-7,rtol=1e-6)

    def test_hydrogen_shift_is_not_discarded(self):
        a=fixture();a['node_h_shift']=np.zeros(4,np.int64)
        b=copy.deepcopy(a);b['node_h_shift'][0]=1
        score=self.model()(collate_graphs([a,b]));self.assertGreater(float(abs(score[0]-score[1])),1e-7)

    def test_cached_category_bounds_refuse_out_of_vocabulary(self):
        a=fixture();a['layer_categorical'][0,0]=999
        batch=collate_graphs([a])
        with self.assertRaisesRegex(ValueError,'vocabulary'):validate_category_bounds(batch,(3,3,3))


if __name__=='__main__':unittest.main()
