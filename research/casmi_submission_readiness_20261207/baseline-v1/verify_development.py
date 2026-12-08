"""Replay only the already opened development cohort through the unlabeled adapter.

This verification script is local evidence tooling, not a notebook asset. Labels
are used only after the measured-column boundary to match archived outputs; no
model fitting, candidate selection from labels, or fresh holdout access occurs.
"""
from __future__ import annotations

import os
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
from scipy import sparse

from baseline_head import load_package, score_head, score_ensemble, stable_order
from inference_adapter import (CandidateAssets, Helpers, MEASURED_COLUMNS, NoCandidatesError,
                               FPNetEncoder, prepare_views, build_evidence)
from runtime_assets import load_manifest, verify_assets, import_helpers

HERE = Path(__file__).resolve().parent
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
MANIFEST_HASH = 'e4f4624f3938ccd254bccab2f476f3fc136e2e942996097ac0392603074a0035'
RESERVATION = 'a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
STATE = None


def sha(path):
    with Path(path).open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def measured_records(spectra, keys):
    lookup = {key: f'dev-{i:04d}' for i, key in enumerate(keys)}
    require(len(lookup) == len(keys), 'unique opened identities required')
    selected = []
    for source in spectra.to_dict('records'):
        key = source['official_key']
        require(key in lookup, 'spectrum outside opened cohort')
        record = {name: source[name] for name in MEASURED_COLUMNS if name != 'molecule_id'}
        record['molecule_id'] = lookup[key]
        record['row_id'] = int(source['row_id'])
        selected.append(record)
    return selected


def difference(actual, expected, *, name, rtol=1e-10, atol=1e-10):
    actual, expected = np.asarray(actual), np.asarray(expected)
    require(actual.shape == expected.shape, name + ' shape changed')
    require(np.isfinite(actual).all() and np.isfinite(expected).all(), name + ' nonfinite')
    require(np.allclose(actual, expected, rtol=rtol, atol=atol), name + ' differs beyond declared tolerance')
    return dict(max_abs=float(np.max(np.abs(actual - expected))) if actual.size else 0.,
                exact=actual.dtype == expected.dtype and actual.tobytes() == expected.tobytes())


def empty_contract(expected_count, outcome):
    if expected_count == 0:
        require(outcome is None, 'empty archived query unexpectedly acquired candidates')
    else:
        require(outcome is not None, 'adapter lost archived candidates')


def load_assets(paths, helpers, nbits):
    pool = pd.read_parquet(paths['pool_meta'])
    return CandidateAssets(pool, np.load(paths['pool_fp'], mmap_mode='r'),
                           np.load(paths['pool_frag_mass'], mmap_mode='r'),
                           np.load(paths['pool_frag_off'], mmap_mode='r'), nbits)


def init_worker(paths, prediction_path, nbits):
    global STATE
    chem, fpnet, spectra, frag = import_helpers(paths, HERE / 'local-work' / str(os.getpid()))
    helpers = Helpers(chem, fpnet, spectra, frag)
    assets = load_assets(paths, helpers, nbits)
    with np.load(prediction_path) as saved:
        z, e = saved['z'], saved['e']
    STATE = (helpers, assets, z, e)


def compute(group):
    helpers, assets, z, e = STATE
    try:
        evidence = build_evidence(group, z, e, assets, helpers)
    except NoCandidatesError:
        evidence = None
    return group.molecule_id, evidence


