"""Frozen opened-development fingerprint comparison; fresh measurements are forbidden.

All solvers use the same folds, full candidate lists, baseline offsets and fitting
rules. This module loads only the old audited development bank and the new
label-blind fingerprint bank. No feature construction or solver search occurs here.
"""
from __future__ import annotations

import os
os.environ['OMP_NUM_THREADS'] = '2'
os.environ['OPENBLAS_NUM_THREADS'] = '2'
os.environ['MKL_NUM_THREADS'] = '2'
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
F3 = Path('C:/Users/nurdm/OneDrive/Documents/gigi/research/fragment_f3_20261207')
sys.path.insert(0, str(WORK))
import numpy as np
from casmi.bit_fit import Dataset
from casmi.evaluation import paired_interval
from casmi.rank_certified import RankProblem
from casmi.rank_study import assert_partition
from scripts.run_fragment_f2 import offsets

METHODS = ('greedy', 'voracity', 'milp')
PENALTIES = (.1, 1., 10.)
RESERVATION = 'a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
VARIANTS = ('rich', 'fingerprint', 'identity_removed')
PIPELINES = tuple(f'{m}_{v}' for m in METHODS for v in VARIANTS) + ('no_edges_rich', 'no_edges_fingerprint')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def jsonable(value):
    if isinstance(value, np.ndarray): return value.tolist()
    if isinstance(value, np.generic): return value.item()
    if isinstance(value, dict): return {k: jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [jsonable(v) for v in value]
    return value


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(jsonable(value), indent=2, allow_nan=False) + '\n', encoding='utf-8')
    temporary.replace(path)


def validate_partition(training, external, inner, fresh):
    assert_partition(set(training), set(external), set(inner), set(fresh))


def candidate_matrix(rich, fingerprint, view):
    rich = np.asarray(rich, dtype=float)
    fingerprint = np.asarray(fingerprint, dtype=float)
    require(rich.ndim == 2 and rich.shape[1] == 38 and np.isfinite(rich).all(), 'finite candidate-by-38 rich features required')
    require(fingerprint.ndim == 2 and len(fingerprint) == len(rich) and fingerprint.shape[1] > 0
            and np.isfinite(fingerprint).all(), 'finite aligned candidate fingerprint required')
    if view == 'rich':
        return np.array(rich, copy=True, order='C')
    require(view == 'fingerprint', 'unknown feature view')
    return np.ascontiguousarray(np.column_stack((rich, fingerprint)))


def validate_layout(data, matrix, available):
    require(len(data.groups) == len(data.lengths) == len(available), 'query layout differs')
    require(all(len(g['candidates']) == int(n) for g, n in zip(data.groups, data.lengths)), 'full candidate layout differs')
    require(all(len(g['candidates']) == len(set(g['candidates'])) for g in data.groups), 'duplicate candidate identities')
    require(len(matrix) == int(data.starts[-1]) == len(data.baseline), 'full candidate row count differs')
    require(np.isfinite(matrix).all(), 'finite feature matrix required')


def center_and_scale(data, matrix, training, available):
    validate_layout(data, matrix, available)
    x = np.array(matrix, copy=True, dtype=float, order='K')
    for i in range(len(data.groups)):
        start, end = data.starts[i:i+2]
        if end > start: x[start:end] -= x[start:end].mean(axis=0)
        if not available[i]: x[start:end] = 0.
    ids = [i for i in training if available[i] and data.lengths[i] > 0]
    scale = np.ones(x.shape[1])
    if ids:
        mean = np.mean([np.mean(x[data.starts[i]:data.starts[i+1]]**2, axis=0) for i in ids], axis=0)
        scale = np.maximum(np.sqrt(mean), 1e-6)
    return x / scale, scale


