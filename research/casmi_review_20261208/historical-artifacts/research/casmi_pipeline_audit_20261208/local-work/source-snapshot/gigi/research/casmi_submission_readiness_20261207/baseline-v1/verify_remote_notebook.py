"""Check the downloaded private notebook against the exact local pushed source."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(local, remote, version):
    name = 'voracity-casmi-spectrum-relationships.ipynb'
    source = json.loads((local / name).read_text(encoding='utf-8'))
    observed = json.loads((remote / name).read_text(encoding='utf-8'))
    def cells(value):
        return [(cell['cell_type'], ''.join(cell['source'])) for cell in value['cells']]
    if cells(source) != cells(observed):
        raise ValueError('remote notebook source differs from pushed source')
    expected = json.loads((local / 'kernel-metadata.json').read_text(encoding='utf-8'))
    metadata = json.loads((remote / 'kernel-metadata.json').read_text(encoding='utf-8'))
    for key in ['id', 'is_private', 'enable_gpu', 'enable_tpu', 'enable_internet',
                'dataset_sources', 'competition_sources', 'kernel_sources', 'model_sources', 'docker_image']:
        if key == 'docker_image' and key not in expected:
            continue
        actual, wanted = metadata.get(key), expected[key]
        # Kaggle reorders source mounts; membership is exact, ordering is not semantic.
        if key.endswith('_sources'):
            actual, wanted = sorted(actual or []), sorted(wanted)
        if actual != wanted:
            raise ValueError('remote notebook metadata differs: ' + key)
    result = {'source_and_mounts_exact': True, 'private': True, 'internet': False,
              'version_requested': version, 'local_notebook_sha256': digest(local / name),
              'remote_notebook_sha256': digest(remote / name),
              'remote_metadata_sha256': digest(remote / 'kernel-metadata.json'),
              'cells': len(observed['cells']), 'execution_success_proven_by_this_check': False}
    (remote / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--local', type=Path, default=Path('notebook'))
    parser.add_argument('--remote', type=Path, required=True)
    parser.add_argument('--version', type=int, required=True)
    args = parser.parse_args()
    verify(args.local, args.remote, args.version)
