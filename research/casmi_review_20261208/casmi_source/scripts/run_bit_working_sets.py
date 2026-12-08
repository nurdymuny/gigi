"""Actual native Voracity vs equal-budget selectors and shared-input baselines."""
import os
os.environ['OPENBLAS_NUM_THREADS'] = '4'
os.environ['OMP_NUM_THREADS'] = '4'
import hashlib
import json
import sys
import time
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge, ElasticNet
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from casmi.bit_fit import prepare_training, fit_correction, predict
from casmi.bit_geometry import screen, pair_problem
from casmi.native import NativeEngine
from casmi.evaluation import paired_interval
from scripts.run_bit_dense_gate import load, fold_order, sha, PENALTIES, CACHE
DEPS = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric'
REFERENCE = DEPS / 'biochar-next-measurement/source'
sys.path.insert(0, str(REFERENCE))
from experiments.voracity_dual.algorithm import PreparedDictionary, query
OUT = ROOT / 'evidence/bit-working-sets'
METHODS = ['forward', 'forward_swap', 'backward', 'hybrid', 'v2']
BUDGETS = [1, 2, 4]


def stage(engine, data, bits, ids, rule):
    columns = screen(data, bits, ids, rule)
    small = bits[:, columns].tocsr()
    beta = prepare_training(data, small, ids).beta
    problem = pair_problem(data, bits, ids, beta, columns)
    columns = problem['columns']; small = bits[:, columns].tocsr()
    frame = engine.prepare(problem['dictionary'], problem['target'])
    prepared = PreparedDictionary.prepare(problem['dictionary'])
    observation = prepared.project(problem['target'])
    assert problem['dictionary'].shape[0] <= 65
    np.testing.assert_allclose(problem['dictionary'].T @ problem['dictionary'], problem['source_gram'], atol=1e-10)
    np.testing.assert_allclose(problem['dictionary'].T @ problem['target'], problem['source_cross'], atol=1e-9)
    np.testing.assert_allclose(problem['target'] @ problem['target'], problem['source_norm_y'], rtol=1e-10)
    proposals = {}
    for method in METHODS:
        for budget in BUDGETS:
            native = engine.query(frame, budget=budget, method=method)
            py = query(prepared, observation, budget, method)
            assert native['backward_status'] == py.backward_status
            if py.fit is None:
                assert native['support'] is None
            else:
                assert native['support'] == list(py.fit.support), (method, budget, native, py)
                np.testing.assert_allclose(native['loss'], py.fit.loss, rtol=1e-8, atol=1e-8)
                np.testing.assert_allclose(native['coefficients'], py.fit.coefficients, rtol=1e-6, atol=1e-8)
            proposals[f'{method}:{budget}'] = native
    return dict(columns=columns, small=small, beta=beta, problem=problem, proposals=proposals,
                condition=prepared.condition, rank=prepared.rank)


def refit(data, staged, ids, support, penalty, cache):
    support = tuple(support or [])
    key = (support, penalty)
    if key not in cache:
        matrix = staged['small'][:, support].tocsr()
        if not support:
            values = staged['beta'] * data.baseline
            model = dict(coefficients=[], scale=[], beta=staged['beta'], penalty=penalty, baseline_fallback=True)
        else:
            model = fit_correction(prepare_training(data, matrix, ids), penalty)
            values = predict(model, matrix, data.baseline)
        cache[key] = (values, model)
    return cache[key]


def pair_reference(staged, data, method, alpha):
    problem = staged['problem']
    a, b = problem['dictionary'], problem['target']
    if method == 'ridge_pair':
        model = Ridge(alpha=alpha, fit_intercept=False).fit(a, b)
    else:
        factor = np.sqrt(len(b) / problem['pairs'])
        model = ElasticNet(alpha=alpha, l1_ratio=.5, max_iter=50000, tol=1e-8,
                           fit_intercept=False).fit(a * factor, b * factor)
        if model.n_iter_ >= 50000:
            raise ValueError('elastic net did not converge')
    values = staged['beta'] * data.baseline + staged['small'] @ (model.coef_ / problem['scales'])
    return values


def jsonable(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, dict):
        return {k: jsonable(v) for k, v in value.items()}
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    return value


