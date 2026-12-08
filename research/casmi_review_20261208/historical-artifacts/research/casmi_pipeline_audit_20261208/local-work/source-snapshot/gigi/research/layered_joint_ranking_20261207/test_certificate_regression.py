"""Re-extractable private incident fixture; no competition data in tracked code."""
import hashlib
import json
import os
from pathlib import Path
import unittest

import joint
from audit_joint import ledger

INCIDENT=Path(os.environ.get('JOINT_CERTIFICATE_INCIDENT_DIR',
    'C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_joint_ranking_20261207/local-work/certification-incident'))
CASE_SHA='8780f90dfd8519d698ee7a557e1a05fcd2640d33c5332897f4bd4f415e028d10'


class CertificateRegression(unittest.TestCase):
    def test_known_feasible_assignment_cannot_exceed_certificate(self):
        path=INCIDENT/'case.json'
        self.assertTrue(path.exists(),'Run extract_certificate_fixture.py; never substitute a different fixture.')
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),CASE_SHA)
        case=json.loads(path.read_text(encoding='utf-8'))
        saved=json.loads((Path(__file__).resolve().parent/'certificate-fixture-manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(saved['case_sha256'],CASE_SHA)
        observations=case['observations'];witness=saved['known_feasible_assignment']
        independent=ledger([r['graph'] for r in observations],[r['stratum'] for r in observations],
                           [r['raw_energy'] for r in observations],witness)
        self.assertAlmostEqual(independent['score'],1.052928951287365,places=12)
        problem=joint.build(observations);result=joint.certify(problem,time_limit=2.,node_limit=100000)
        self.assertTrue(result['certified'])
        self.assertGreaterEqual(result['bound']+1e-8,independent['score'])
        self.assertGreaterEqual(result['score']+1e-8,independent['score'])
        self.assertLessEqual(result['gap'],1e-8)


if __name__=='__main__':unittest.main()
