"""Export existing B0 heads and verify opened-development parity; never fit."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
from scipy import sparse

from baseline_head import FEATURE_NAMES, load_package, score_head, stable_order, validate_package

HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
F3 = HERE.parents[1] / 'fragment_f3_20261207'
RESERVATION = 'a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'


def sha(path):
    with Path(path).open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def digest(value):
    return hashlib.sha256(json.dumps(value, separators=(',', ':'), ensure_ascii=True).encode()).hexdigest()


def score_digest(values):
    return hashlib.sha256(np.asarray(values, dtype='<f8').tobytes()).hexdigest()


def write_once(path, value):
    payload = json.dumps(value, indent=2, allow_nan=False) + '\n'
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_text(encoding='utf-8') != payload:
            raise ValueError('refusing to overwrite a different frozen artifact: ' + str(path))
    else:
        path.write_text(payload, encoding='utf-8')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main(work=WORK, cache=CACHE, f3=F3):
    started = time.perf_counter()
    work, cache, f3 = map(Path, (work, cache, f3))
    evidence = f3 / 'energy-v2/evidence-replay-v2'
    audited = read(evidence / 'audit.json')
    freeze = read(evidence / 'ranking-freeze.json')
    require(audited['pass_all'] and audited['holdout_sealed'], 'completed F3 audit required')
    require(sha(evidence / 'ranking-freeze.json') == audited['ranking_freeze_sha256'], 'F3 freeze changed')
    require(sha(evidence / 'results.json') == audited['results_sha256'], 'F3 results changed')
    require(freeze['inputs']['reservation_sha256'] == RESERVATION, 'reservation reference changed')
    reservation = work / 'evidence/bit-holdout/reservation.csv'
    require(sha(reservation) == RESERVATION, 'fresh reservation hash changed')
    with reservation.open(newline='', encoding='utf-8') as handle:
        reserved = {row['official_key'] for row in csv.DictReader(handle)}
    root = cache / 'bits-v1/development'
    manifest = read(root / 'manifest.json')
    for name in ('groups.json', 'layout.npz', 'base8.npz'):
        require(sha(root / name) == manifest['files'][name] == freeze['inputs']['opened_inputs'][name],
                'opened development input changed: ' + name)
    groups = read(root / 'groups.json')
    keys = [item['key'] for item in groups]
    require(len(keys) == len(set(keys)) == 1280, 'expected opened cohort identities')
    require(not reserved.intersection(keys), 'fresh identity overlaps opened cohort')
    layout = np.load(root / 'layout.npz')
    baseline = layout['baseline']
    lengths = layout['lengths']
    starts = np.r_[0, np.cumsum(lengths)]
    base = sparse.load_npz(root / 'base8.npz')
    require(base.shape == (165444, 8) and starts[-1] == 165444, 'opened candidate layout changed')
    source_freeze = read(work / 'evidence/ranking-development-v2/freeze.json')
    require(sha(root / 'manifest.json') == source_freeze['input_manifest'], 'original input manifest changed')
    reference_sources = {}
    for name in ('casmi/strong_baseline.py', 'casmi/bit_fit.py', 'casmi/ranking.py'):
        reference_sources[name] = sha(work / name)
        require(reference_sources[name] == source_freeze['sources'][name], 'baseline reference source changed')
    sys.path.insert(0, str(work))
    from casmi.strong_baseline import validate_provenance
    from casmi.ranking import stable_rank
    controls = read(HERE / 'head-controls.json')
    require(controls['baseline_pass'] and controls['restored_pass'], 'head tests must pass')
    require(len(controls['mutants']) == 6 and all(item['killed'] for item in controls['mutants'].values()),
            'six executed source-removal controls required')
    for name, expected in controls['sources'].items():
        require(sha(HERE / name) == expected, 'tested source changed: ' + name)
    sources = {name: sha(HERE / name) for name in
               ('baseline_head.py', 'test_baseline_head.py', 'freeze_baseline.py',
                'check_baseline_controls.py', 'HEAD_PROTOCOL.md')}
    heads, fold_records = [], []
    for fold in range(5):
        path = work / f'evidence/ranking-development-v2/fold-{fold}.json'
        require(sha(path) == freeze['inputs']['prior_folds'][str(fold)], 'saved outer fold changed')
        prior = read(path)
        stage = prior['outer_stage']
        saved = stage['baseline']
        training, external = stage['training_ids'], stage['external_ids']
        validate_provenance(saved['provenance'], set(training), set(external))
        require([keys[i] for i in training] == prior['train'], 'training identity order changed')
        require([keys[i] for i in external] == prior['test'], 'external identity order changed')
        candidates = [(record, model) for record, model in zip(saved['provenance'], saved['models'])
                      if record['kind'] == 'external']
        require(len(candidates) == 1, 'one saved outer head required per fold')
        record, model = candidates[0]
        require(record['fit_ids'] == training and record['predicted_ids'] == external, 'head roles changed')
        eligible = [i for i in training if keys[i] in groups[i]['candidates']]
        training_provenance = dict(declared_training_count=len(training), effective_training_count=len(eligible),
            declared_ordered_identity_sha256=digest([keys[i] for i in training]),
            effective_ordered_identity_sha256=digest([keys[i] for i in eligible]),
            external_count=len(external), external_ordered_identity_sha256=digest([keys[i] for i in external]),
            saved_provenance_sha256=digest(record), saved_model_sha256=digest(model),
            source_fold_sha256=sha(path))
        head = dict(model, fold=fold, training_provenance=training_provenance)
        heads.append(head)
        fold_records.append((prior, head, training, external))
    portable_heads = [{name: item[name] for name in ('fold', 'coefficients', 'scale', 'beta')} for item in heads]
    package = dict(schema=1, kind='frozen_b0_outer_fold_score_mean', feature_names=list(FEATURE_NAMES),
        heads=portable_heads, ensemble=dict(rule='arithmetic_mean_of_scores', fold_order=list(range(5))),
        feature_contract=dict(base8='candidate-wise centered and population-SD standardized raw evidence; sd<=1e-12 uses1',
            baseline='uncentered raw fp_merged divided by its candidate population SD; sd<=1e-12 uses1',
            numerical_operation='float64 CSR accumulation; frozen training scale applied once',
            tie_break='ascending canonical identity', context32_used=False),
        provenance=dict(fresh_measurements_opened=False, reservation_sha256=RESERVATION,
            protocol_sha256=sources['HEAD_PROTOCOL.md'],
            training_identity_hashes=[item['training_provenance']['effective_ordered_identity_sha256'] for item in heads],
            model_fit='none; existing outer heads copied exactly',
            deployment_ensemble_accuracy='not evaluated; OOF B0 performance does not evaluate this ensemble'))
    validate_package(package)
    asset = HERE / 'assets/baseline_heads.json'
    write_once(asset, package)
    portable = load_package(asset, sha(asset))
    receipts, seen, all_rr, compared = [], set(), {}, 0
    for prior, saved_head, training, external in fold_records:
        fold = saved_head['fold']
        exported = portable['heads'][fold]
        rows = np.concatenate([np.arange(starts[i], starts[i + 1]) for i in external])
        reference = saved_head['beta'] * baseline[rows] + base[rows] @ (
            np.asarray(saved_head['coefficients']) / np.asarray(saved_head['scale']))
        actual = score_head(exported, base[rows], baseline[rows])
        require(score_digest(actual) == score_digest(reference), 'portable score bytes differ')
        f3foldpath = evidence / f'fold-{fold}.json'
        require(sha(f3foldpath) == audited['fold_sha256'][str(fold)], 'audited F3 fold changed')
        f3baseline = read(f3foldpath)['scores']['baseline']
        cursor, rr, orders = 0, {}, []
        for i in external:
            lo, hi = int(starts[i]), int(starts[i + 1])
            if hi == lo:
                # Archived empty candidate lists remain zero-recall queries. The
                # deployment scorer deliberately refuses to fabricate a guess.
                rr[keys[i]] = 0.
                orders.append([])
                continue
            score = score_head(exported, base[lo:hi].toarray(), baseline[lo:hi])
            require(score_digest(score) == score_digest(reference[cursor:cursor + hi - lo]), 'per-query dense adapter changed score bytes')
            reference_order = stable_rank(reference[cursor:cursor + hi - lo], groups[i]['candidates'])
            order = stable_order(score, groups[i]['candidates'])
            require(order == reference_order, 'full candidate ordering changed')
            guesses = [groups[i]['candidates'][j] for j in order[:25]]
            rr[keys[i]] = 1. / (guesses.index(keys[i]) + 1) if keys[i] in guesses else 0.
            orders.append(order)
            cursor += hi - lo
        require(rr == prior['outer_stage']['baseline']['external_rr'] == f3baseline, 'archived OOF reciprocal ranks changed')
        require(not seen.intersection(external), 'duplicate external evaluation')
        seen.update(external)
        all_rr.update(rr)
        compared += len(actual)
        receipts.append(dict(fold=fold, queries=len(external), candidate_scores=len(actual),
            independent_reference_scores_sha256=score_digest(reference), portable_scores_sha256=score_digest(actual),
            complete_orderings_sha256=digest(orders), archived_rr_sha256=digest(rr),
            all_score_bytes_exact=True, dense_query_scores_exact=True, full_orderings_exact=True,
            archived_reciprocal_ranks_exact=True, training_provenance=saved_head['training_provenance']))
    require(seen == set(range(1280)) and compared == 165444, 'OOF coverage incomplete')
    require(sha(reservation) == RESERVATION, 'reservation changed during export')
    audit = dict(pass_all=True, model_refitted=False, new_hyperparameters_selected=False,
        exported_heads=5, features=8, contextual32_used=False,
        heads_asset_sha256=sha(asset), export_sources=sources, control_receipt_sha256=sha(HERE / 'head-controls.json'),
        f3_audit_sha256=sha(evidence / 'audit.json'), reference_sources=reference_sources,
        f3_freeze_sha256=sha(evidence / 'ranking-freeze.json'), opened_manifest_sha256=sha(root / 'manifest.json'),
        molecules=1280, candidate_scores=compared,
        exact_per_fold_score_parity=True, score_reference='independent replay of archived model equation, not stored score arrays',
        exact_full_ordering_parity=True, exact_archived_rr_parity=True,
        empty_candidate_queries=int(np.count_nonzero(lengths == 0)),
        original_oof_mrr=float(np.mean(list(all_rr.values()))), original_oof_top1=sum(v == 1. for v in all_rr.values()),
        original_oof_score_is_not_deployment_ensemble_evaluation=True,
        ensemble_accuracy_evaluated=False, holdout_sealed=True, reservation_sha256=RESERVATION, folds=receipts)
    write_once(HERE / 'head-export-audit.json', audit)
    write_once(HERE / 'head-assets.json', dict(schema=1, assets={'baseline_heads.json': sha(asset)},
        portable_files=['baseline_head.py', 'assets/baseline_heads.json'],
        scorer_sha256=sha(HERE / 'baseline_head.py'), audit_sha256=sha(HERE / 'head-export-audit.json'),
        contains_raw_identities=False, contains_labels=False, contains_measurements=False))
    print(json.dumps(dict(pass_all=True, heads=5, features=8, queries=1280, candidate_scores=compared,
                         asset_sha256=sha(asset), original_oof_mrr=audit['original_oof_mrr'],
                         ensemble_accuracy_evaluated=False, seconds=time.perf_counter() - started), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--work', type=Path, default=WORK)
    parser.add_argument('--cache', type=Path, default=CACHE)
    parser.add_argument('--f3', type=Path, default=F3)
    args = parser.parse_args()
    main(args.work, args.cache, args.f3)
