from types import SimpleNamespace
import hashlib
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np

import joint
from audit_joint import ledger
from test_joint import pair_fixture


def native(problem,score=1.,bound=1.,x=None,status=0):
    if x is None:
        x=np.zeros(len(problem.node_ids)+len(problem.factors));x[[1,3]]=1.
    return SimpleNamespace(x=x,fun=-joint.SCALE*score,mip_dual_bound=-joint.SCALE*bound,
                           status=status,message='planted native certificate',mip_node_count=1,mip_gap=0.)


class NumericalRefusalTests(unittest.TestCase):
    def check_refusal(self,result,reason):
        self.assertFalse(result['certified'])
        self.assertEqual(result['status'],'numerical_refusal')
        self.assertEqual(result['reason'],reason)
        p=pair_fixture()
        self.assertEqual(result['assignment'],[1,3])
        self.assertAlmostEqual(result['score'],p.score(result['assignment']))
        self.assertGreaterEqual(result['bound'],joint.exhaustive(p)['score'])
        self.assertAlmostEqual(result['gap'],result['bound']-result['score'])
        self.assertIn('raw_diagnostics',result)

    def test_false_native_bound_returns_explicit_refusal(self):
        p=pair_fixture()
        with patch('joint.milp',return_value=native(p,bound=.8)):
            result=joint._milp_component(p,2.,100000)
        self.check_refusal(result,'bound_below_feasible_score')

    def test_objective_mismatch_returns_explicit_refusal(self):
        p=pair_fixture()
        with patch('joint.milp',return_value=native(p,score=.8,bound=1.)):
            result=joint._milp_component(p,2.,100000)
        self.check_refusal(result,'objective_ledger_mismatch')

    def test_fractional_incumbent_returns_explicit_refusal(self):
        p=pair_fixture();x=np.zeros(5);x[0]=.4;x[3]=1.
        with patch('joint.milp',return_value=native(p,score=.5,bound=1.5,x=x)):
            result=joint._milp_component(p,2.,100000)
        self.check_refusal(result,'fractional_incumbent')

    def test_infeasible_peak_choice_returns_explicit_refusal(self):
        p=pair_fixture();x=np.zeros(5);x[0]=x[1]=1.
        with patch('joint.milp',return_value=native(p,x=x)):
            result=joint._milp_component(p,2.,100000)
        self.check_refusal(result,'invalid_primal_exclusivity')

    def test_nonfinite_primal_returns_explicit_refusal(self):
        p=pair_fixture();x=np.zeros(5);x[0]=float('nan')
        with patch('joint.milp',return_value=native(p,x=x)):
            result=joint._milp_component(p,2.,100000)
        self.check_refusal(result,'invalid_primal_values')

    def test_missing_optimal_incumbent_is_refused(self):
        p=pair_fixture();raw=native(p);raw.x=None
        with patch('joint.milp',return_value=raw):result=joint._milp_component(p,2.,100000)
        self.check_refusal(result,'missing_optimal_incumbent')

    def test_global_candidate_propagates_refusal(self):
        p=pair_fixture()
        with patch('joint.milp',return_value=native(p,bound=.8)):result=joint.certify(p)
        self.assertFalse(result['certified']);self.assertEqual(result['status'],'numerical_refusal')
        self.assertTrue(result['numerical_refusal'])
        self.assertEqual(result['component_receipts'][0]['reason'],'bound_below_feasible_score')

    def test_timeout_is_unresolved_without_false_numerical_claim(self):
        p=pair_fixture();raw=native(p,status=1);raw.x=None;raw.fun=None;raw.mip_dual_bound=None
        with patch('joint.milp',return_value=raw):result=joint._milp_component(p,2.,100000)
        self.assertFalse(result['certified']);self.assertEqual(result['status'],1)

    def test_infeasible_and_unbounded_native_claims_are_impossible(self):
        p=pair_fixture()
        for status in (2,3):
            raw=native(p,status=status);raw.x=None;raw.fun=None;raw.mip_dual_bound=None
            with self.subTest(status=status),patch('joint.milp',return_value=raw):
                result=joint._milp_component(p,2.,100000)
            self.check_refusal(result,'impossible_native_status')

    def test_native_error_is_a_refusal(self):
        p=pair_fixture();raw=native(p,status=4);raw.x=None;raw.fun=None;raw.mip_dual_bound=None
        with patch('joint.milp',return_value=raw):result=joint._milp_component(p,2.,100000)
        self.check_refusal(result,'native_solver_failure')

    def test_generic_coding_error_is_not_swallowed(self):
        with patch('joint.milp',side_effect=ValueError('planted coding error')):
            with self.assertRaisesRegex(ValueError,'planted coding error'):joint._milp_component(pair_fixture(),2.,100000)

    def test_real_archived_invalid_certificate_is_refused(self):
        root=Path(os.environ.get('JOINT_NUMERICAL_REFUSAL_INCIDENT_DIR',
            'C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_joint_ranking_20261207/local-work/certification-incident-34-1'))
        path=root/'case.json'
        self.assertTrue(path.exists(),'Re-extract using extract_certificate_fixture.py --manifest numerical-refusal-fixture-manifest.json --output local-work/certification-incident-34-1/case.json')
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),'fa8c904d74ddedc35cafd129140bb63a219f7d6db8daec84a4b34d455758cff5')
        rows=json.loads(path.read_text(encoding='utf-8'))['observations']
        result=joint.certify(joint.build(rows),time_limit=2.,node_limit=100000)
        self.assertFalse(result['certified']);self.assertEqual(result['status'],'numerical_refusal')
        failures=[r for r in result['component_receipts'] if r.get('reason')=='bound_below_feasible_score']
        self.assertEqual(len(failures),1)
        bad=failures[0]
        self.assertGreater(bad['raw_diagnostics']['canonical_score'],bad['raw_diagnostics']['claimed_bound']+1e-8)
        self.assertGreaterEqual(bad['bound'],bad['score'])
        checked=ledger([r['graph'] for r in rows],[r['stratum'] for r in rows],[r['raw_energy'] for r in rows],result['assignment'])
        self.assertAlmostEqual(checked['score'],result['score'],places=12)


if __name__=='__main__':unittest.main()
