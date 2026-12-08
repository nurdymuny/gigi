"""Export the completed pilot for local review; never fit an amended model."""
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from casmi.ranking import pair_rows, independent_columns, fit_scaler
CACHE = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric'
DATA = CACHE / 'voracity-casmi26/pilot-v1'
REF = CACHE / 'biochar-next-measurement/source'
NATIVE = CACHE / 'gigi-voracity-runtime/source'
OUT = ROOT / 'outputs/voracity-casmi-review'


def sha(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def copy(source, relative):
    destination = OUT / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def write(relative, value):
    destination = OUT / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def main():
    # Refuse to overwrite an existing review snapshot; it may have reviewer edits.
    OUT.mkdir(parents=True, exist_ok=False)
    selection = json.loads((ROOT / 'evidence/ranking-pilot-v1/selection-before-test.json').read_text())
    groups = json.loads((DATA / 'groups.json').read_text())
    train = json.loads((ROOT / 'evidence/ranking-pilot-v1/training-candidates.json').read_text())
    lookup = {g['key']: i for i, g in enumerate(groups)}
    pairs, pair_map = [], []
    with np.load(DATA / 'features.npz') as features:
        for group in train:
            i = lookup[group['molecule']]
            assert groups[i]['role'] == 'train'
            rows = [groups[i]['candidates'].index(key) for key in group['candidates']]
            pairs.append((features[f'x_{i}'][rows], [True] + [False] * (len(rows) - 1)))
            for negative in group['candidates'][1:]:
                pair_map.append([len(pair_map), i, group['molecule'], negative, 1 / np.sqrt(len(rows) - 1)])
    px, y, owners = pair_rows(pairs)
    active = independent_columns(px)
    scales = fit_scaler(px[:, active])
    d = px[:, active] / scales
    assert active.tolist() == selection['active_features']
    np.testing.assert_array_equal(scales, selection['scales'])
    receipts_path = DATA / 'engine-run/receipts.json'
    receipts = json.loads(receipts_path.read_text())['receipts']
    actual_d = next(r['request']['dictionary'] for r in receipts if r['path'].endswith('/prepare'))
    actual_y = next(r['request']['observations'][0] for r in receipts if r['path'].endswith('/project'))
    np.testing.assert_array_equal(d, actual_d)
    np.testing.assert_array_equal(y, actual_y)
    (OUT / 'inputs').mkdir()
    np.savez_compressed(OUT / 'inputs/fit-inputs.npz', dictionary=d, target=y, active=active,
                        scales=scales, owners=owners, unscaled_pairs=px)
    with (OUT / 'inputs/training-pairs.csv').open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(['row', 'group_index', 'positive_identity', 'negative_identity', 'weight'])
        writer.writerows(pair_map)
    for name in ['features.npz', 'groups.json', 'predictions.json', 'spectra.parquet']:
        if name in ['features.npz', 'groups.json']:
            assert sha(DATA / name) == selection[name.split('.')[0] + '_sha256']
        copy(DATA / name, 'inputs/' + name)
    copy(receipts_path, 'evidence/live-replay-full-receipts.json')
    pool = pd.read_parquet(CACHE / 'voracity-casmi26/baseline/assets/casmi26-v2-pool/pool_meta.parquet')
    ids = sorted({pid for group in groups for pid in group['pids']})
    subset = pool.iloc[ids].copy()
    subset.insert(0, 'catalog_row_index', ids)
    key_for_pid = {pid: key for group in groups for pid, key in zip(group['pids'], group['candidates'])}
    subset['official_key'] = [key_for_pid[pid] for pid in ids]
    subset.to_parquet(OUT / 'inputs/candidate-catalog-subset.parquet', index=False)
    for directory in ['casmi', 'scripts', 'tests']:
        for path in (ROOT / directory).rglob('*.py'):
            copy(path, 'source/workbench/' + path.relative_to(ROOT).as_posix())
    for path in (ROOT / 'evidence').rglob('*'):
        if path.is_file():
            copy(path, path.relative_to(ROOT).as_posix())
    for path in (ROOT / 'docs').glob('*.md'):
        copy(path, 'docs/' + path.name)
    for name in ['README.md', 'requirements.txt', 'THIRD_PARTY_NOTICES.md']:
        copy(ROOT / name, name)
    for module in ['voracity_dual', 'voracity_search']:
        copy(REF / f'experiments/{module}/algorithm.py', f'source/reference/experiments/{module}/algorithm.py')
        (OUT / f'source/reference/experiments/{module}/__init__.py').write_text('')
    (OUT / 'source/reference/experiments/__init__.py').write_text('')
    copy(REF / 'LICENSE', 'source/reference/LICENSE')
    for path in (REF / 'LICENSES').glob('*'):
        copy(path, 'source/reference/LICENSES/' + path.name)
    for name in ['src/voracity.rs', 'src/voracity/solver.rs', 'docs/VORACITY_RUNTIME.md', 'LICENSE', 'Cargo.toml', 'Cargo.lock']:
        copy(NATIVE / name, 'source/native/' + name)
    upstream = CACHE / 'voracity-casmi26/baseline'
    for name in ['fpnet.py', 'chem.py', 'frag.py', 'spectra.py']:
        copy(upstream / 'assets/casmi26-v3-models/code/casmi' / name, 'source/upstream/' + name)
    copy(upstream / 'fold-safe/MODEL_INPUTS.json', 'source/upstream/MODEL_INPUTS.json')
    copy(ROOT / 'scripts/replay_review_inputs.py', 'replay_inputs.py')
    (OUT / 'requirements-review.txt').write_text('numpy==2.4.0\nscipy==1.16.3\n')
    copy(ROOT / 'docs/VORACITY_CASMI_REVIEW_PACKET.md', 'START_HERE.md')
    st = pd.read_parquet(upstream / 'assets/casmi26-v2-pool/train_structs.parquet')
    split = pd.read_parquet(upstream / 'fold-safe/split.parquet')
    identities = pd.read_parquet(upstream / 'official-train-identities.parquet')
    assert identities.sid.equals(st.sid)
    st['key'] = identities.official_key
    prekeys = set(st.loc[~st.sid.isin(split.sid), 'key'].dropna())
    held = set(st.loc[st.sid.isin(split.loc[split.fold == 'hold', 'sid']), 'key'].dropna()) - prekeys
    remaining = held - set(lookup)
    per = json.loads((ROOT / 'evidence/ranking-pilot-v1/per-molecule-scores.json').read_text())
    comparisons = {}
    for method in ['forward', 'forward_swap', 'backward', 'elastic_0.0001']:
        delta = np.array([v - per[method][key] for key, v in per['v2'].items()])
        comparisons[method] = dict(wins=int(np.sum(delta > 0)), ties=int(np.sum(delta == 0)), losses=int(np.sum(delta < 0)))
    unused_train = [g for g in groups if g['role'] == 'train' and g['key'] not in {t['molecule'] for t in train}]
    write('diagnostics.json', dict(condition=float(np.linalg.cond(d)), singular_values=np.linalg.svd(d, compute_uv=False).tolist(),
          fit_inputs_exactly_match_live_requests=True, live_receipts_sha256=sha(receipts_path),
          v2_paired_mrr_outcomes=comparisons, eligible_published_hold_identities=len(held),
          previously_unscored_here_remaining=len(remaining), omitted_training_pair_groups=unused_train,
          note='Post-result descriptive audit, not a new model or independent test. Fresh candidates are not selected or scored.'))
    write('SOURCE_REVISIONS.json', {
        'workbench_parent_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'workbench_note': 'Source and documents include final uncommitted packaging edits; MANIFEST binds their exact bytes.',
        'reference_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REF, text=True).strip(),
        'native_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=NATIVE, text=True).strip(),
        'raw_spectra': str(CACHE / 'voracity-casmi26/data/raw/train.parquet'),
        'encoder_output_not_bundled': str(DATA / 'fpnet-predictions.npz'),
        'encoder_output_sha256': sha(DATA / 'fpnet-predictions.npz'),
        'heavy_assets': 'Full raw archive, checkpoint and full pool omitted. Pinned hashes and authorized fetch instructions accompany this packet.',
    })
    manifest = {p.relative_to(OUT).as_posix(): {'bytes': p.stat().st_size, 'sha256': sha(p)}
                for p in sorted(OUT.rglob('*')) if p.is_file()}
    write('MANIFEST.json', manifest)
    archive = OUT.with_suffix('.zip')
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for path in sorted(OUT.rglob('*')):
            if path.is_file():
                z.write(path, OUT.name + '/' + path.relative_to(OUT).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
    print(json.dumps({'folder': str(OUT), 'zip': str(archive), 'zip_bytes': archive.stat().st_size,
                      'zip_sha256': sha(archive), 'files': len(manifest), 'remaining_unscored': len(remaining)}, indent=2))


if __name__ == '__main__':
    main()
