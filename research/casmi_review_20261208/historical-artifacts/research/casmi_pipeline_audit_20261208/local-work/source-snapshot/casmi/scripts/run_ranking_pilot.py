"""Fit on train, select on validation, freeze, then score the locked test once."""
import hashlib
import itertools
import argparse
import json
import os
import sys
import time
from pathlib import Path
os.environ['OMP_NUM_THREADS'] = '4'
os.environ['OPENBLAS_NUM_THREADS'] = '4'
import numpy as np
from sklearn.linear_model import Ridge, ElasticNet
from lightgbm import LGBMRanker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from casmi.ranking import pair_rows, fit_scaler, stable_rank, independent_columns
from casmi.evaluation import molecule_scores, paired_interval, candidate_recall
from casmi.native import NativeEngine
CACHE = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric'
DATA = CACHE / 'voracity-casmi26/pilot-v1'
EVIDENCE = ROOT / 'evidence/ranking-pilot-v1'
INPUT_REPORT = ROOT / 'evidence/fold-holdout/feature-build.json'
REFERENCE = CACHE / 'biochar-next-measurement/source'
ENGINE = CACHE / 'gigi-voracity-runtime/target/release/gigi-stream.exe'
sys.path.insert(0, str(REFERENCE))
from experiments.voracity_dual.algorithm import PreparedDictionary, query


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def score_groups(groups, scores):
    truth, predictions, ranks = {}, {}, {}
    for group, values in zip(groups, scores):
        key = group['key']; truth[key] = key
        ranked = [group['candidates'][j] for j in stable_rank(values, group['candidates'])]
        predictions[key] = ranked[:25]
        ranks[key] = ranked.index(key) + 1 if key in ranked else None
    per = molecule_scores(truth, predictions)
    summary = dict(mrr25=float(np.mean(list(per.values()))),
                   top1=float(np.mean([r is not None and r <= 1 for r in ranks.values()])),
                   top5=float(np.mean([r is not None and r <= 5 for r in ranks.values()])),
                   top25=float(np.mean([r is not None and r <= 25 for r in ranks.values()])))
    return summary, per, predictions


