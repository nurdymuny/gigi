"""Actually delete runtime checks in isolated copies and require targeted failure."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MUTANTS = [
    ('manifest_hash', 'if sha256(path) != expected_sha256:', 'if False:',
     'test_changed_manifest_is_refused'),
    ('asset_hash', "if sha256(path) != spec['sha256']:", 'if False:',
     'test_asset_bytes_are_checked_not_only_size'),
    ('path_boundary', 'if not path.is_relative_to(root):', 'if False:',
     'test_path_escape_is_refused'),
    ('ambiguous_mount', 'if len(found) != 1:', 'if not found:',
     'test_both_documented_mount_layouts_and_ambiguity'),
]


def main():
    original = (ROOT / 'runtime_assets.py').read_text()
    receipts = []
    for name, before, after, test in MUTANTS:
        assert original.count(before) == 1, name
        with tempfile.TemporaryDirectory(prefix='casmi-runtime-control-') as tmp:
            path = Path(tmp)
            shutil.copyfile(ROOT / 'test_runtime_assets.py', path / 'test_runtime_assets.py')
            (path / 'runtime_assets.py').write_text(original.replace(before, after))
            command = [sys.executable, '-B', '-m', 'unittest',
                       'test_runtime_assets.RuntimeAssetsTests.' + test]
            result = subprocess.run(command, cwd=path, text=True, capture_output=True)
            assert result.returncode != 0 and 'FAIL:' in result.stderr, (name, result.stderr)
            (path / 'runtime_assets.py').write_text(original)
            restored = subprocess.run(command, cwd=path, text=True, capture_output=True)
            assert restored.returncode == 0, restored.stderr
            receipts.append({'mechanism': name, 'removed_exit': result.returncode,
                             'removed_stderr': result.stderr, 'restored_exit': restored.returncode})
    destination = ROOT / 'runtime-controls.json'
    destination.write_text(json.dumps({'controls': receipts, 'killed': len(receipts)}, indent=2) + '\n')
    print(f'{len(receipts)}/{len(MUTANTS)} mechanisms killed; restored tests pass')


if __name__ == '__main__':
    main()
