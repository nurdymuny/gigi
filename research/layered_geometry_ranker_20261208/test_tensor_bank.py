"""Planted full-tensor boundary tests; no real data or labels."""
import unittest
import numpy as np
import tensor_bank as bank


def observations():
    g={'weights':[.4,.6],'nodes':[
        {'id':'000:000000:2','peak':0,'rho':.1,'root':True,'parents':[]},
        {'id':'001:000001:2','peak':1,'rho':-.2,'root':False,'parents':['000:000000:2']},
        {'id':'001:000002:2','peak':1,'rho':.3,'root':False,'parents':[]}], 'provenance':'planted'}
    return [dict(graph=g,stratum=['[M+H]+','positive','instrument','source'],raw_energy=e,
                 prepared_mz=[100.,80.],prepared_intensity=[.16,.36],precursor_mz=120.)
            for e in ([20.],[20.,40.])]


class TensorTests(unittest.TestCase):
    def test_keeps_every_alternative_peak_layer_and_energy(self):
        value=bank.tensorize(observations(),bank.vocabulary(observations()))
        self.assertEqual(value['node_x'].shape,(6,6))
        self.assertEqual(value['peak_x'].shape,(4,3))
        self.assertEqual(value['layer_x'].shape,(2,6))
        np.testing.assert_allclose(value['layer_energy_values'],[.2,.2,.4])
        np.testing.assert_array_equal(value['layer_x'][:,1],[1,0])
        np.testing.assert_array_equal(value['layer_x'][:,5],[0,1])
        self.assertGreater(np.sum(value['factor_type']==0),0)
        self.assertGreater(np.sum(value['factor_type']==1),0)
        self.assertEqual(np.sum(value['factor_type']==2),0)

    def test_signed_residual_and_mass_preserved(self):
        value=bank.tensorize(observations(),bank.vocabulary(observations()))
        np.testing.assert_allclose(value['node_x'][:3,1],[.1,-.2,.3])
        np.testing.assert_allclose(value['node_x'][:3,3],[.1,.08,.08])
        np.testing.assert_allclose(value['node_x'][:3,4],[.02,.04,.04])

    def test_energy_factor_uses_actual_gap(self):
        source=observations();source[1]['raw_energy']=[50.]
        value=bank.tensorize(source,bank.vocabulary(source))
        self.assertGreater(np.sum(value['factor_type']==2),0)
        np.testing.assert_allclose(value['factor_x'][value['factor_type']==2,1],.3)

    def test_unknown_condition_never_connects_layers(self):
        source=observations()
        for layer in source:layer['stratum'][2]='unknown'
        value=bank.tensorize(source,bank.vocabulary(source))
        self.assertFalse(np.any(value['factor_type']!=0))

    def test_unknown_selection_is_not_observed_false(self):
        value=bank.tensorize(observations(),bank.vocabulary(observations()))
        self.assertFalse(value['selected_known'].any())
        self.assertFalse(value['selected'].any())

    def test_pack_unpack_is_exact_and_does_not_drop_empty_candidates(self):
        a=bank.tensorize(observations(),bank.vocabulary(observations()))
        source=observations();source[0]['raw_energy']=[30.];source[1]['raw_energy']=[80.]
        b=bank.tensorize(source,bank.vocabulary(source))
        values=[a,bank.empty_graph(),b]
        packed=bank.pack_graphs(values)
        for i,want in enumerate(values):
            got=bank.unpack_graph(packed,i)
            for key in want:np.testing.assert_array_equal(got[key],want[key],err_msg=key)

    def test_invalid_energy_refuses_instead_of_becoming_missing(self):
        source=observations();source[0]['raw_energy']=[20.,float('nan')]
        with self.assertRaisesRegex(ValueError,'Invalid recorded energy'):
            bank.tensorize(source,bank.vocabulary(source))

    def test_stale_supplied_geometry_is_refused(self):
        source=observations();stale=bank.JOINT.build(source);source[1]['raw_energy']=[50.]
        with self.assertRaisesRegex(ValueError,'Supplied geometry'):
            bank.tensorize(source,bank.vocabulary(source),stale)

    def test_hydrogen_shift_and_double_precision_are_retained(self):
        source=observations();source[0]['graph']['nodes'][2]['id']='001:000002:4'
        graph=bank.tensorize(source,bank.vocabulary(source))
        self.assertEqual(graph['node_h_shift'][2],2)
        self.assertEqual(graph['node_x'].dtype,np.float64)

    def test_unadmitted_identity_and_candidate_count_refused(self):
        authorized=[dict(key='opened',candidates=['a','b'])]
        with self.assertRaisesRegex(ValueError,'Unadmitted query'):
            bank.validate_bank_manifest(dict(query_keys=['sealed'],candidate_counts=[2]),authorized)
        with self.assertRaisesRegex(ValueError,'Candidate universe'):
            bank.validate_bank_manifest(dict(query_keys=['opened'],candidate_counts=[1]),authorized)


if __name__=='__main__':unittest.main()
