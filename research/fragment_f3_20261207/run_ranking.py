"""Frozen F3 development comparison; never opens fresh holdout measurements.

All assignment methods use the same folds, offsets, listwise fitting, penalty
grid, zero option and candidate universe. Source/feature hashes freeze before
the first fit. This is a development study, not an inference/submission script.
"""
from __future__ import annotations

import os
os.environ['OMP_NUM_THREADS'] = '2'
os.environ['OPENBLAS_NUM_THREADS'] = '2'
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric/voracity-casmi26'
sys.path.insert(0, str(WORK))
import numpy as np
import pandas as pd
from scipy import sparse
from casmi.bit_fit import Dataset
from casmi.evaluation import paired_interval
from casmi.f2_fragment_rank import center_and_scale, fit_rank, choose
from casmi.rank_study import assert_partition
from scripts.run_fragment_f2 import offsets

METHODS = ('greedy', 'voracity', 'milp', 'no_edges')
VIEWS = ('mean', 'rich', 'rich_noenergy')
PENALTIES = (.1, 1., 10.)
KAPPA = .5
RICH_WIDTH = 38
B1_INDICES = tuple(range(4)) + tuple(range(12, 16)) + tuple(range(24, 28)) + (36, 37)
RESERVATION = 'a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def jsonable(value):
    if isinstance(value, np.ndarray): return value.tolist()
    if isinstance(value, np.generic): return value.item()
    if isinstance(value, dict): return {str(k): jsonable(v) for k, v in value.items()}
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


def candidate_matrix(rich, view, unary=False):
    """Use identical transforms for every solver; never select from labels."""
    matrix = np.asarray(rich, dtype=float)
    if matrix.ndim != 2 or matrix.shape[1] != RICH_WIDTH or not np.isfinite(matrix).all():
        raise ValueError('finite candidate-by-38 rich features required')
    if view == 'mean':
        return matrix[:, :4 if unary else 8].copy()
    if view == 'rich_noenergy':
        matrix = matrix.copy()
        matrix[:, 24:38] = 0.
    elif view == 'rich':
        matrix = matrix.copy()
    else:
        raise ValueError('unknown representation')
    return matrix[:, B1_INDICES] if unary else matrix


def predict_saved(data, matrix, offset, external, available, model):
    """Replay a fitted head; no fitting and no training labels consulted."""
    if model['zero']:
        return offset.copy()
    x = np.asarray(matrix, dtype=float).copy()
    for i, (start, end) in enumerate(zip(data.starts[:-1], data.starts[1:])):
        if end > start: x[start:end] -= x[start:end].mean(axis=0)
        if not available[i]: x[start:end] = 0.
    x /= np.asarray(model['scale'])
    scores = offset.copy()
    rows = data.rows(external)
    scores[rows] += x[rows] @ np.asarray(model['coefficients'])
    # Unavailable is not a measured zero. Preserve exact baseline output.
    for i in external:
        if not available[i]:
            start, end = data.starts[i:i + 2]
            scores[start:end] = offset[start:end]
    return scores


def score_digest(values):
    return hashlib.sha256(np.asarray(values, dtype='<f8').tobytes()).hexdigest()


def trial(data, matrix, offset, train, external, available, penalty):
    fitted = fit_rank(data, matrix, offset, train, external, available, penalty)
    scores = fitted['scores']
    rows = data.rows(external)
    rr = data.scores(scores, external)
    model = dict(zero=False, penalty=penalty, kappa=KAPPA,
                 feature_dimension=matrix.shape[1], mrr=float(np.mean(list(rr.values()))),
                 rr=rr, coefficients=fitted['coefficients'], scale=fitted['scale'],
                 certificate=fitted['certificate'], training_ids=fitted['training_ids'],
                 external_ids=external, candidate_scores_sha256=score_digest(scores[rows]))
    replay = predict_saved(data, matrix, offset, external, available, model)
    assert score_digest(replay[rows]) == model['candidate_scores_sha256'], 'fitted head replay drift'
    assert data.scores(replay, external) == rr
    for i in external:
        if not available[i]:
            start, end = data.starts[i:i + 2]
            assert score_digest(scores[start:end]) == score_digest(offset[start:end]), 'fallback changed'
    return jsonable(model)