def fit_rank(data, matrix, offset, training, external, available, penalty):
    require(not set(training) & set(external), 'ranking training/external overlap')
    require(np.isfinite(penalty) and penalty > 0, 'positive finite regularization required')
    available = np.asarray(available, dtype=bool)
    x, scale = center_and_scale(data, matrix, training, available)
    ids = [i for i in training if available[i] and data.lengths[i] > 1 and data.groups[i]['key'] in data.groups[i]['candidates']]
    if not ids:
        return dict(coefficients=np.zeros(x.shape[1]), scale=scale, scores=offset.copy(), certificate=None, training_ids=[])
    rows = data.rows(ids)
    starts = np.r_[0, np.cumsum(data.lengths[ids])[:-1]]
    truth = np.array([s + data.groups[i]['candidates'].index(data.groups[i]['key']) for s, i in zip(starts, ids)])
    require(np.isfinite(offset[rows]).all(), 'training baseline offset is missing')
    problem = RankProblem(x[rows], offset[rows], starts, truth, penalty)
    fitted = problem.fit(range(x.shape[1]))
    scores = offset.copy()
    targets = data.rows(external)
    require(np.isfinite(offset[targets]).all(), 'external baseline offset is missing')
    scores[targets] += x[targets] @ fitted.coefficients
    for i in external:
        if not available[i]:
            scores[data.starts[i]:data.starts[i+1]] = offset[data.starts[i]:data.starts[i+1]]
    return dict(coefficients=fitted.coefficients, scale=scale, scores=scores,
                certificate=problem.certificates[fitted.support], training_ids=ids)


def predict_saved(data, matrix, offset, external, available, model):
    validate_layout(data, matrix, available)
    if model['zero']:
        return offset.copy()
    x = np.array(matrix, copy=True, dtype=float, order='K')
    for i, (start, end) in enumerate(zip(data.starts[:-1], data.starts[1:])):
        if end > start: x[start:end] -= x[start:end].mean(axis=0)
        if not available[i]: x[start:end] = 0.
    x /= np.asarray(model['scale'])
    scores = offset.copy()
    rows = data.rows(external)
    scores[rows] += x[rows] @ np.asarray(model['coefficients'])
    for i in external:
        if not available[i]:
            start, end = data.starts[i:i+2]
            scores[start:end] = offset[start:end]
    return scores


def choose(options):
    require(bool(options) and all(np.isfinite(o['mrr']) for o in options), 'finite inner validation scores required')
    return max(options, key=lambda o: (o['mrr'], o['zero'], o.get('penalty', 0)))


def evaluate_full_candidates(data, scores, ids):
    require(len(scores) == int(data.starts[-1]), 'full candidate score count differs')
    require(all(len(g['candidates']) == int(n) for g, n in zip(data.groups, data.lengths)), 'full candidate layout differs')
    require(np.isfinite(scores[data.rows(ids)]).all(), 'finite external candidate scores required')
    return data.scores(scores, ids)


def score_digest(scores):
    return hashlib.sha256(np.asarray(scores, dtype='<f8').tobytes()).hexdigest()


