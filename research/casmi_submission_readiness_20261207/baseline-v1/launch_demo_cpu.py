"""Run the unchanged frozen baseline on the official public demonstration input.

This is neither the sealed local holdout nor Kaggle's hidden evaluation set.
Read only production's measured-column allowlist. Never fit or score accuracy.
"""
from __future__ import annotations

import os
# Match the frozen notebook's CPU thread settings before importing numerics.
for option in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[option] = '4'

import csv
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
INPUT = CACHE / 'data/raw/test.parquet'
OUTPUT = HERE / 'local-work/demo-cpu'
MANIFEST = 'e4f4624f3938ccd254bccab2f476f3fc136e2e942996097ac0392603074a0035'
HEAD = 'e9f549f50f6dacb74f6c5e4fd9d0ad53922b05ce8372dbd45d8a5b939588b8e3'
DEMO = '2fa29c4aa06e93b48e0cd6619fd2de3f4e956f0019d242141678b7287f2b43e0'


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    feasibility = json.loads((HERE / 'demo-input-feasibility.json').read_text())
    require(feasibility['input_hashes']['demonstration_test'] == DEMO == sha(INPUT),
            'public demonstration input hash changed')
    require(feasibility['molecules'] == 400 and feasibility['raw_rows'] == 1213,
            'demonstration feasibility count changed')
    require(sha(HERE / 'asset-manifest.json') == MANIFEST, 'asset manifest changed')
    require(sha(HERE / 'assets/baseline_heads.json') == HEAD, 'frozen heads changed')
    require(json.loads((HERE / 'development-parity/audit.json').read_text())['pass_all'],
            'opened-development adapter parity must pass first')
    sources = {name: sha(HERE / name) for name in ('launch_demo_cpu.py', 'run_baseline.py',
               'inference_adapter.py', 'baseline_head.py', 'runtime_assets.py')}
    sources['../submission_contract.py'] = sha(HERE.parent / 'submission_contract.py')
    freeze = dict(scope='official public downloadable demonstration only; not local holdout or hidden evaluation',
        input_sha256=DEMO, asset_manifest_sha256=MANIFEST, head_sha256=HEAD,
        sources=sources, device='cpu', encoder_dtype='torch.float32',
        thread_environment={name: os.environ[name] for name in
                            ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS')},
        expected_molecules=400, expected_source_spectra=1213,
        read_policy='run_baseline.read_measurements measured columns only',
        no_model_fit=True, no_policy_changes=True, accuracy_unavailable=True,
        development_parity_audit_sha256=sha(HERE / 'development-parity/audit.json'),
        feasibility_receipt_sha256=sha(HERE / 'demo-input-feasibility.json'))
    frozen = OUTPUT / 'launch-freeze.json'
    if frozen.exists():
        require(json.loads(frozen.read_text()) == freeze, 'existing demo launch freeze differs')
    else:
        frozen.write_text(json.dumps(freeze, indent=2) + '\n', encoding='utf-8')
    require(not (OUTPUT / 'submission.csv').exists(), 'completed demonstration output already exists')
    # This path contains only the already verified CSV contract, not a research loader.
    sys.path.insert(0, str(HERE.parent))
    from run_baseline import run
    result = run(INPUT, HERE / 'asset-manifest.json', MANIFEST, HERE / 'assets/baseline_heads.json', HEAD,
        dict(pool=CACHE / 'baseline/assets/casmi26-v2-pool',
             models=CACHE / 'baseline/assets/casmi26-v3-models', folds=CACHE / 'baseline/fold-safe'),
        OUTPUT, device='cpu')
    for name, expected in sources.items():
        require(sha(HERE / name) == expected, 'source changed during demonstration: ' + name)
    require(result['input_sha256'] == DEMO and result['molecules'] == 400 and result['source_spectra'] == 1213,
            'completed demonstration coverage differs')
    require(result['device'] == 'cpu' and result['encoder_autocast_dtype'] == 'torch.float32', 'CPU FP32 required')
    with (OUTPUT / 'submission.csv').open(newline='', encoding='utf-8') as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == ['molecule_id', 'smiles'], 'CSV columns changed')
        records = list(reader)
    require(len(records) == len({row['molecule_id'] for row in records}) == 400, 'CSV molecule coverage changed')
    require(all(1 <= len(row['smiles'].split(';')) <= 25 for row in records), 'CSV guess count invalid')
    receipt = dict(completed=True, scope=freeze['scope'], no_fitting=True,
        no_mrr_available_or_claimed=True, no_query_labels_read=True, sealed_local_holdout_opened=False,
        rows=len(records), input_sha256=DEMO, csv_sha256=sha(OUTPUT / 'submission.csv'),
        launch_freeze_sha256=sha(frozen), inference_audit_sha256=sha(OUTPUT / 'inference-audit.json'),
        seconds=result['seconds'], device='cpu', dtype='torch.float32')
    (OUTPUT / 'demo-completion.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(receipt, indent=2), flush=True)


if __name__ == '__main__':
    main()
