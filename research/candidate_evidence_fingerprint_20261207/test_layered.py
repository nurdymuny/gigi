import copy
import json
import sys
import unittest
from dataclasses import asdict, replace

sys.path.insert(0,'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
from casmi.fragment_score import Graph, Node, Problem
from layered import build_layered, tensor_view, comparability, dumps, loads, reconstruct_observations

METHODS=('greedy','voracity','milp','no_edges')


def observation(row='s0',energy=10.):
    graph=Graph((.4,.6),(Node('000:000007:2',0,0.,True),Node('001:000008:2',1,.1,False,('000:000007:2',))), 'synthetic-provenance')
    bare=replace(graph,nodes=tuple(replace(n,parents=()) for n in graph.nodes))
    results={}
    for method in METHODS:
        used=bare if method=='no_edges' else graph
        chosen=[n.id for n in used.nodes]
        results[method]=dict(assignment=chosen,score=Problem(used,.5,.5).score(chosen),graph_sha256=used.digest)
    return dict(spectrum_id=row,source_index=int(row[-1]),stratum=['[M+H]+','positive','instrument','source'],
                raw_energy=[energy],prepared_mz=[100.,80.],prepared_intensity=[4.,9.],
                graph=asdict(graph),results=results)


def specimen(rows=None):
    return build_layered(123, rows if rows is not None else [observation(),observation('s1',20.)],
                         provenance={'trace_sha256':'synthetic-fixture'})


class LayeredTests(unittest.TestCase):
    def test_original_relationship_and_separate_removed_variant_retained(self):
        obj=specimen()
        view=obj['observations'][0]
        original=view['graph_variants']['original']['graph']
        removed=view['graph_variants']['no_edges']['graph']
        self.assertEqual(original['nodes'][1]['parents'],['000:000007:2'])
        self.assertEqual(removed['nodes'][1]['parents'],[])
        self.assertNotEqual(view['graph_variants']['original']['sha256'],view['graph_variants']['no_edges']['sha256'])
        self.assertEqual(view['assignments']['greedy']['variant'],'original')
        self.assertEqual(view['assignments']['no_edges']['variant'],'no_edges')

    def test_all_methods_keep_same_observation_and_candidate_axes(self):
        obj=specimen()
        views=[tensor_view(obj,m) for m in METHODS]
        for view in views:
            self.assertEqual(view['candidate_id'],123)
            self.assertEqual(view['spectrum_ids'],['s0','s1'])
            self.assertEqual(view['tokens'],[[7,2],[8,2]])
            self.assertEqual(view['graph_available_mask'],[True,True])
            self.assertEqual(view['selected_mass']['shape'],[2,2])
            self.assertEqual(view['allowed_parent']['shape'],[2,2,2])

    def test_tensor_parent_relations_are_actual_relationships(self):
        obj=specimen()
        linked=tensor_view(obj,'voracity')
        bare=tensor_view(obj,'no_edges')
        self.assertEqual(linked['allowed_parent']['indices'],[[0,0,1],[1,0,1]])
        self.assertEqual(linked['selected_parent_mass']['values'],[.6,.6])
        self.assertEqual(bare['allowed_parent']['indices'],[])
        self.assertEqual(bare['selected_parent_mass']['indices'],[])
        self.assertEqual(linked['selected_mass'],bare['selected_mass'])

    def test_allowed_edge_is_not_a_selected_edge(self):
        row=observation()
        graph=Graph(tuple(row['graph']['weights']),tuple(Node(n['id'],n['peak'],n['rho'],n['root'],tuple(n['parents'])) for n in row['graph']['nodes']),row['graph']['provenance'])
        row['results']['greedy']['assignment']=['001:000008:2']
        row['results']['greedy']['score']=Problem(graph).score(['001:000008:2'])
        view=tensor_view(specimen([row]),'greedy')
        self.assertEqual(view['allowed_parent']['indices'],[[0,0,1]])
        self.assertEqual(view['selected_parent_mass']['indices'],[])

    def test_peak_exclusivity_and_unselected_alternative_retained(self):
        row=observation()
        row['graph']['nodes']=list(row['graph']['nodes'])+[dict(id='001:000009:2',peak=1,rho=.2,root=True,parents=[])]
        graph=Graph(tuple(row['graph']['weights']),tuple(Node(n['id'],n['peak'],n['rho'],n['root'],tuple(n['parents'])) for n in row['graph']['nodes']),row['graph']['provenance'])
        bare=replace(graph,nodes=tuple(replace(n,parents=()) for n in graph.nodes))
        for method in METHODS:
            used=bare if method=='no_edges' else graph
            row['results'][method]['graph_sha256']=used.digest
        obj=specimen([row])
        view=tensor_view(obj,'greedy')
        self.assertEqual(len(view['node_provenance']),3)
        self.assertFalse(view['node_provenance'][2]['selected'])
        row['results']['greedy']['assignment'].append('001:000009:2')
        with self.assertRaisesRegex(ValueError,'exclusivity'):
            specimen([row])

    def test_roundtrip_preserves_authoritative_layers_and_views(self):
        obj=specimen()
        restored=loads(dumps(obj))
        self.assertEqual(restored,obj)
        for method in METHODS:
            self.assertEqual(tensor_view(restored,method),tensor_view(obj,method))

    def test_supplied_graph_measurements_and_results_are_reconstructible(self):
        rows=[observation(),observation('s1',20.)]
        obj=specimen(rows)
        self.assertEqual(reconstruct_observations(obj),json.loads(json.dumps(rows)))

    def test_input_is_not_mutated_and_no_labels_are_needed(self):
        rows=[observation()]
        before=copy.deepcopy(rows)
        obj=specimen(rows)
        self.assertEqual(rows,before)
        self.assertNotIn('answer',obj)
        self.assertNotIn('rank',obj)

    def test_duplicate_fragment_tokens_do_not_erase_peak_nodes(self):
        row=observation()
        row['graph']['nodes'][1]['id']='001:000007:2'
        row['graph']['nodes'][1]['parents']=[]
        # Two distinct peaks can map to one token; retain both authoritative nodes.
        graph=Graph(tuple(row['graph']['weights']),tuple(Node(n['id'],n['peak'],n['rho'],n['root'],tuple(n['parents'])) for n in row['graph']['nodes']),row['graph']['provenance'])
        for method in METHODS:
            row['results'][method]=dict(assignment=[n.id for n in graph.nodes],score=Problem(graph).score([n.id for n in graph.nodes]),graph_sha256=graph.digest)
        obj=specimen([row]); view=tensor_view(obj,'greedy')
        self.assertEqual(len(obj['observations'][0]['graph_variants']['original']['graph']['nodes']),2)
        self.assertEqual(len(view['node_provenance']),2)
        self.assertEqual(view['tokens'],[[7,2]])
        self.assertEqual(view['selected_mass']['values'],[1.])

    def test_missing_observation_has_mask_not_known_zero(self):
        missing=observation('s1',20.)
        missing.update(graph=None,results=None,prepared_mz=None,prepared_intensity=None)
        obj=specimen([observation(),missing]); view=tensor_view(obj,'greedy')
        self.assertEqual(view['graph_available_mask'],[True,False])
        self.assertEqual(view['measurement_available_mask'],[True,False])
        self.assertEqual(view['selected_mass']['shape'],[2,2])
        self.assertEqual({x[0] for x in view['selected_mass']['indices']},{0})
        self.assertEqual(comparability(obj)['metadata_pairs'],[[0,1]])
        self.assertEqual(comparability(obj)['graph_pairs'],[])

    def test_measured_spectrum_with_missing_graph_keeps_measurement_mask(self):
        missing=observation('s1',20.)
        missing.update(graph=None,results=None)
        obj=specimen([observation(),missing]);view=tensor_view(obj,'greedy')
        self.assertEqual(view['measurement_available_mask'],[True,True])
        self.assertEqual(view['graph_available_mask'],[True,False])

    def test_invalid_peak_measurements_are_refused_even_without_graph(self):
        for mz,intensity in (([100.],None),([100.,80.],[4.]),([100.],[-1.])):
            row=observation();row.update(graph=None,results=None,prepared_mz=mz,prepared_intensity=intensity)
            with self.assertRaisesRegex(ValueError,'prepared peak'):
                specimen([row])

    def test_unknown_conditions_are_not_comparable(self):
        rows=[observation(),observation('s1',20.)]
        for row in rows: row['stratum'][-1]='unknown'
        obj=specimen(rows)
        self.assertEqual(comparability(obj)['metadata_pairs'],[])
        self.assertEqual(comparability(obj)['energy_pairs'],[])

    def test_energy_is_preserved_not_averaged(self):
        rows=[observation(),observation('s1',40.)]
        rows[0]['raw_energy']=[10.,30.]
        obj=specimen(rows)
        self.assertEqual(obj['observations'][0]['raw_energy'],[10.,30.])
        self.assertEqual(comparability(obj)['energy_pairs'],[])

    def test_edited_relationship_is_detected_by_integrity_check(self):
        obj=specimen()
        obj['observations'][0]['graph_variants']['original']['graph']['nodes'][1]['parents']=[]
        with self.assertRaisesRegex(ValueError,'integrity'):
            tensor_view(obj,'greedy')

    def test_edited_assignment_is_detected(self):
        obj=specimen()
        obj['observations'][0]['assignments']['greedy']['result']['assignment']=[]
        with self.assertRaisesRegex(ValueError,'integrity'):
            loads(json.dumps(obj))

    def test_missing_method_is_refused(self):
        row=observation(); row['results'].pop('milp')
        with self.assertRaisesRegex(ValueError,'all four'):
            specimen([row])

    def test_duplicate_observation_is_refused(self):
        with self.assertRaisesRegex(ValueError,'unique'):
            specimen([observation(),observation()])

    def test_unrecognized_fields_are_not_silently_discarded(self):
        row=observation(); row['graph']['unmodeled_field']='retain or refuse'
        with self.assertRaisesRegex(ValueError,'graph fields'):
            specimen([row])
        row=observation(); row['extra_measurement']=3.
        with self.assertRaisesRegex(ValueError,'observation fields'):
            specimen([row])

    def test_invalid_metadata_type_is_refused(self):
        row=observation(); row['stratum'][2]=float('inf')
        with self.assertRaisesRegex(ValueError,'metadata'):
            specimen([row])

    def test_conflicting_objective_metadata_is_refused(self):
        row=observation(); row['results']['greedy']['kappa']=.1
        with self.assertRaisesRegex(ValueError,'objective'):
            specimen([row])

    def test_source_index_and_ids_cannot_be_silently_coerced(self):
        for value in (1.5,True,-1):
            row=observation();row['source_index']=value
            with self.assertRaisesRegex(ValueError,'source index'):
                specimen([row])
        with self.assertRaisesRegex(ValueError,'candidate ID'):
            build_layered(True,[observation()],{'source':'synthetic'})
        row=observation();row['spectrum_id']=None
        with self.assertRaisesRegex(ValueError,'spectrum ID'):
            specimen([row])


if __name__=='__main__':
    unittest.main()
