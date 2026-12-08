import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from runtime_assets import load_manifest, verify_assets, resolve_kaggle_root


class RuntimeAssetsTests(unittest.TestCase):
    def test_changed_manifest_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'manifest.json'
            original = b'{"schema":1,"assets":{}}'
            path.write_bytes(original)
            expected = hashlib.sha256(original).hexdigest()
            self.assertEqual(load_manifest(path, expected)['schema'], 1)
            path.write_bytes(b'{"schema":2,"assets":{}}')
            with self.assertRaisesRegex(ValueError, 'manifest SHA'):
                load_manifest(path, expected)

    def test_asset_bytes_are_checked_not_only_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / 'model.pt'
            path.write_bytes(b'good')
            spec = {'assets': {'checkpoint': {'root': 'folds', 'path': 'model.pt',
                    'size': 4, 'sha256': hashlib.sha256(b'good').hexdigest()}}}
            self.assertEqual(verify_assets(spec, {'folds': root})['checkpoint'], path)
            path.write_bytes(b'evil')
            with self.assertRaisesRegex(ValueError, 'asset SHA'):
                verify_assets(spec, {'folds': root})

    def test_path_escape_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'dataset'
            root.mkdir()
            outside = Path(tmp) / 'outside'
            outside.write_bytes(b'data')
            spec = {'assets': {'checkpoint': {'root': 'folds', 'path': '../outside',
                    'size': 4, 'sha256': hashlib.sha256(b'data').hexdigest()}}}
            with self.assertRaisesRegex(ValueError, 'escapes'):
                verify_assets(spec, {'folds': root})

    def test_both_documented_mount_layouts_and_ambiguity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nested = root / 'datasets' / 'owner' / 'slug'
            nested.mkdir(parents=True)
            self.assertEqual(resolve_kaggle_root(root, 'owner/slug'), nested)
            flat = root / 'slug'
            flat.mkdir()
            with self.assertRaisesRegex(ValueError, 'ambiguous'):
                resolve_kaggle_root(root, 'owner/slug')


if __name__ == '__main__':
    unittest.main()