def main(workers=4):
    started = time.perf_counter()
    original = CACHE / 'pilot-v1'
    opened = CACHE / 'bits-v1/development'
    manifest = load_manifest(HERE / 'asset-manifest.json', MANIFEST_HASH)
    paths = verify_assets(manifest, dict(pool=CACHE / 'baseline/assets/casmi26-v2-pool',
        models=CACHE / 'baseline/assets/casmi26-v3-models', folds=CACHE / 'baseline/fold-safe'))
    reservation = WORK / 'evidence/bit-holdout/reservation.csv'
    require(sha(reservation) == RESERVATION, 'reservation changed')
    with reservation.open(newline='', encoding='utf-8') as handle:
        reserved = {row['official_key'] for row in csv.DictReader(handle)}
    source_manifest = read(opened / 'manifest.json')
    feature_audit = read(WORK / 'evidence/fold-holdout/feature-build.json')
    peak_audit = read(WORK / 'evidence/fold-holdout/peak-overlap-audit.json')
    inputs = {'groups': original / 'groups.json', 'features': original / 'features.npz',
              'spectra': original / 'spectra.parquet', 'encoder_cache': original / 'fpnet-predictions.npz',
              'base8': opened / 'base8.npz', 'layout': opened / 'layout.npz'}
    expected = dict(groups=feature_audit['groups_sha256'], features=feature_audit['features_sha256'],
        spectra=peak_audit['spectra_sha256'], encoder_cache=source_manifest['source_logits_sha256'],
        base8=source_manifest['files']['base8.npz'], layout=source_manifest['files']['layout.npz'])
    for name, path in inputs.items():
        require(sha(path) == expected[name], 'opened input hash changed: ' + name)
    groups = read(inputs['groups'])
    keys = [group['key'] for group in groups]
    require(len(keys) == 1280 and keys == sorted(keys) and not reserved.intersection(keys), 'opened cohort guard failed')
    chem, fpnet, spectra_helper, frag = import_helpers(paths, HERE / 'local-work/main')
    helpers = Helpers(chem, fpnet, spectra_helper, frag)
    measured = measured_records(pd.read_parquet(inputs['spectra']), keys)
    plan = prepare_views(measured, helpers)
    alignment = read(opened / 'view-alignment.json')
    require(len(plan.items) == 9798, f'view counts changed: {len(plan.items)} views')
    by_mid = {group.molecule_id: group for group in plan.groups}
    slots = [by_mid.get(f'dev-{i:04d}') for i in range(1280)]
    missing_measurements = []
    require(len(alignment) == 1280 and len(by_mid) == len(plan.groups), 'unique full alignment required')
    for i, (group, reference) in enumerate(zip(slots, alignment)):
        if group is None:
            require(reference['key'] == keys[i] and reference['singles'] == reference['merges'] == 0
                    and groups[i]['spectra'] == 0 and not groups[i]['candidates'],
                    'missing measurement group differs from archived zero-view query')
            missing_measurements.append(f'dev-{i:04d}')
            continue
        require(group.molecule_id == f'dev-{i:04d}' and reference['key'] == keys[i], 'opaque group order changed')
        require((group.start, group.singles, group.merges) == (reference['start'], reference['singles'], reference['merges']),
                'view alignment changed')
    asset_receipt = read(HERE / 'head-assets.json')
    package = load_package(HERE / 'assets/baseline_heads.json', asset_receipt['assets']['baseline_heads.json'])
    head_audit = read(HERE / 'head-export-audit.json')
    require(head_audit['pass_all'] and sha(HERE / 'head-export-audit.json') == asset_receipt['audit_sha256'], 'head audit changed')
    fold_for = {}
    for fold in range(5):
        saved = read(WORK / f'evidence/ranking-development-v2/fold-{fold}.json')
        for i in saved['outer_stage']['external_ids']:
            require(i not in fold_for, 'duplicate outer fold')
            fold_for[i] = fold
    require(set(fold_for) == set(range(1280)), 'outer fold coverage incomplete')
    sources = {name: sha(HERE / name) for name in ('verify_development.py', 'inference_adapter.py', 'baseline_head.py', 'runtime_assets.py')}
    freeze = dict(inputs=expected, sources=sources, asset_manifest_sha256=MANIFEST_HASH,
        heads_sha256=asset_receipt['assets']['baseline_heads.json'], reservation_sha256=RESERVATION,
        opaque_molecule_ids=True, boundary_columns=list(MEASURED_COLUMNS) + ['row_id'],
        feature_parity_tolerance=dict(rtol=1e-10, atol=1e-10),
        encoder_subset='first 64 global prepared views, before inspecting replay outputs',
        encoder_tolerance=dict(rtol=1e-5, atol=1e-5), encoder_batch_size=16, encoder_device='cuda', workers=workers)
    out = HERE / 'development-parity'
    out.mkdir(exist_ok=True)
    target = out / 'freeze.json'
    if target.exists():
        require(read(target) == freeze, 'parity inputs changed; use a separate amended run')
    else:
        target.write_text(json.dumps(freeze, indent=2) + '\n', encoding='utf-8')
    with np.load(inputs['encoder_cache']) as pred:
        zcache, ecache = pred['z'], pred['e']
        require(pred['view_hash'].item() == expected['spectra'], 'encoder cache spectrum alignment changed')
    encoder = FPNetEncoder(paths['checkpoint'], manifest['assets']['checkpoint']['sha256'], helpers,
                           device='cuda', batch_size=16, threads=4)
    infer_start = time.perf_counter()
    znew, enew = encoder.infer(plan.items[:64])
    encoder_checks = dict(logits=difference(znew, zcache[:64], name='fresh first64 logits', rtol=1e-5, atol=1e-5),
        elements=difference(enew, ecache[:64], name='fresh first64 elements', rtol=1e-5, atol=1e-5),
        views=64, seconds=time.perf_counter() - infer_start, device='cuda', dtype=str(encoder.dtype))
    del encoder
    print('Fresh encoder check passed on the predetermined first 64 views.', flush=True)
    base = sparse.load_npz(inputs['base8'])
    layout = np.load(inputs['layout'])
    starts = np.r_[0, np.cumsum(layout['lengths'])]
    ledger, empty_ids, cached_first = [], [], {}
    with np.load(inputs['features']) as original_features:
        with ProcessPoolExecutor(max_workers=workers, initializer=init_worker,
                                 initargs=(paths, inputs['encoder_cache'], manifest['encoder']['output_bits'])) as executor:
            computed = iter(executor.map(compute, plan.groups, chunksize=4))
            for i in range(1280):
                if slots[i] is None:
                    mid, evidence = f'dev-{i:04d}', None
                else:
                    mid, evidence = next(computed)
                require(mid == f'dev-{i:04d}', 'parallel evidence alignment changed')
                group = groups[i]
                empty_contract(len(group['candidates']), evidence)
                if evidence is None:
                    empty_ids.append(mid)
                    ledger.append(dict(molecule_id=mid, candidates=0,
                        disposition='archived_zero_views' if slots[i] is None else 'NoCandidatesError'))
                    continue
                require(evidence.pids.tolist() == group['pids'] and list(evidence.identities) == group['candidates'], 'candidate identities changed')
                lo, hi = int(starts[i]), int(starts[i + 1])
                checks = {
                    'raw_base8': difference(evidence.raw_base8, original_features[f'base_{i}'], name=mid + ' raw evidence'),
                    'context32': difference(evidence.context32, original_features[f'x_{i}'], name=mid + ' contextual evidence'),
                    'base8': difference(evidence.base8, base[lo:hi].toarray(), name=mid + ' base8'),
                    'baseline': difference(evidence.baseline, layout['baseline'][lo:hi], name=mid + ' offset'),
                }
                head = package['heads'][fold_for[i]]
                expected_score = score_head(head, base[lo:hi], layout['baseline'][lo:hi])
                actual_score = score_head(head, evidence.base8, evidence.baseline)
                checks['outer_score'] = difference(actual_score, expected_score, name=mid + ' held-out head')
                require(stable_order(actual_score, evidence.identities) == stable_order(expected_score, group['candidates']), 'full held-out ranking changed')
                ledger.append(dict(molecule_id=mid, candidates=len(evidence.pids), fold=fold_for[i], checks=checks,
                                   candidate_ids_sha256=digest(group['pids']), full_order_parity=True))
                if slots[i].start + slots[i].singles + slots[i].merges <= 64:
                    cached_first[i] = evidence
                if (i + 1) % 100 == 0:
                    print(f'Adapter parity {i + 1}/1280', flush=True)
    # Only fully reinferred query groups are compared; never use mixed fresh/cache
    # view sets to describe an end-to-end encoder check.
    main_assets = load_assets(paths, helpers, manifest['encoder']['output_bits'])
    fresh_ranking = []
    for i, cached in cached_first.items():
        current = build_evidence(slots[i], znew, enew, main_assets, helpers)
        require(current.identities == cached.identities, 'fresh encoder candidate universe changed')
        previous = score_ensemble(package, cached.base8, cached.baseline)
        updated = score_ensemble(package, current.base8, current.baseline)
        fresh_ranking.append(dict(molecule_id=current.molecule_id, candidates=len(current.pids),
            max_score_abs=float(np.max(np.abs(updated - previous))),
            full_order_changed=stable_order(previous, cached.identities) != stable_order(updated, current.identities)))
    require(bool(fresh_ranking), 'fresh encoder check needs a complete query')
    require(sha(reservation) == RESERVATION, 'reservation changed during parity')
    for name, value in sources.items():
        require(sha(HERE / name) == value, 'source changed during parity: ' + name)
    nonempty = [item for item in ledger if item['candidates']]
    summary = dict(pass_all=True, queries=1280, candidates=sum(item['candidates'] for item in ledger),
        nonempty_queries=len(nonempty), empty_query_count=len(empty_ids), empty_opaque_ids=empty_ids,
        measured_query_groups=len(plan.groups), archived_zero_view_ids=missing_measurements,
        all_candidates_exact=True, all_full_rankings_exact=True,
        comparisons={name: dict(max_abs=max(item['checks'][name]['max_abs'] for item in nonempty),
            exact_queries=sum(item['checks'][name]['exact'] for item in nonempty)) for name in
            ('raw_base8', 'context32', 'base8', 'baseline', 'outer_score')},
        fresh_encoder=encoder_checks, fresh_encoder_complete_queries=fresh_ranking,
        fresh_encoder_changed_rankings=sum(item['full_order_changed'] for item in fresh_ranking),
        source_sha256=sources, input_sha256=expected, freeze_sha256=sha(target),
        head_audit_sha256=sha(HERE / 'head-export-audit.json'),
        holdout_sealed=True, reservation_sha256=RESERVATION, no_model_fit=True,
        deployment_ensemble_accuracy_evaluated=False, seconds=time.perf_counter() - started)
    (out / 'query-checks.json').write_text(json.dumps(ledger, indent=2) + '\n', encoding='utf-8')
    summary['query_checks_sha256'] = sha(out / 'query-checks.json')
    (out / 'audit.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    main(args.workers)