def trial(data, matrix, offset, training, external, available, penalty):
    fitted = fit_rank(data, matrix, offset, training, external, available, penalty)
    rows = data.rows(external)
    rr = evaluate_full_candidates(data, fitted['scores'], external)
    model = dict(zero=False, penalty=penalty, kappa=.5, feature_dimension=matrix.shape[1],
        mrr=float(np.mean(list(rr.values()))), rr=rr, coefficients=fitted['coefficients'],
        scale=fitted['scale'], certificate=fitted['certificate'], training_ids=fitted['training_ids'],
        external_ids=external, candidate_scores_sha256=score_digest(fitted['scores'][rows]))
    replay = predict_saved(data, matrix, offset, external, available, model)
    require(score_digest(replay[rows]) == model['candidate_scores_sha256'], 'fitted head replay drift')
    require(evaluate_full_candidates(data, replay, external) == rr, 'fitted ranks replay drift')
    for i in external:
        if not available[i]:
            start, end = data.starts[i:i+2]
            require(score_digest(replay[start:end]) == score_digest(offset[start:end]), 'baseline fallback changed')
    return jsonable(model)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_inputs(bank):
    # The established admission gate checks hashes and the reservation boundary
    # before its opened development arrays are loaded. No fresh measurement path
    # is reachable from this runner.
    bank = Path(bank)
    census_path, freeze_path = bank / 'census.json', bank / 'feature-freeze.json'
    census, feature_freeze = read(census_path), read(freeze_path)
    require(census['feature_freeze_sha256'] == sha(freeze_path), 'fingerprint freeze hash differs')
    require(census['feature_names'] == feature_freeze['feature_names'], 'fingerprint schema differs')
    require(census['queries'] == len(census['records']) == 1280, 'fingerprint record count differs')
    require(feature_freeze['sources'] and feature_freeze['controls_sha256'], 'fingerprint provenance absent')
    for name, digest in feature_freeze['sources'].items():
        require(sha(HERE / name) == digest, 'fingerprint source changed: ' + name)
    for name, digest in feature_freeze['controls_sha256'].items():
        require(sha(HERE / name) == digest, 'fingerprint control receipt changed: ' + name)
        control = read(HERE / name)
        require(control.get('baseline_pass') is True and control.get('restored_pass') is True, 'fingerprint intact/restored controls failed')
        require(control.get('mutants') and all(r.get('killed') is True for r in control['mutants'].values()), 'fingerprint mutant survived')
        require(control.get('sources'), 'fingerprint control sources absent')
        for source, expected in control['sources'].items():
            require(sha(HERE / source) == expected, 'fingerprint control source changed: ' + source)
    gate = load_module('fingerprint_prior_f3_admission', F3 / 'run_energy_ranking.py')
    admission = gate.preflight(F3 / 'energy-v2')
    prior = load_module('fingerprint_prior_f3_ranking', F3 / 'run_ranking.py')
    data, base, old, available, fresh, old_inputs = prior.load_inputs(F3 / 'energy-v2')
    require(census['queries'] == len(data.groups) == 1280, 'fingerprint cohort count differs')
    require(feature_freeze['inputs']['energy_census_sha256'] == old_inputs['census_sha256'], 'fingerprint energy census differs')
    require(feature_freeze['inputs']['energy_freeze_sha256'] == old_inputs['feature_freeze_sha256'], 'fingerprint energy freeze differs')
    require(feature_freeze['inputs']['reservation_sha256'] == RESERVATION, 'fingerprint reservation differs')
    width = len(census['feature_names'])
    require(width == 14 and len(set(census['feature_names'])) == width, 'invalid fingerprint schema')
    expected_keys = METHODS + ('no_edges',) + tuple(m + '_identity_removed' for m in METHODS)
    vectors = {m: [] for m in expected_keys}
    for i, (group, record) in enumerate(zip(data.groups, census['records'])):
        require(record['index'] == i and record['key'] == group['key'], 'fingerprint query order differs')
        require(record['candidates'] == len(group['candidates']), 'fingerprint full candidates differ')
        require(bool(record['common_spectra'] > 0) == bool(available[i]), 'fingerprint availability differs')
        require(record['feature_freeze_sha256'] == sha(freeze_path), 'query fingerprint freeze differs')
        path = Path(bank) / record.get('file', f'queries/{i:04d}.npz')
        require(path.resolve().is_relative_to(Path(bank).resolve()), 'fingerprint path escaped bank')
        require(sha(path) == record['features_sha256'], 'fingerprint bytes changed')
        with np.load(path, allow_pickle=False) as values:
            for key in expected_keys:
                array = np.asarray(values[key], dtype=float)
                require(array.shape == (len(group['candidates']), width) and np.isfinite(array).all(), 'fingerprint shape/value differs')
                vectors[key].append(array)
    require(len(census['records']) == len(data.groups), 'extra fingerprint queries')
    vectors = {key: np.concatenate(rows) for key, rows in vectors.items()}
    matrices = {}
    for method in METHODS + ('no_edges',):
        rich = old[method + '_rich']
        matrices[method + '_rich'] = candidate_matrix(rich, vectors[method], 'rich')
        matrices[method + '_fingerprint'] = candidate_matrix(rich, vectors[method], 'fingerprint')
        if method != 'no_edges':
            matrices[method + '_identity_removed'] = candidate_matrix(rich, vectors[method + '_identity_removed'], 'fingerprint')
    matrices = {name: matrices[name] for name in PIPELINES}
    for matrix in matrices.values(): validate_layout(data, matrix, available)
    inputs = dict(old_admission=admission, old_inputs=old_inputs, fingerprint_census_sha256=sha(census_path),
        fingerprint_feature_freeze_sha256=census['feature_freeze_sha256'], feature_names=census['feature_names'],
        source_modules={name: sha(WORK / name) for name in ('casmi/rank_certified.py', 'casmi/rank_voracity.py',
            'casmi/bit_fit.py', 'casmi/ranking.py', 'casmi/evaluation.py', 'scripts/run_fragment_f2.py')})
    return data, base, matrices, available, fresh, inputs


