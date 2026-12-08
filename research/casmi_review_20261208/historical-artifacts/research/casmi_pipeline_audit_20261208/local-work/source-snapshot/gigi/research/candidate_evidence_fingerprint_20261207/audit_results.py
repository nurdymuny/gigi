"""Independent saved-head audit; no fitting and no fresh measurements.

Reuse the pre-existing independent F3 auditor for numerical reconstruction,
not the new runner's prediction or fitting function. Recheck full candidate
scores, training scales, stationarity, selection and old-rich parity.
"""
import argparse
import importlib.util
from pathlib import Path
import sys
import time

import ranking as run
import numpy as np


def require(value, message):
    if not value:
        raise AssertionError(message)


def audit(bank, output):
    began = time.perf_counter()
    data, base, matrices, available, fresh, inputs = run.load_inputs(bank)
    frozen = run.read(output / 'ranking-freeze.json')
    require(frozen['inputs'] == inputs, 'frozen ranking inputs changed')
    require(frozen['config']['pipelines'] == list(run.PIPELINES), 'frozen pipeline list changed')
    require(frozen['config']['penalties'] == list(run.PENALTIES), 'frozen penalty grid changed')
    for name, digest in frozen['source_sha256'].items():
        require(run.sha(run.HERE / name) == digest, 'frozen source changed: ' + name)
    require(run.sha(run.HERE / 'ranking-controls.json') == frozen['ranking_controls_sha256'], 'ranking controls changed')
    for name, digest in inputs['source_modules'].items():
        require(run.sha(run.WORK / name) == digest, 'fitter/evaluator source changed')
    sys.path.insert(0, str(run.F3))
    spec = importlib.util.spec_from_file_location('independent_f3_audit', run.F3 / 'audit_ranking.py')
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    ranking_hash = run.sha(output / 'ranking-freeze.json')
    index = {g['key']: i for i, g in enumerate(data.groups)}
    all_rr = {name: {} for name in ('baseline',) + run.PIPELINES}
    certificates = []
    choices = replays = parity = 0
    zero_counts = {name: 0 for name in run.PIPELINES}
    for fold in range(5):
        prior = run.read(run.WORK / f'evidence/ranking-development-v2/fold-{fold}.json')
        run.validate_partition(prior['train'], prior['test'], prior['inner_validation'], fresh)
        training = [index[k] for k in prior['train']]
        external = [index[k] for k in prior['test']]
        hold = [index[k] for k in prior['inner_validation']]
        fitting = [i for i in training if i not in set(hold)]
        inner = run.offsets(data, base, prior['inner_stage'], fitting, hold)
        outer = run.offsets(data, base, prior['outer_stage'], training, external)
        inner_rr = data.scores(inner, hold)
        outer_rr = data.scores(outer, external)
        result = run.read(output / f'fold-{fold}.json')
        require(result['ranking_freeze_sha256'] == ranking_hash, 'fold freeze changed')
        require((result['training'], result['external'], result['inner_validation']) == (training, external, hold), 'partition changed')
        require(result['scores']['baseline'] == outer_rr, 'baseline changed')
        require(set(result['outer_models']) == set(result['inner_options']) == set(run.PIPELINES), 'pipeline set changed')
        for name, matrix in matrices.items():
            options = result['inner_options'][name]
            require(len(options) == 4, 'unequal tuning budget')
            require(options[0] == dict(zero=True, mrr=float(np.mean(list(inner_rr.values()))), rr=inner_rr), 'zero option changed')
            require([o['penalty'] for o in options[1:]] == list(run.PENALTIES), 'penalty grid changed')
            for model in options[1:]:
                cert = old.audit_model(data, matrix, inner, fitting, hold, available, model)
                if cert: certificates.append(dict(fold=fold, pipeline=name, stage='inner', **cert))
                replays += 1
            # Independently state the declared selection ordering.
            selected = max(options, key=lambda o: (o['mrr'], o['zero'], o.get('penalty', 0)))
            expected = {k:v for k,v in selected.items() if k in ('zero','penalty','kappa','mrr')}
            require(result['choices'][name] == expected, 'inner choice changed')
            model = result['outer_models'][name]
            require(model['zero'] == selected['zero'], 'selected model changed')
            if not model['zero']:
                require(model['penalty'] == selected['penalty'], 'outer penalty changed')
            zero_counts[name] += model['zero']
            cert = old.audit_model(data, matrix, outer, training, external, available, model)
            if cert: certificates.append(dict(fold=fold, pipeline=name, stage='outer', **cert))
            replays += 1
            choices += 1
            require(result['scores'][name] == model['rr'], 'outer rank records changed')
        archived = run.read(run.F3 / f'energy-v2/evidence-replay-v2/fold-{fold}.json')
        for method in ('greedy','voracity','milp','no_edges'):
            name = method + '_rich'
            require(result['scores'][name] == archived['scores'][name], 'old rich reciprocal ranks changed: ' + name)
            require(result['choices'][name] == archived['choices'][name], 'old rich choices changed: ' + name)
            parity += 1
        for name in all_rr:
            require(not all_rr[name].keys() & result['scores'][name].keys(), 'outer molecule duplicated')
            all_rr[name].update(result['scores'][name])
    require(all(len(v) == 1280 for v in all_rr.values()), 'incomplete molecule evaluation')
    summary = run.read(output / 'results.json')
    require(summary['ranking_freeze_sha256'] == ranking_hash, 'summary freeze changed')
    require(summary['molecules'] == 1280, 'summary molecule count changed')
    require(summary['available_queries'] == int(available.sum()), 'summary availability count changed')
    require(summary['baseline_fallback_queries'] == int((~available).sum()), 'summary fallback count changed')
    expected_pairs = set()
    for method in ('greedy', 'voracity', 'milp'):
        for reference in ('baseline', method + '_rich', method + '_identity_removed', 'no_edges_fingerprint'):
            expected_pairs.add(method + '_fingerprint_minus_' + reference)
    expected_pairs.update(('voracity_fingerprint_minus_greedy_fingerprint',
        'voracity_fingerprint_minus_milp_fingerprint', 'voracity_fingerprint_minus_milp_rich',
        'no_edges_fingerprint_minus_no_edges_rich'))
    require(set(summary['comparisons']) == expected_pairs, 'missing or additional comparisons')
    for name, rr in all_rr.items():
        require(summary['mrr'][name] == float(np.mean(list(rr.values()))), 'MRR changed')
        require(summary['top1'][name] == sum(v == 1 for v in rr.values()), 'top1 changed')
    for key, value in summary['comparisons'].items():
        first, second = key.split('_minus_')
        require(value == old.paired_report(all_rr[first], all_rr[second]), 'paired interval changed')
    require(summary['zero_selections'] == zero_counts, 'zero selection counts changed')
    lower = lambda ref: summary['comparisons']['voracity_fingerprint_minus_' + ref]['interval'][0]
    require(summary['representation_gate'] == (lower('voracity_rich') > 0 and lower('baseline') > 0), 'representation gate changed')
    require(summary['relationship_gate'] == all(lower(r) > 0 for r in ('voracity_rich','baseline','no_edges_fingerprint','voracity_identity_removed')), 'relationship gate changed')
    require(summary['search_advantage_gate'] == (lower('greedy_fingerprint') > 0), 'search gate changed')
    require(run.sha(run.WORK / 'evidence/bit-holdout/reservation.csv') == run.RESERVATION, 'reservation changed')
    report = dict(pass_all=True, score_vectors_replayed=replays, inner_choices_verified=choices,
        old_rich_fold_comparators_exact=parity, stationarity_checks=len(certificates),
        max_stationarity_gap=max((c['recomputed_gap_bound'] for c in certificates), default=0.),
        paired_intervals_recomputed=len(summary['comparisons']), candidate_entries=int(data.starts[-1]),
        molecules=1280, no_refitting=True, holdout_sealed=True, reservation_sha256=run.RESERVATION,
        ranking_freeze_sha256=ranking_hash, results_sha256=run.sha(output / 'results.json'),
        auditor_source_sha256=run.sha(Path(__file__)), reused_auditor_sha256=run.sha(run.F3 / 'audit_ranking.py'),
        fold_sha256={str(f):run.sha(output / f'fold-{f}.json') for f in range(5)},
        certificates=certificates, seconds=time.perf_counter()-began)
    run.write(output / 'audit.json', report)
    print(run.jsonable({k:v for k,v in report.items() if k != 'certificates'}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--bank', type=Path, default=run.HERE / 'local-work/bank-v1')
    parser.add_argument('--output', type=Path, default=run.HERE / 'local-work/ranking-v1')
    args = parser.parse_args()
    audit(args.bank.resolve(), args.output.resolve())
