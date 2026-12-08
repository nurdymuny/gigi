"""Fetch pinned public assets after `kaggle auth login`; never handle credentials.

The published dataset can change. Hash mismatches stop reproduction instead of
silently evaluating different weights. Downloads are kept outside the repository.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
ROOT = Path(__file__).resolve().parents[1]
CACHE = Path(os.environ.get('LOCALAPPDATA', Path.home() / '.cache')) / 'DavisGeometric/voracity-casmi26/baseline'
CLI = Path(sys.executable).parent / ('kaggle.exe' if os.name == 'nt' else 'kaggle')
PINNED = json.loads((ROOT / 'evidence/upstream-snapshot/files.json').read_text())


def digest(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


for asset in PINNED['downloads']:
    directory = CACHE / asset['directory']
    path = directory / asset['file']
    if not path.exists():
        directory.mkdir(parents=True, exist_ok=True)
        subprocess.run([str(CLI), 'datasets', 'download', '-d', asset['dataset'], '-f', asset['file'],
                        '-p', str(directory), '-q'], check=True)
    if digest(path) != asset['sha256']:
        raise ValueError(f'published asset changed: {path}; do not silently update the experiment')

for notebook in PINNED['notebooks']:
    directory = ROOT / 'outputs/public-baseline' / notebook['directory']
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / notebook['filename']
    if not path.exists():
        subprocess.run([str(CLI), 'kernels', 'pull', notebook['id'], '-p', str(directory), '-m'], check=True)
    if digest(path) != notebook['sha256']:
        raise ValueError(f'public notebook changed: {path}')
    content = json.loads(path.read_text(encoding='utf-8'))
    source = '\n\n'.join(''.join(cell['source']) for cell in content['cells'] if cell['cell_type'] == 'code')
    path.with_suffix('.source.py').write_bytes(source.replace('\r\n', '\n').replace('\n', '\r\n').encode())
    # Source extraction is data handling only. Notebooks are never executed here.
    if notebook['directory'] == 'metric':
        assert digest(path.with_suffix('.source.py')) == PINNED['official_metric_source_sha256']

out = ROOT / 'outputs/public-baseline/assets-docs'
out.mkdir(parents=True, exist_ok=True)
(out / 'MANIFEST.json').write_bytes((ROOT / 'evidence/upstream-snapshot/assets-manifest.json').read_bytes())
print('All pinned downloads verified. No notebook was executed.')