def freeze(output, inputs, matrices):
    controls = read(HERE / 'ranking-controls.json')
    require(controls['baseline_pass'] and controls['restored_pass'], 'ranking controls not green')
    require(controls['mutants'] and all(x['killed'] for x in controls['mutants'].values()), 'ranking mutant survived')
    for name, digest in controls['sources'].items(): require(sha(HERE / name) == digest, 'ranking controls stale')
    record = dict(schema=1, inputs=inputs, source_sha256={name: sha(HERE / name) for name in
        ('ranking.py', 'test_ranking.py', 'ranking_controls.py', 'PROTOCOL.md')},
        ranking_controls_sha256=sha(HERE / 'ranking-controls.json'),
        config=dict(pipelines=PIPELINES, penalties=PENALTIES, kappa=.5, matrix_widths={k: v.shape[1] for k, v in matrices.items()},
            selection='inner-only MRR, zero B0 correction wins ties, then stronger penalty',
            primary='voracity_fingerprint minus voracity_rich',
            representation_success='primary lower interval > 0 and voracity_fingerprint minus baseline lower interval > 0',
            relationship_claim='also lower intervals > 0 against no_edges_fingerprint and voracity_identity_removed',
            intervals='2000 paired molecule draws, seed 628431; conditional exploratory development evidence',
            holdout_sealed=True, no_submission=True, full_original_candidate_lists=True))
    record = jsonable(record)
    path = Path(output) / 'ranking-freeze.json'
    if path.exists(): require(read(path) == record, 'ranking freeze changed')
    else: write(path, record)
    return sha(path)


def paired_report(first, second):
    result = paired_interval(first, second, seed=628431, draws=2000)
    delta = np.array([first[k] - second[k] for k in sorted(first)])
    result.update(better=int((delta > 0).sum()), worse=int((delta < 0).sum()), equal=int((delta == 0).sum()))
    return result