def load_inputs(bank):
    """Identity guards precede measurement reads; only opened cache is allowed."""
    original = WORK / 'evidence/fragment-f2'
    old_freeze = read(original / 'feature-freeze.json')
    for path, digest in old_freeze['sources'].items():
        assert sha(WORK / path) == digest, ('frozen F2 source changed', path)
    for fold, digest in old_freeze['prior_folds'].items():
        assert sha(WORK / f'evidence/ranking-development-v2/fold-{fold}.json') == digest
    reservation = WORK / 'evidence/bit-holdout/reservation.csv'
    assert sha(reservation) == RESERVATION, 'reservation seal changed'
    fresh = set(pd.read_csv(reservation).official_key)
    root = CACHE / 'bits-v1/development'
    manifest = read(root / 'manifest.json')
    groups = read(root / 'groups.json')
    if fresh & {g['key'] for g in groups}:
        raise ValueError('fresh identity exposure')
    for name in ('groups.json', 'layout.npz', 'base8.npz'):
        assert sha(root / name) == manifest['files'][name]
    layout = np.load(root / 'layout.npz', allow_pickle=False)
    data = Dataset(groups, layout['lengths'], layout['baseline'])
    base = sparse.load_npz(root / 'base8.npz')
    census_path = bank / 'full-census.json'
    freeze_path = bank / 'full-feature-freeze.json'
    query_root = bank / 'cache/full/queries'
    census = read(census_path)
    assert census['queries'] == len(groups) == 1280
    assert census['feature_freeze_sha256'] == sha(freeze_path)
    feature_freeze = read(freeze_path)
    assert feature_freeze['mode'] == 'full' and feature_freeze['kappa'] == KAPPA
    assert tuple(feature_freeze['methods']) == METHODS
    for path, digest in feature_freeze['source_files'].items():
        source = Path(path)
        if not source.is_absolute(): source = HERE / source
        assert sha(source) == digest, ('F3 feature source changed', path)
    previous = read(original / 'common-spectrum-census.json')
    banks = {m: [] for m in METHODS}
    available = []
    for i, (group, record, old) in enumerate(zip(groups, census['records'], previous['records'])):
        assert record['index'] == old['index'] == i
        assert record['key'] == old['key'] == group['key']
        assert record['candidates'] == len(group['candidates']) == old['candidates']
        assert record['common_spectra'] == old['common_spectra'], 'common spectrum cohort changed'
        available.append(record['common_spectra'] > 0)
        assert record['feature_freeze_sha256'] == sha(freeze_path)
        path = query_root / f'{i:04d}.npz'
        assert sha(path) == record['features_sha256'], ('feature hash changed', i)
        with np.load(path, allow_pickle=False) as values:
            for method in METHODS:
                rich = values[method]
                assert rich.shape == (len(group['candidates']), RICH_WIDTH)
                assert np.isfinite(rich).all()
                if method + '_mean' in values:
                    np.testing.assert_allclose(rich[:, :8], values[method + '_mean'], rtol=1e-12, atol=1e-12)
                banks[method].append(rich)
    banks = {m: np.concatenate(rows, axis=0) for m, rows in banks.items()}
    available = np.asarray(available, dtype=bool)
    matrices = {}
    for method, rich in banks.items():
        np.testing.assert_allclose(rich[:, B1_INDICES], banks['greedy'][:, B1_INDICES], rtol=1e-12, atol=1e-12)
        for view in VIEWS:
            matrices[f'{method}_{view}'] = candidate_matrix(rich, view)
    for view in VIEWS:
        matrices[f'b1_{view}'] = candidate_matrix(banks['greedy'], view, unary=True)
    inputs = dict(census_sha256=sha(census_path), feature_freeze_sha256=sha(freeze_path),
                  opened_inputs={name: sha(root / name) for name in ('groups.json', 'layout.npz', 'base8.npz')},
                  reservation_sha256=sha(reservation), original_f2_freeze_sha256=sha(original / 'feature-freeze.json'),
                  prior_folds=old_freeze['prior_folds'])
    return data, base, matrices, available, fresh, inputs


def freeze(output, inputs, matrices):
    source_files = ['run_ranking.py', 'test_ranking.py', 'check_ranking_controls.py', 'features.py', 'test_features.py']
    record = dict(inputs=inputs, sources={name: sha(HERE / name) for name in source_files},
                  config=dict(kappa=KAPPA, penalties=PENALTIES, views=VIEWS,
                              matrix_widths={name: matrix.shape[1] for name, matrix in matrices.items()},
                              selection='inner MRR; zero wins ties then larger penalty',
                              uncertainty='2000 paired molecule draws, seed 628431; conditional development intervals',
                              cohort='all 1280 opened molecules, unchanged full candidate lists',
                              primary_comparisons='rich vs own mean; rich vs B1 rich; V rich vs G/MILP rich',
                              energy_ablation='zero rich columns 24:38 before identical fitting',
                              no_test_or_fresh_measurements=True))
    expected = jsonable(record)
    path = output / 'ranking-freeze.json'
    if path.exists():
        assert read(path) == expected, 'ranking freeze changed; refuse to reuse scores'
    else:
        write(path, expected)
    return sha(path)


def paired_report(first, second):
    report = paired_interval(first, second)
    delta = np.array([first[k] - second[k] for k in sorted(first)])
    report.update(better=int((delta > 0).sum()), worse=int((delta < 0).sum()), equal=int((delta == 0).sum()))
    return report


