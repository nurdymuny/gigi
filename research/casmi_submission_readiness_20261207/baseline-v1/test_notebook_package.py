import ast
import hashlib
import json
import shutil
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import build_notebook


class NotebookPackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(__file__).resolve().parent
        temporary = tempfile.TemporaryDirectory(prefix='casmi-notebook-test-')
        cls.addClassCleanup(temporary.cleanup)
        cls.root = Path(temporary.name) / 'package'
        (cls.root / 'assets').mkdir(parents=True)
        for name in build_notebook.CODE_FILES + ['asset-manifest.json', 'head-assets.json', 'UPSTREAM_CODE_LICENSE.txt',
                                                'assets/baseline_heads.json']:
            shutil.copyfile(source / name, cls.root / name)
        shutil.copyfile(source.parent / 'submission_contract.py', cls.root.parent / 'submission_contract.py')
        with patch.object(build_notebook, 'ROOT', cls.root):
            build_notebook.build()
        cls.notebook = json.loads((cls.root / 'notebook/voracity-casmi-spectrum-relationships.ipynb').read_text())

    def test_embedded_bytes_preserve_exact_file_hashes(self):
        tree = ast.parse(''.join(self.notebook['cells'][1]['source']))
        assignments = {node.targets[0].id: node.value for node in tree.body
                       if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)}
        files = json.loads(ast.literal_eval(assignments['FILES'].args[0]))
        hashes = ast.literal_eval(assignments['EXPECTED'])
        self.assertEqual(set(files), set(build_notebook.CODE_FILES) |
                         {'submission_contract.py', 'asset-manifest.json', 'baseline_heads.json', 'UPSTREAM_CODE_LICENSE.txt'})
        for name, content in files.items():
            expected_path = (self.root.parent / name if name == 'submission_contract.py' else
                             self.root / 'assets' / name if name == 'baseline_heads.json' else self.root / name)
            self.assertEqual(content.encode('utf-8'), expected_path.read_bytes(), name)
            self.assertEqual(hashlib.sha256(content.encode('utf-8')).hexdigest(), hashes[name])

    def test_private_offline_mounts_and_unexecuted_cells(self):
        metadata = json.loads((self.root / 'notebook/kernel-metadata.json').read_text())
        self.assertIs(metadata['is_private'], True)
        self.assertIs(metadata['enable_internet'], False)
        self.assertEqual(set(metadata['dataset_sources']),
                         {'ahmedberatozer/casmi26-v2-pool', 'ahmedberatozer/casmi26-v3-models',
                          'dmitriigluzdov/casmi26-fold-safe-fpnet', 'metric/rdkit-2026-3-3-wheel'})
        self.assertEqual(metadata['competition_sources'], ['enveda-CASMI26-molecule-id-mass-spectra'])
        for cell in self.notebook['cells']:
            if cell['cell_type'] == 'code':
                self.assertIsNone(cell['execution_count'])
                self.assertEqual(cell['outputs'], [])
                compile(''.join(cell['source']), '<notebook>', 'exec')

    def test_completed_gate_cannot_authorize_changed_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'development-parity').mkdir()
            (root / 'assets').mkdir()
            for name in ['adapter.py', 'asset-manifest.json', 'assets/baseline_heads.json']:
                (root / name).write_bytes(b'original')
            frozen = hashlib.sha256(b'original').hexdigest()
            freeze = {'sources': {'adapter.py': frozen}, 'asset_manifest_sha256': frozen,
                      'heads_sha256': frozen}
            freeze_path = root / 'development-parity/freeze.json'
            freeze_path.write_text(json.dumps(freeze))
            audit = {'pass_all': True, 'holdout_sealed': True,
                     'freeze_sha256': hashlib.sha256(freeze_path.read_bytes()).hexdigest()}
            (root / 'development-parity/audit.json').write_text(json.dumps(audit))
            build_notebook.require_development_gate(root)
            (root / 'adapter.py').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'verified source changed'):
                build_notebook.require_development_gate(root)


if __name__ == '__main__':
    unittest.main()