def run(bank, output, freeze_only=True):
    started = time.perf_counter()
    data, base, matrices, available, fresh, inputs = load_inputs(bank)
    ranking_hash = freeze(output, inputs, matrices)
    if freeze_only:
        print('Fingerprint ranking frozen; no actual development fit performed', flush=True)
        return
    index = {g['key']: i for i, g in enumerate(data.groups)}
    all_scores = {name: {} for name in ('baseline',) + PIPELINES}
    results = []
    for fold in range(5):
        prior = read(WORK / f'evidence/ranking-development-v2/fold-{fold}.json')
        validate_partition(prior['train'], prior['test'], prior['inner_validation'], fresh)
        training = [index[k] for k in prior['train']]
        external = [index[k] for k in prior['test']]
        hold = [index[k] for k in prior['inner_validation']]
        fitting = [i for i in training if i not in set(hold)]
        inner = offsets(data, base, prior['inner_stage'], fitting, hold)
        outer = offsets(data, base, prior['outer_stage'], training, external)
        inner_rr = evaluate_full_candidates(data, inner, hold)
        outer_rr = evaluate_full_candidates(data, outer, external)
        destination = Path(output) / f'fold-{fold}.json'
        if destination.exists():
            result = read(destination)
            require(result['ranking_freeze_sha256'] == ranking_hash, 'checkpoint freeze differs')
            require(result['training'] == training and result['external'] == external and result['inner_validation'] == hold, 'checkpoint split differs')
        else:
            result = dict(fold=fold, training=training, external=external, inner_validation=hold,
                inner_options={}, choices={}, outer_models={}, scores={'baseline': outer_rr}, ranking_freeze_sha256=ranking_hash)
        for name in PIPELINES:
            matrix = matrices[name]
            if name not in result['outer_models']:
                options = [dict(zero=True, mrr=float(np.mean(list(inner_rr.values()))), rr=inner_rr)]
                for penalty in PENALTIES: options.append(trial(data, matrix, inner, fitting, hold, available, penalty))
                selected = choose(options)
                result['inner_options'][name] = options
                result['choices'][name] = {k: v for k, v in selected.items() if k in ('zero', 'penalty', 'kappa', 'mrr')}
                if selected['zero']:
                    model = dict(zero=True, rr=outer_rr, external_ids=external, candidate_scores_sha256=score_digest(outer[data.rows(external)]))
                else:
                    model = trial(data, matrix, outer, training, external, available, selected['penalty'])
                result['outer_models'][name] = model
                result['scores'][name] = model['rr']
                write(destination, result)
                print(f'Fingerprint fold {fold} {name}: {result["choices"][name]}, external MRR={np.mean(list(model["rr"].values())):.9f}', flush=True)
            model = result['outer_models'][name]
            replay = predict_saved(data, matrix, outer, external, available, model)
            require(score_digest(replay[data.rows(external)]) == model['candidate_scores_sha256'], 'checkpoint score replay drift')
            require(evaluate_full_candidates(data, replay, external) == model['rr'] == result['scores'][name], 'checkpoint rank replay drift')
            for i in external:
                if not available[i]:
                    start, end = data.starts[i:i+2]
                    require(score_digest(replay[start:end]) == score_digest(outer[start:end]), 'checkpoint fallback changed')
        results.append(result)
        for name in all_scores:
            require(not all_scores[name].keys() & result['scores'][name].keys(), 'outer folds overlap')
            all_scores[name].update(result['scores'][name])
    require(all(len(rr) == 1280 for rr in all_scores.values()), 'incomplete outer evaluation')
    rich_parity = []
    for result in results:
        archived = read(F3 / f'energy-v2/evidence-replay-v2/fold-{result["fold"]}.json')
        require(result['scores']['baseline'] == archived['scores']['baseline'], 'archived baseline ranks changed')
        for method in METHODS + ('no_edges',):
            name = method + '_rich'
            require(result['scores'][name] == archived['scores'][name], 'archived rich comparator ranks changed: ' + name)
            require(result['choices'][name] == archived['choices'][name], 'archived rich comparator choice changed: ' + name)
            rich_parity.append(dict(fold=result['fold'], method=name, reciprocal_ranks_and_choice_exact=True))
    write(Path(output) / 'rich-parity.json', dict(comparators=len(rich_parity), checks=rich_parity))
    pairs = set()
    for method in METHODS:
        active = method + '_fingerprint'
        for baseline in ('baseline', method + '_rich', method + '_identity_removed', 'no_edges_fingerprint'):
            pairs.add((active, baseline))
    pairs.update([('voracity_fingerprint', 'greedy_fingerprint'), ('voracity_fingerprint', 'milp_fingerprint'),
                  ('voracity_fingerprint', 'milp_rich'), ('no_edges_fingerprint', 'no_edges_rich')])
    comparisons = {f'{a}_minus_{b}': paired_report(all_scores[a], all_scores[b]) for a, b in sorted(pairs)}
    lower = lambda reference: comparisons['voracity_fingerprint_minus_' + reference]['interval'][0]
    summary = dict(scope='already-opened development; conditional exploratory intervals, not fresh confirmation or Kaggle score',
        ranking_freeze_sha256=ranking_hash, molecules=1280, available_queries=int(available.sum()),
        baseline_fallback_queries=int((~available).sum()),
        mrr={k: float(np.mean(list(v.values()))) for k, v in all_scores.items()},
        top1={k: sum(x == 1 for x in v.values()) for k, v in all_scores.items()}, comparisons=comparisons,
        primary='voracity_fingerprint_minus_voracity_rich',
        representation_gate=lower('voracity_rich') > 0 and lower('baseline') > 0,
        relationship_gate=all(lower(ref) > 0 for ref in ('voracity_rich', 'baseline', 'no_edges_fingerprint', 'voracity_identity_removed')),
        search_advantage_gate=lower('greedy_fingerprint') > 0,
        zero_selections={name: sum(result['choices'][name]['zero'] for result in results) for name in PIPELINES},
        fitted_head_replays=5*len(PIPELINES), reservation_sha256=RESERVATION, holdout_sealed=True,
        archived_rich_comparator_reciprocal_ranks_and_choices_exact=True,
        wall_seconds=time.perf_counter()-started)
    write(Path(output) / 'results.json', summary)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--bank', type=Path, default=HERE / 'local-work/bank-v1')
    parser.add_argument('--output', type=Path, default=HERE / 'local-work/ranking-v1')
    parser.add_argument('--run', action='store_true', help='Execute frozen development fits; omitted means freeze only.')
    args = parser.parse_args()
    run(args.bank.resolve(), args.output.resolve(), freeze_only=not args.run)
