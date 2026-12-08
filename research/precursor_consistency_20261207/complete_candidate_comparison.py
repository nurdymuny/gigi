"""Complete answer accounting from frozen decisions and exact identity cache.

No spectra are decoded. This changes scheduling, not the chemical identity rule.
"""
import argparse
import hashlib
import inspect
import io
import json
from pathlib import Path
import unittest

import run_census as runner


def candidate_union(original, pids, identities):
    keys = set(original)
    added = []
    for pid in pids:
        if str(pid) not in identities:
            raise ValueError('missing exact identity for candidate')
        key = identities[str(pid)]
        if key and key not in keys:
            keys.add(key)
            added.append(key)
    return keys, added


def controls():
    import test_candidate_comparison as tests
    original = candidate_union
    source = inspect.getsource(original)
    receipts = []
    changes = [
        ('remove_original_candidates', 'keys = set(original)', 'keys = set()'),
        ('remove_identity_deduplication', 'if key and key not in keys:', 'if key:'),
        ('ignore_missing_identities', "raise ValueError('missing exact identity for candidate')", 'continue'),
    ]
    try:
        for name, before, after in changes:
            assert source.count(before) == 1
            namespace = {}
            exec(compile(source.replace(before, after), '<isolated-union-mutant>', 'exec'), namespace)
            tests.candidate_union = namespace['candidate_union']
            log = io.StringIO()
            result = unittest.TextTestRunner(stream=log).run(unittest.defaultTestLoader.loadTestsFromModule(tests))
            assert result.failures and not result.errors, log.getvalue()
            receipts.append(dict(name=name, killed=True, assertion_failures=len(result.failures), output=log.getvalue()))
    finally:
        tests.candidate_union = original
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log).run(unittest.defaultTestLoader.loadTestsFromModule(tests))
    assert result.wasSuccessful(), log.getvalue()
    runner.write(runner.HERE / 'candidate-comparison-controls.json', dict(source_sha256=runner.sha(__file__),
        restored_tests=result.testsRun, restored_passed=True, controls=receipts))
    return receipts