def main(verify=False):
    start = time.perf_counter()
    reference_sha = sha(REFERENCE / 'experiments/voracity_dual/algorithm.py')
    if reference_sha != 'e404bc925fc3a9574e8718834fbe951f03d45ead3c80732e11a36dc14b2b775f':
        raise ValueError('Voracity reference source differs from the pinned implementation')
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    final_path = EVIDENCE / 'results.json'
    expected = json.loads(final_path.read_text()) if final_path.exists() else None
    if expected is not None and not verify:
        raise ValueError('final test already scored; retain the result, do not tune against it')
    input_report = json.loads(INPUT_REPORT.read_text())
    for filename, field in [('features.npz', 'features_sha256'), ('groups.json', 'groups_sha256')]:
        if sha(DATA / filename) != input_report[field]:
            raise ValueError(f'feature build checksum mismatch: {filename}')
    groups = json.loads((DATA / 'groups.json').read_text())
    with np.load(DATA / 'features.npz') as features:
        x = [features[f'x_{i}'] for i in range(len(groups))]
        base = [features[f'base_{i}'] for i in range(len(groups))]
    indices = {role: [i for i, g in enumerate(groups) if g['role'] == role] for role in ['train', 'validation', 'test']}
    # Freeze identical hard negatives for every learned baseline before fitting.
    training, train_group_sizes, train_labels, train_candidates = [], [], [], []
    for i in indices['train']:
        g = groups[i]
        if g['key'] not in g['candidates'] or len(g['candidates']) < 2:
            continue
        positive = g['candidates'].index(g['key'])
        ordered = stable_rank(base[i][:, 0], g['candidates'])
        negatives = [j for j in ordered if j != positive][:8]
        rows = [positive] + negatives
        training.append((x[i][rows], [True] + [False] * len(negatives)))
        train_candidates.append(dict(molecule=g['key'], candidates=[g['candidates'][j] for j in rows]))
        train_group_sizes.append(len(rows)); train_labels.extend([1] + [0] * len(negatives))
    pairx, y, owners = pair_rows(training)
    active = independent_columns(pairx)
    scale = fit_scaler(pairx[:, active])
    d = pairx[:, active] / scale
    assert len(d) <= 4096 and d.shape[1] <= 64
    normalized = [a[:, active] / scale for a in x]
    lgb_x = np.concatenate([a[:, active] / scale for a, _ in training])
    predictor = {}; fit_report = {}
    for j in range(8):
        predictor[f'single_{j}'] = [a[:, j] for a in base]
    predictor['fpnet_mean'] = predictor['single_0']
    predictor['fpnet_merged'] = predictor['single_3']
    null_rng = np.random.default_rng(628431)
    predictor['uniform_random'] = [null_rng.random(len(g['candidates'])) for g in groups]
    predictor['rank_fusion'] = []
    for g, a in zip(groups, base):
        fusion = np.zeros(len(a))
        for j in range(8):
            order = stable_rank(a[:, j], g['candidates'])
            for rank, item in enumerate(order, 1):
                fusion[item] += 1. / (60 + rank)
        predictor['rank_fusion'].append(fusion)
    py_prepared = PreparedDictionary.prepare(d)
    py_obs = py_prepared.project(y)
    with NativeEngine(ENGINE, DATA / 'engine-run') as engine:
        frame = engine.prepare(d, y)
        for method in ['forward', 'forward_swap', 'backward', 'hybrid', 'v2']:
            then = time.perf_counter()
            result = engine.query(frame, budget=min(4, d.shape[1]), method=method)
            py = query(py_prepared, py_obs, min(4, d.shape[1]), method)
            assert result['backward_status'] == py.backward_status, method
            if py.fit is None:
                assert result['support'] is None
                fit_report[method] = dict(status=result['backward_status'], comparable=False)
                continue
            if result['support'] != list(py.fit.support):
                raise AssertionError(f'GIGI/reference support mismatch for {method}')
            np.testing.assert_allclose(result['loss'], py.fit.loss, rtol=1e-8, atol=1e-8)
            np.testing.assert_allclose(result['coefficients'], py.fit.coefficients, rtol=1e-6, atol=1e-8)
            coef = np.zeros(d.shape[1]); coef[result['support']] = result['coefficients']
            predictor[method] = [a @ coef for a in normalized]
            fit_report[method] = dict(result=result, reference_parity=True,
                                     original_feature_indices=active[result['support']].tolist(),
                                     seconds_including_reference=time.perf_counter() - then)
        base_columns = np.flatnonzero(active < 8)
        reduced_d = d[:, base_columns]
        reduced_frame = engine.prepare(reduced_d, y)
        reduced = engine.query(reduced_frame, budget=min(4, len(base_columns)))
        coef = np.zeros(d.shape[1]); coef[base_columns[reduced['support']]] = reduced['coefficients']
        predictor['v2_no_context'] = [a @ coef for a in normalized]
        best_loss, best_support = float('inf'), None
        for size in range(min(4, len(base_columns)) + 1):
            for support in itertools.combinations(range(len(base_columns)), size):
                matrix = reduced_d[:, support]
                coefficients = np.linalg.lstsq(matrix, y, rcond=1e-12)[0]
                loss = float(np.linalg.norm(y - matrix @ coefficients) ** 2)
                if loss < best_loss - 1e-10:
                    best_loss, best_support = loss, support
        fit_report['v2_no_context'] = dict(result=reduced, exhaustive_base_loss=best_loss,
                                          exhaustive_base_support=list(best_support),
                                          note='Predeclared eight-base-feature optimization diagnostic, not full-feature optimum')
    for alpha in [.001, .1, 10.]:
        model = Ridge(alpha=alpha, fit_intercept=False).fit(d, y)
        predictor[f'ridge_{alpha}'] = [a @ model.coef_ for a in normalized]
    for alpha in [.0001, .001, .01]:
        model = ElasticNet(alpha=alpha, l1_ratio=.5, fit_intercept=False, max_iter=50000, tol=1e-8).fit(d, y)
        predictor[f'elastic_{alpha}'] = [a @ model.coef_ for a in normalized]
    common = dict(objective='lambdarank', n_estimators=200, learning_rate=.05,
                  min_child_samples=10, random_state=628431, n_jobs=4,
                  deterministic=True, force_col_wise=True, verbosity=-1)
    for leaves in [7, 15, 31]:
        model = LGBMRanker(num_leaves=leaves, **common)
        model.fit(lgb_x, np.array(train_labels), group=train_group_sizes)
        predictor[f'lambdarank_{leaves}'] = [model.predict(a) if len(a) else np.array([]) for a in normalized]
    # Shuffled training answers; same candidates and number of labels per group.
    rng = np.random.default_rng(628431)
    shuffled = []
    for a, truth in training:
        t = np.zeros(len(truth), bool); t[rng.integers(len(t))] = True
        shuffled.append((a, t))
    sx, sy, _ = pair_rows(shuffled)
    shuffled_coef = Ridge(alpha=.1, fit_intercept=False).fit(sx[:, active] / scale, sy).coef_
    predictor['shuffled_labels_ridge'] = [a @ shuffled_coef for a in normalized]
    vi = indices['validation']; vg = [groups[i] for i in vi]
    validation = {name: score_groups(vg, [scores[i] for i in vi])[0] for name, scores in predictor.items()}
    baseline_names = [n for n in predictor if n not in ['v2', 'v2_no_context', 'hybrid', 'backward', 'shuffled_labels_ridge', 'uniform_random']]
    winner = min(baseline_names, key=lambda n: (-validation[n]['mrr25'], n))
    selection = dict(strongest_baseline=winner, validation=validation, training_pairs=len(y),
                     training_molecules=len(training), active_features=active.tolist(),
                     scales=scale.tolist(), fit_report=fit_report,
                     groups_sha256=sha(DATA / 'groups.json'), features_sha256=sha(DATA / 'features.npz'),
                     protocol_sha256=sha(ROOT / 'docs/FOLD_SAFE_PROTOCOL.md'),
                     reference_sha256=reference_sha, engine_binary_sha256=sha(ENGINE),
                     script_sha256=sha(Path(__file__)))
    frozen = EVIDENCE / 'selection-before-test.json'
    serialized = json.dumps(selection, indent=2) + '\n'
    if frozen.exists():
        old = json.loads(frozen.read_text())
        for field in ['strongest_baseline', 'validation', 'training_pairs', 'training_molecules',
                      'active_features', 'scales', 'groups_sha256', 'features_sha256', 'protocol_sha256']:
            if old[field] != selection[field]:
                raise ValueError('frozen validation selection changed: ' + field)
    else:
        frozen.write_text(serialized)
    (EVIDENCE / 'training-candidates.json').write_text(json.dumps(train_candidates, indent=2) + '\n')
    print(f'Validation selected {winner}; opening locked test now', flush=True)
    ti = indices['test']; tg = [groups[i] for i in ti]
    test, per, predictions = {}, {}, {}
    for name, scores in predictor.items():
        test[name], per[name], predictions[name] = score_groups(tg, [scores[i] for i in ti])
    comparison = paired_interval(per['v2'], per[winner])
    result = dict(test=test, strongest_baseline=winner, primary_comparison=comparison,
                  improvement_supported=comparison['interval'][0] > 0,
                  candidate_recall=candidate_recall({g['key']: g['key'] for g in tg}, {g['key']: g['candidates'] for g in tg}),
                  test_molecules=len(tg), candidate_count_median=float(np.median([len(g['candidates']) for g in tg])),
                  test_without_spectra=sum(g['spectra'] == 0 for g in tg),
                  validation_freeze_sha256=sha(frozen), elapsed_seconds=time.perf_counter() - start,
                  ablations={name: paired_interval(per['v2'], per[name])
                             for name in ['forward', 'forward_swap', 'hybrid', 'v2_no_context']},
                  scope='Local fold-excluded FPNet pilot; not full Fox or an official Kaggle result')
    if expected is not None:
        for field in ['test', 'strongest_baseline', 'primary_comparison', 'candidate_recall', 'ablations']:
            if result[field] != expected[field]:
                raise AssertionError('reproduction differs from archived result: ' + field)
        print('Archived ranking results reproduced exactly.', flush=True)
        return
    final_path.write_text(json.dumps(result, indent=2) + '\n')
    (EVIDENCE / 'per-molecule-scores.json').write_text(json.dumps(per, indent=2) + '\n')
    (DATA / 'predictions.json').write_text(json.dumps(predictions))
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true', help='reproduce archived scores without replacing them')
    main(parser.parse_args().verify)
