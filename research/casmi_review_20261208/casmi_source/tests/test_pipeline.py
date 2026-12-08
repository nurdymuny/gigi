"""End-to-end planted ranking test; kept separate from real-data results."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
import numpy as np


class PipelineTest(unittest.TestCase):
    def test_native_ranking_and_frozen_replay(self):
        root = Path(__file__).resolve().parents[1]
        engine = Path(os.environ.get('LOCALAPPDATA', '')) / 'DavisGeometric/gigi-voracity-runtime/target/release/gigi-stream.exe'
        if not engine.exists():
            self.skipTest('live GIGI integration requires the pinned local binary')
        spec = importlib.util.spec_from_file_location('ranking_pilot_test', root / 'scripts/run_ranking_pilot.py')
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory(prefix='casmi-pipeline-test-') as temp:
            path = Path(temp)
            module.DATA = path / 'data'; module.DATA.mkdir()
            module.EVIDENCE = path / 'evidence'
            module.INPUT_REPORT = path / 'inputs.json'
            rng = np.random.default_rng(628431)
            groups, features = [], {}
            for i in range(32):
                role = 'train' if i < 16 else 'validation' if i < 24 else 'test'
                key = f'query-{i}'
                candidates = [key] + [f'negative-{i}-{j}' for j in range(8)]
                x = rng.normal(size=(9, 32)); x[:, 0] = 0.; x[0, 0] = 1.
                features[f'x_{i}'] = x; features[f'base_{i}'] = x[:, :8]
                groups.append(dict(key=key, candidates=candidates, role=role, spectra=1))
            np.savez(module.DATA / 'features.npz', **features)
            (module.DATA / 'groups.json').write_text(json.dumps(groups))
            module.INPUT_REPORT.write_text(json.dumps({field: module.sha(module.DATA / file)
                   for file, field in [('groups.json', 'groups_sha256'), ('features.npz', 'features_sha256')]}))
            with contextlib.redirect_stdout(io.StringIO()):
                module.main()
            result = json.loads((module.EVIDENCE / 'results.json').read_text())
            frozen = json.loads((module.EVIDENCE / 'selection-before-test.json').read_text())
            self.assertEqual(frozen['training_molecules'], 16)
            self.assertEqual(frozen['training_pairs'], 128)
            self.assertEqual(result['test_molecules'], 8)
            self.assertEqual(result['test']['v2']['mrr25'], 1.)
            self.assertEqual(result['candidate_recall'], 1.)
            self.assertTrue(frozen['fit_report']['v2']['reference_parity'])
            saved = (module.EVIDENCE / 'results.json').read_bytes()
            with contextlib.redirect_stdout(io.StringIO()):
                module.main(verify=True)
            self.assertEqual((module.EVIDENCE / 'results.json').read_bytes(), saved)
            with self.assertRaisesRegex(ValueError, 'already scored'):
                module.main()
            original_paths = (module.DATA, module.EVIDENCE, module.INPUT_REPORT)
            module.DATA = path / 'perturbed-data'; module.DATA.mkdir()
            module.EVIDENCE = path / 'perturbed-evidence'
            module.INPUT_REPORT = path / 'perturbed-inputs.json'
            changed = {k: v.copy() for k, v in features.items()}
            for i in range(24, 32):
                changed[f'x_{i}'] *= 1000.
                changed[f'base_{i}'] *= 1000.
            np.savez(module.DATA / 'features.npz', **changed)
            (module.DATA / 'groups.json').write_text(json.dumps(groups))
            module.INPUT_REPORT.write_text(json.dumps({field: module.sha(module.DATA / file)
                   for file, field in [('groups.json', 'groups_sha256'), ('features.npz', 'features_sha256')]}))
            with contextlib.redirect_stdout(io.StringIO()):
                module.main()
            altered = json.loads((module.EVIDENCE / 'selection-before-test.json').read_text())
            self.assertEqual(altered['scales'], frozen['scales'], 'test features changed training normalization')
            self.assertEqual(altered['validation'], frozen['validation'], 'test features changed validation selection')
            self.assertEqual(altered['fit_report']['v2']['result']['coefficients'],
                             frozen['fit_report']['v2']['result']['coefficients'])
            module.DATA, module.EVIDENCE, module.INPUT_REPORT = original_paths
            (module.DATA / 'groups.json').write_text('[]')
            with self.assertRaisesRegex(ValueError, 'checksum'):
                module.main(verify=True)


if __name__ == '__main__':
    unittest.main()