def run(bank, output, freeze_only=False):
    data, base, matrices, available, fresh, inputs = load_inputs(bank)
    ranking_hash = freeze(output, inputs, matrices)
    if freeze_only:
        print('F3 ranking inputs frozen; no fitting performed', flush=True)
        return
    names = tuple(matrices)
    all_scores = {m: {} for m in ('baseline',) + names}
    index = {g['key']: i for i, g in enumerate(data.groups)}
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
        inner_rr, outer_rr = data.scores(inner, hold), data.scores(outer, external)
        dest = output / f'fold-{fold}.json'
        if dest.exists():
            result = read(dest)
            assert result['ranking_freeze_sha256'] == ranking_hash
            assert result['training'] == training and result['external'] == external and result['inner_validation'] == hold
        else:
            result = dict(fold=fold, training=training, external=external, inner_validation=hold,
                          inner_options={}, choices={}, outer_models={}, scores={'baseline': outer_rr},
                          ranking_freeze_sha256=ranking_hash)
        began = time.perf_counter()
        for name in names:
            matrix = matrices[name]
            if name not in result['outer_models']:
                options = [dict(zero=True, mrr=float(np.mean(list(inner_rr.values()))), rr=inner_rr)]
                for penalty in PENALTIES:
                    options.append(trial(data, matrix, inner, fitting, hold, available, penalty))
                selected = choose(options)
                result['inner_options'][name] = options
                result['choices'][name] = {k: v for k, v in selected.items() if k in ('zero', 'penalty', 'kappa', 'mrr')}
                if selected['zero']:
                    model = dict(zero=True, rr=outer_rr, external_ids=external,
                                 candidate_scores_sha256=score_digest(outer[data.rows(external)]))
                else:
                    model = trial(data, matrix, outer, training, external, available, selected['penalty'])
                result['outer_models'][name] = model
                result['scores'][name] = model['rr']
                result['seconds_this_session'] = time.perf_counter() - began
                write(dest, result)
                print(f'F3 fold {fold} {name}: {result["choices"][name]}, external MRR={np.mean(list(model["rr"].values())):.9f}', flush=True)
            model = result['outer_models'][name]
            replay = predict_saved(data, matrix, outer, external, available, model)
            assert score_digest(replay[data.rows(external)]) == model['candidate_scores_sha256']
            assert data.scores(replay, external) == model['rr'] == result['scores'][name]
            for i in external:
                if not available[i]:
                    a, b = data.starts[i:i + 2]
                    assert score_digest(replay[a:b]) == score_digest(outer[a:b])
        results.append(result)
        for name in all_scores:
            assert not all_scores[name].keys() & result['scores'][name].keys()
            all_scores[name].update(result['scores'][name])
    assert all(len(rr) == 1280 for rr in all_scores.values())
    comparisons = {}
    pairs = set()
    for method in METHODS:
        rich = method + '_rich'
        for reference in ('baseline', 'b1_rich', method + '_mean', method + '_rich_noenergy', 'no_edges_rich'):
            if rich != reference: pairs.add((rich, reference))
    for method in ('greedy', 'milp'):
        pairs.add(('voracity_rich', method + '_rich'))
    pairs.update([('b1_rich', 'baseline'), ('b1_rich', 'b1_mean'), ('b1_rich', 'b1_rich_noenergy')])
    for first, second in sorted(pairs):
        comparisons[f'{first}_minus_{second}'] = paired_report(all_scores[first], all_scores[second])
    summary = dict(scope='opened development five-fold comparison; no fresh confirmation or Kaggle test access',
                   ranking_freeze_sha256=ranking_hash, molecules=1280,
                   available_queries=int(available.sum()), baseline_fallback_queries=int((~available).sum()),
                   kappa=KAPPA, mrr={m: float(np.mean(list(rr.values()))) for m, rr in all_scores.items()},
                   top1={m: sum(v == 1 for v in rr.values()) for m, rr in all_scores.items()},
                   comparisons=comparisons,
                   zero_selections={m: sum(r['choices'][m]['zero'] for r in results) for m in names},
                   fitted_head_replays=5 * len(names), holdout_sealed=True, reservation_sha256=RESERVATION,
                   representation_gate={m: all(comparisons[f'{m}_rich_minus_{r}']['interval'][0] > 0
                                             for r in ('baseline', 'b1_rich', m + '_mean'))
                                        for m in ('greedy', 'voracity', 'milp')},
                   energy_gate={m: comparisons[f'{m}_rich_minus_{m}_rich_noenergy']['interval'][0] > 0
                                for m in ('greedy', 'voracity', 'milp')})
    write(output / 'results.json', summary)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--bank', type=Path, default=HERE)
    parser.add_argument('--output', type=Path, default=HERE / 'evidence')
    parser.add_argument('--freeze-only', action='store_true')
    args = parser.parse_args()
    run(args.bank.resolve(), args.output.resolve(), args.freeze_only)