def complete(folder):
    controls()
    output = folder / 'parallel-answer-comparison.json'
    runner.require(not output.exists(), 'comparison output already exists')
    freeze = runner.read(folder / 'freeze.json')
    decision_freeze = runner.read(folder / 'decision-freeze.json')
    cache_path = folder / 'parallel-identity-cache.json'
    cache = runner.read(cache_path)
    decision_path = folder / 'measured-decisions.json'
    decision_sha = runner.sha(decision_path)
    runner.require(cache['complete'] and cache['schema'] == 1 and cache['parity']['all_equal'], 'incomplete identity cache')
    runner.require(cache['freeze_sha256'] == runner.sha(folder / 'freeze.json'), 'cache/freeze mismatch')
    runner.require(cache['decision_freeze_sha256'] == runner.sha(folder / 'decision-freeze.json'), 'decision freeze mismatch')
    runner.require(cache['decisions_sha256'] == decision_sha == decision_freeze['decisions_sha256'], 'decision bytes differ')
    runner.require(cache['ranking_helper_sha256'] == freeze['ranking_helper_sha256'] == runner.RANKING_SHA,
                   'identity rule differs')
    runner.require(cache['source_sha256'] == runner.sha(runner.HERE / 'prepare_identity_cache.py'), 'cache producer changed')
    runner.require(cache['input_sha256'] == freeze['input_sha256'], 'cache inputs differ')
    runner.require(freeze['source_sha256'] == runner.sha(runner.HERE / 'run_census.py'), 'frozen runner changed')
    runner.require(freeze['core_sha256'] == runner.sha(runner.HERE / 'consistency.py'), 'frozen core changed')
    paths = runner.input_paths()
    runner.require({name: runner.sha(path) for name, path in paths.items()} == freeze['input_sha256'], 'input bytes changed')
    decisions = runner.read(decision_path)
    groups = runner.read(paths['groups'])
    runner.require(len(decisions) == len(groups) == 1280, 'cohort count differs')
    pids = sorted({int(pid) for d in decisions for pid in d['alternative_raw_pids']})
    expected_pid_sha = hashlib.sha256(json.dumps(pids, separators=(',', ':')).encode()).hexdigest()
    runner.require(cache['requested_pids_sha256'] == expected_pid_sha, 'requested pid digest differs')
    identities = cache['pid_to_key']
    runner.require(set(identities) == set(map(str, pids)) and cache['pid_count'] == len(pids), 'identity map is incomplete')
    cases = []
    for i, (group, decision) in enumerate(zip(groups, decisions)):
        runner.require(decision['opaque_id'] == f'dev-{i:04d}', 'query alignment changed')
        original = list(group['candidates'])
        runner.require(len(original) == len(set(original)), 'original candidate identities repeated')
        new_raw = sorted(set(decision['alternative_raw_pids']) - set(map(int, group['pids'])))
        keys, added = candidate_union(original, new_raw, identities)
        runner.require(set(original).issubset(keys), 'original candidate removed')
        before, after = group['key'] in original, group['key'] in keys
        cases.append(dict(opaque_id=decision['opaque_id'], candidates_before=len(original),
            candidates_after=len(keys), added_candidates=len(added),
            added_distractors=sum(k != group['key'] for k in added), raw_additions=len(new_raw),
            covered_before=before, covered_after=after, newly_available=(not before and after)))
    runner.write(output, cases)
    summary = dict(scope='retrospective candidate availability and cost; not a ranking result',
        code_sha256=runner.sha(__file__), protocol_sha256=freeze['protocol_sha256'],
        freeze_sha256=runner.sha(folder / 'freeze.json'), decisions_sha256=decision_sha,
        identity_cache_sha256=runner.sha(cache_path), answer_comparison_sha256=runner.sha(output),
        queries=len(cases), correct_before=sum(x['covered_before'] for x in cases),
        correct_after=sum(x['covered_after'] for x in cases),
        original_candidates=sum(x['candidates_before'] for x in cases),
        union_candidates=sum(x['candidates_after'] for x in cases),
        added_candidates=sum(x['added_candidates'] for x in cases),
        added_distractors=sum(x['added_distractors'] for x in cases),
        affected_queries=sum(x['added_candidates'] > 0 for x in cases),
        affected_previously_covered_queries=sum(x['added_candidates'] > 0 and x['covered_before'] for x in cases),
        newly_available=[x['opaque_id'] for x in cases if x['newly_available']],
        lost_answers=[x['opaque_id'] for x in cases if x['covered_before'] and not x['covered_after']],
        empty_before=sum(x['candidates_before'] == 0 for x in cases),
        empty_after=sum(x['candidates_after'] == 0 for x in cases),
        added_candidate_quantiles=runner.quantiles([x['added_candidates'] for x in cases]),
        fresh_holdout_sealed=True, measurements_reread=False, no_model_fit=True,
        no_ranking_score_computed=True, no_baseline_change=True, automatic_charge_corrections=0)
    runner.require(runner.sha(decision_path) == decision_sha, 'decision bytes changed')
    runner.require(runner.sha(runner.BASE / 'inference_adapter.py') == freeze['baseline_adapter_sha256'], 'adapter changed')
    runner.require(runner.sha(runner.BASE / 'notebook/voracity-casmi-spectrum-relationships.ipynb') == freeze['baseline_notebook_sha256'], 'notebook changed')
    runner.write(runner.HERE / 'candidate-probe.json', summary)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--controls-only', action='store_true')
    parser.add_argument('--frozen-run', type=Path)
    args = parser.parse_args()
    if args.controls_only:
        controls()
        print('3 candidate-union controls killed; restored tests pass')
    else:
        if args.frozen_run is None:
            parser.error('--frozen-run is required')
        complete(args.frozen_run.resolve())
