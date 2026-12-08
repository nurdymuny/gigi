"""Freeze existing public bytes; never discovers or reads query measurements."""
import argparse
import json
from pathlib import Path

from runtime_assets import sha256

ROOT = Path(__file__).resolve().parent
DATASETS = {'pool': 'ahmedberatozer/casmi26-v2-pool',
            'models': 'ahmedberatozer/casmi26-v3-models',
            'folds': 'dmitriigluzdov/casmi26-fold-safe-fpnet'}
FILES = {'pool_meta': ('pool', 'pool_meta.parquet'),
         'pool_fp': ('pool', 'pool_fp.npy'),
         'pool_frag_mass': ('pool', 'pool_frag_mass.npy'),
         'pool_frag_off': ('pool', 'pool_frag_off.npy'),
         'pool_bits': ('pool', 'fp_bits.npy'),
         'checkpoint': ('folds', 'fpnet_fold0.pt'),
         'fold_bits': ('folds', 'fp_bits.npy'),
         'model_inputs': ('folds', 'MODEL_INPUTS.json'),
         **{'code_' + name: ('models', 'code/casmi/' + name + '.py')
            for name in ['chem', 'fpnet', 'spectra', 'frag']}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--upstream-manifest', type=Path, required=True)
    args = parser.parse_args()
    roots = {'pool': args.cache / 'baseline/assets/casmi26-v2-pool',
             'models': args.cache / 'baseline/assets/casmi26-v3-models',
             'folds': args.cache / 'baseline/fold-safe'}
    upstream = json.loads(args.upstream_manifest.read_text())['files']
    assets = {}
    for name, (root, relative) in FILES.items():
        path = roots[root] / relative
        digest = sha256(path)
        if root in ['pool', 'models']:
            key = ('v2_pool/' if root == 'pool' else 'v3_models/') + relative
            if digest != upstream[key]['sha256']:
                raise ValueError('archived public asset mismatch: ' + name)
        assets[name] = {'root': root, 'path': relative, 'size': path.stat().st_size,
                        'sha256': digest}
    inputs = json.loads((roots['folds'] / 'MODEL_INPUTS.json').read_text())
    assert assets['checkpoint']['sha256'] == inputs['checkpoint_sha256']
    assert assets['pool_bits']['sha256'] == assets['fold_bits']['sha256'] == inputs['fp_bits_sha256']
    assert assets['code_fpnet']['sha256'] == inputs['fpnet_code_sha256']
    result = {'schema': 1, 'datasets': DATASETS, 'assets': assets,
              'encoder': {'output_bits': inputs['output_bits'], 'batch_size': 16,
                          'checkpoint_source': DATASETS['folds'], 'model_fold': 0},
              'candidate_policy': {'ppm': 10.0, 'dedup': 'official_rdkit_2026.03.3',
                                   'ordering': 'catalog_index'},
              'feature_space': 'base8', 'rdkit_version': '2026.03.3'}
    path = ROOT / 'asset-manifest.json'
    payload = json.dumps(result, indent=2) + '\n'
    if path.exists() and path.read_text() != payload:
        raise ValueError('refusing to overwrite different frozen asset manifest')
    path.write_text(payload)
    print(json.dumps({'manifest_sha256': sha256(path), 'assets': len(assets),
                      'bytes': sum(x['size'] for x in assets.values())}))


if __name__ == '__main__':
    main()
