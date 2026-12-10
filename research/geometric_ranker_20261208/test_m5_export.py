"""Exercise the runner's actual export calls against the frozen B0 CSV writer.

Set CASMI_BASELINE_PACKAGE to the hash-verified payload extracted from the
submitted B0 notebook. Only expensive inference is mocked; the CSV writer is real.
The synthetic identity function is not a chemistry-parity claim.
"""
import csv
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from contextlib import ExitStack

import numpy as np


class ExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        package = os.environ.get('CASMI_BASELINE_PACKAGE')
        if not package or not (Path(package)/'submission_contract.py').is_file():
            raise RuntimeError('CASMI_BASELINE_PACKAGE must name the verified B0 notebook payload')
        sys.path.insert(0, package)

    def run_fixture(self, destination, identity=lambda s:s, scores=None, gn_params=None):
        import pandas as pd
        import runtime_assets as A
        import inference_adapter as I
        import baseline_head as B
        import run_baseline as R
        import m5_submission as M
        import run_m5
        pool=pd.DataFrame({'smiles':['CCO','CCN'],'mass':[46.,45.],'formula':['C2H6O','C2H7N']})
        frame=pd.DataFrame({'molecule_id':['example']})
        group=SimpleNamespace(molecule_id='example',rows=[])
        evidence=SimpleNamespace(pids=[0,1],identities=['alcohol','amine'],base8=np.zeros((2,8)),baseline=np.zeros(2))
        encoder=SimpleNamespace(nbits=2,infer=lambda items:(np.zeros((1,2)),np.zeros((1,2))))
        manifest={'assets':{'checkpoint':{'sha256':'unused'}},'encoder':{'batch_size':1}}
        paths={k:destination/k for k in ['checkpoint','pool_meta','pool_fp','pool_frag_mass','pool_frag_off','code_chem']}
        with ExitStack() as stack:
            for obj,name,value in [(A,'load_manifest',manifest),(A,'verify_assets',paths),(A,'import_helpers',[None]*4),
                (B,'load_package',{}),(B,'score_ensemble',np.array([.9,.1])),
                (I,'FPNetEncoder',encoder),(I,'CandidateAssets',object()),
                (I,'prepare_views',SimpleNamespace(groups=[group],items=[])),(I,'build_evidence',evidence),
                (pd,'read_parquet',pool),(np,'load',np.zeros(2)),(R,'read_measurements',frame),
                (M,'setup',None),(M,'spectra_for',[])]:
                stack.enter_context(patch.object(obj,name,return_value=value))
            stack.enter_context(patch.object(I,'canonical_identity',side_effect=identity))
            scorer=stack.enter_context(patch.object(M,'score_all',return_value={
                'example':(np.array([[0.,.8],[0.,.1]]) if scores is None else scores,np.ones((2,2)))}))
            receipt=run_m5.run('input','manifest','hash','head','hash',{},destination,destination,
                               'gn' if gn_params is not None else 'm5', gn_params=gn_params)
            scorer.assert_called_once()
            return receipt

    def test_all_variants_export_through_real_contract(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            receipt=self.run_fixture(p)
            self.assertEqual(receipt['molecules'],1)
            self.assertEqual((p/'submission.csv').read_bytes(),(p/'submission-m5.csv').read_bytes())
            for variant, expected in [('b0','CCO;CCN'),('m5','CCN;CCO'),('fuse','CCO;CCN')]:
                with (p/f'submission-{variant}.csv').open(newline='') as f:
                    rows=list(csv.DictReader(f))
                self.assertEqual(rows,[{'molecule_id':'example','smiles':expected}])
                self.assertEqual((p/'audit'/variant/'submission.csv').read_bytes(),(p/f'submission-{variant}.csv').read_bytes())
            with np.load(p/'m5-score-audit.npz', allow_pickle=False) as z:
                np.testing.assert_array_equal(z['pids'], [0, 1])
                np.testing.assert_array_equal(z['offsets'], [0, 2])
                np.testing.assert_array_equal(z['distances'], [[0., .8], [0., .1]])

    def test_export_is_invariant_to_ulp_perturbations(self):
        with tempfile.TemporaryDirectory() as td:
            outputs = []
            for i, distances in enumerate(([1., np.nextafter(1., 0.)], [np.nextafter(1., 0.), 1.])):
                p = Path(td)/str(i)
                p.mkdir()
                self.run_fixture(p, scores=np.column_stack((np.zeros(2), distances)))
                outputs.append([(p/f'submission-{v}.csv').read_bytes() for v in ('b0', 'm5', 'fuse')])
            self.assertEqual(outputs[0], outputs[1])

    def test_invalid_guesses_do_not_publish_submission(self):
        from submission_contract import ContractError
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            with self.assertRaisesRegex(ContractError,'duplicate canonical guess'):
                self.run_fixture(p,identity=lambda s:'same')
            self.assertFalse((p/'submission.csv').exists())

    def test_gn_endpoints_export_exact_component_csv(self):
        import gn_fusion as GF
        with tempfile.TemporaryDirectory() as td:
            for w, component in ((0., 'b0'), (1., 'm5')):
                p = Path(td)/str(w); p.mkdir()
                params = dict(policy=GF.POLICY, T_G=.001, T_N=1., w_G=w)
                self.run_fixture(p, scores=np.array([[0., 1.+4.9e-13], [0., 1.]]), gn_params=params)
                self.assertEqual((p/'submission.csv').read_bytes(), (p/f'submission-{component}.csv').read_bytes())
                with (p/'submission.csv').open(newline='') as f:
                    self.assertEqual(list(csv.DictReader(f)), [{'molecule_id':'example', 'smiles':'CCO;CCN'}])

    def test_gn_invalid_temperature_does_not_publish(self):
        import gn_fusion as GF
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            with self.assertRaises(ValueError):
                self.run_fixture(p, gn_params=dict(policy=GF.POLICY, T_G=np.inf, T_N=1., w_G=.5))
            self.assertFalse((p/'submission.csv').exists())

    def test_gn_old_policy_does_not_publish(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            with self.assertRaisesRegex(AssertionError, 'frozen G\\+N parameters required'):
                self.run_fixture(p, gn_params=dict(policy='gn-logmix-decimal10-b0-canonical-v1', T_G=.02, T_N=1., w_G=.5))
            self.assertFalse((p/'submission.csv').exists())


if __name__=='__main__': unittest.main()