def main():
    started = time.perf_counter()
    data, matrices = load(); bits = matrices['bits']; del matrices
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / 'results.json').exists():
        raise ValueError('working-set comparison already complete')
    assert sha(REFERENCE / 'experiments/voracity_dual/algorithm.py') == 'e404bc925fc3a9574e8718834fbe951f03d45ead3c80732e11a36dc14b2b775f'
    freeze = dict(protocol_sha256=sha(ROOT / 'docs/BIT_WORKING_SET_PROTOCOL.md'),
                  source_sha256=sha(Path(__file__)), geometry_sha256=sha(ROOT / 'casmi/bit_geometry.py'),
                  fit_sha256=sha(ROOT / 'casmi/bit_fit.py'), core_sha256=sha(ROOT / 'casmi/bit_experiment.py'),
                  dense_gate_runner_sha256=sha(ROOT / 'scripts/run_bit_dense_gate.py'),
                  input_manifest_sha256=sha(CACHE / 'manifest.json'))
    frozen = OUT / 'freeze.json'
    if frozen.exists() and json.loads(frozen.read_text()) != freeze:
        raise ValueError('working-set sources changed after freeze')
    frozen.write_text(json.dumps(freeze, indent=2) + '\n')
    records = []
    for repeat, seed in enumerate(range(2026120610, 2026120614)):
        order = fold_order(data.groups, seed)
        for fold in range(5):
            test = order[fold::5]; train = [i for j, i in enumerate(order) if j % 5 != fold]
            inner = sorted(train, key=lambda i: hashlib.sha256(f'inner:{seed}:{fold}:{data.groups[i]["key"]}'.encode()).hexdigest())
            hold = inner[:int(np.ceil(len(train)*.2))]; fit = inner[len(hold):]
            for rule in ['variance', 'hash']:
                path = OUT / f'{rule}-{repeat}-{fold}.json'
                if path.exists():
                    records.append(json.loads(path.read_text())); continue
                work = CACHE / f'native/{rule}-{repeat}-{fold}'
                with NativeEngine(DEPS / 'gigi-voracity-runtime/target/release/gigi-stream.exe', work) as engine:
                    training = stage(engine, data, bits, fit, rule)
                    full = stage(engine, data, bits, train, rule)
                record = dict(repeat=repeat, fold=fold, rule=rule, scores={}, choices={},
                              train=[data.groups[i]['key'] for i in train], test=[data.groups[i]['key'] for i in test],
                              inner_validation=[data.groups[i]['key'] for i in hold],
                              inner_columns=training['columns'].tolist(), columns=full['columns'].tolist(),
                              rank=full['rank'], condition=full['condition'] if np.isfinite(full['condition']) else None,
                              pair_rows=full['problem']['pairs'], compact_rows=len(full['problem']['target']),
                              native_proposals=full['proposals'], native_receipts_sha256=sha(work / 'receipts.json'))
                inner_cache, full_cache = {}, {}
                for method in METHODS + ['listwise_dense64']:
                    validation = []
                    for budget in BUDGETS if method in METHODS else [len(training['columns'])]:
                        support = training['proposals'][f'{method}:{budget}']['support'] if method in METHODS else list(range(len(training['columns'])))
                        for penalty in PENALTIES:
                            values, _ = refit(data, training, fit, support, penalty, inner_cache)
                            value = float(np.mean(list(data.scores(values, hold).values())))
                            validation.append(dict(budget=budget, penalty=penalty, mrr=value))
                    choice = min(validation, key=lambda v: (-v['mrr'], v['budget'], -v['penalty']))
                    support = full['proposals'][f'{method}:{choice["budget"]}']['support'] if method in METHODS else list(range(len(full['columns'])))
                    values, model = refit(data, full, train, support, choice['penalty'], full_cache)
                    record['scores'][method] = data.scores(values, test)
                    record['choices'][method] = dict(selected=choice, validation=validation, model=jsonable(model),
                                                      original_bits=full['columns'][support].tolist() if support is not None else [],
                                                      baseline_fallback=support is None)
                for method, alphas in [('ridge_pair', [.01, .1, 1., 10.]), ('elastic_pair', [.00001, .0001, .001, .01])]:
                    validation = {alpha: float(np.mean(list(data.scores(pair_reference(training, data, method, alpha), hold).values()))) for alpha in alphas}
                    alpha = min(alphas, key=lambda a: (-validation[a], -a))
                    record['scores'][method] = data.scores(pair_reference(full, data, method, alpha), test)
                    record['choices'][method] = dict(alpha=alpha, validation=validation)
                record['scores']['fpnet_merged'] = data.scores(data.baseline, test)
                path.write_text(json.dumps(jsonable(record), indent=2, allow_nan=False) + '\n'); records.append(record)
                print(f'working sets repeat {repeat+1}/4 fold {fold+1}/5 {rule}: completed; backward={full["proposals"]["v2:4"]["backward_status"]}', flush=True)
    summary = {}
    for rule in ['variance', 'hash']:
        selected = [r for r in records if r['rule'] == rule]
        per = {}
        for method in selected[0]['scores']:
            values = {g['key']: [] for g in data.groups}
            for r in selected:
                for key, value in r['scores'][method].items():
                    values[key].append(value)
            assert all(len(v) == 4 for v in values.values())
            per[method] = {k: float(np.mean(v)) for k, v in values.items()}
        summary[rule] = dict(mrr={name: float(np.mean(list(v.values()))) for name, v in per.items()},
                             v2_comparisons={name: paired_interval(per['v2'], per[name]) for name in per if name != 'v2'},
                             backward_status_counts={status: sum(r['native_proposals']['v2:4']['backward_status'] == status for r in selected)
                                                     for status in sorted({r['native_proposals']['v2:4']['backward_status'] for r in selected})})
        (OUT / f'per-molecule-{rule}.json').write_text(json.dumps(per, indent=2) + '\n')
    report = dict(results=summary, elapsed_seconds=time.perf_counter()-started, fresh_evaluation_accessed=False,
                  interpretation='Development only. Native supports are refitted under listwise loss; least-squares guarantees do not extend to rank. Backward-only refusals fall back explicitly to baseline.')
    (OUT / 'results.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
