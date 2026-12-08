"""Planted condition contracts; no research measurements loaded."""
import copy
import unittest
from types import SimpleNamespace
import numpy as np
from condition_views import validate_condition, plan_views, model_metadata, validate_binding, item

ADDUCTS={'[M+H]+':(1,1,1.,1),'[M-H]-':(1,1,-1.,-1),'[M+Na]+':(1,1,23.,1),'[M+2H]2+':(1,2,2.,1)}

def row(i=1,**kw):
    result=dict(row_id=i,adduct='[M+H]+',ionization_mode='positive',instrument_type=' QTOF ',ingest_lib='Library',
                collision_energy_ev=[20.],precursor_mz=100.,ms2_mzs=[20.,50.],ms2_normalized_intensities=[1.,.2])
    result.update(kw);return result

class ConditionTests(unittest.TestCase):
    def test_polarity_contradiction_refused(self):
        got=validate_condition(row(ionization_mode='negative'),ADDUCTS)
        self.assertFalse(got['valid']);self.assertIn('polarity_adduct_conflict',got['reasons'])
    def test_explicit_charge_contradiction_refused(self):
        got=validate_condition(row(charge=2),ADDUCTS)
        self.assertFalse(got['valid']);self.assertIn('charge_adduct_conflict',got['reasons'])
    def test_unknown_adduct_refused(self):
        self.assertFalse(validate_condition(row(adduct='mystery'),ADDUCTS)['valid'])
    def test_unknown_mode_refused(self):
        self.assertFalse(validate_condition(row(ionization_mode='unknown'),ADDUCTS)['valid'])
    def test_known_labels_canonicalized(self):
        c=validate_condition(row(),ADDUCTS)
        self.assertEqual(c['instrument'],'qtof');self.assertEqual(c['source'],'library')
    def test_same_conditions_merge(self):
        plan=plan_views([row(1),row(2,precursor_mz=100.0001)],ADDUCTS)
        self.assertEqual([v['row_ids'] for v in plan['merges']],[[1,2]])
    def test_cross_adduct_never_merges(self):
        plan=plan_views([row(1),row(2,adduct='[M+Na]+',precursor_mz=100.)],ADDUCTS)
        self.assertEqual(len(plan['merges']),0)
    def test_cross_energy_never_merges(self):
        self.assertEqual(len(plan_views([row(1),row(2,collision_energy_ev=[40.])],ADDUCTS)['merges']),0)
    def test_cross_instrument_never_merges(self):
        self.assertEqual(len(plan_views([row(1),row(2,instrument_type='orbitrap')],ADDUCTS)['merges']),0)
    def test_cross_source_never_merges(self):
        self.assertEqual(len(plan_views([row(1),row(2,ingest_lib='elsewhere')],ADDUCTS)['merges']),0)
    def test_unknown_conditions_not_equal(self):
        self.assertEqual(len(plan_views([row(1,instrument_type='unknown'),row(2,instrument_type='unknown')],ADDUCTS)['merges']),0)
    def test_mixed_energy_is_not_mean(self):
        c=validate_condition(row(collision_energy_ev=[10.,30.]),ADDUCTS)
        self.assertEqual(c['energy_state'],'mixed');self.assertIsNone(c['energy'])
        m=model_metadata(c);self.assertEqual(m['ce_known'],0.);self.assertEqual(m['ce'],0.)
        self.assertEqual(c['raw_energy'],[10.,30.])
    def test_missing_energy_kept_distinct_from_zero(self):
        a=validate_condition(row(collision_energy_ev=[]),ADDUCTS);b=validate_condition(row(collision_energy_ev=[0.]),ADDUCTS)
        self.assertEqual(model_metadata(a)['ce_known'],0.);self.assertEqual(model_metadata(b)['ce_known'],1.)
    def test_precursor_mismatch_splits_merge(self):
        self.assertEqual(len(plan_views([row(1),row(2,precursor_mz=101.)],ADDUCTS)['merges']),0)
    def test_invalid_row_preserves_query_and_reason(self):
        p=plan_views([row(1,ionization_mode='negative')],ADDUCTS)
        self.assertEqual(p['singles'],[]);self.assertEqual(p['merges'],[]);self.assertEqual(p['rejected'][0]['row_id'],1)
    def test_binding_detects_checkpoint_and_viewplan(self):
        expected={'schema':1,'checkpoint':'a','source':'b','plan':'c','outputs':{'z':'d','e':'e'}}
        self.assertTrue(validate_binding(copy.deepcopy(expected),expected))
        for key in ['checkpoint','source','plan']:
            altered=copy.deepcopy(expected);altered[key]='wrong'
            with self.assertRaisesRegex(ValueError,'binding'):validate_binding(altered,expected)
    def test_binding_detects_prediction_bytes(self):
        expected={'schema':1,'checkpoint':'a','source':'b','plan':'c','outputs':{'z':'d','e':'e'}}
        altered=copy.deepcopy(expected);altered['outputs']['z']='wrong'
        with self.assertRaisesRegex(ValueError,'binding'):validate_binding(altered,expected)
    def test_encoder_item_preserves_condition_fields(self):
        source=row();view=plan_views([source],ADDUCTS)['singles'][0]
        mods={'fpnet':SimpleNamespace(prep_peaks=lambda mz,it,prec:(np.array(mz),np.array(it))),
              'chem':SimpleNamespace(adduct_index=lambda adduct:4)}
        actual=item(view,{1:source},mods)
        self.assertEqual(actual.get('ce'),20.);self.assertEqual(actual.get('ce_known'),1.)
        self.assertEqual(actual.get('mode'),1.);self.assertEqual(actual.get('adduct_ix'),4)

if __name__=='__main__':unittest.main()
