"""Replay diagnostic receipts without fitting or scoring a new ranker."""
import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.diagnose_molecular_geometry import check, OUT, STUDY


def read(path):
    return json.loads(path.read_text())


def main():
    check()
    results = read(OUT / 'results.json')
    expected = {s for k in range(3) for s in itertools.combinations(range(16), k)}
    cases = []
    ties = 0
    for fold in range(5):
        receipt = read(OUT / f'search-{fold}.json')
        original = read(STUDY / f'fold-{fold}.json')
        assert receipt['new_external_scores'] == 0
        for case in receipt['cases']:
            fits = case['all_support_fits']
            assert len(fits) == 137
            assert {tuple(f['support']) for f in fits} == expected
            assert all(f['gap_bound'] >= 0 for f in fits)
            best = min(f['loss'] for f in fits)
            lower = min(f['loss'] - f['gap_bound'] for f in fits)
            assert case['best_loss'] == best
            assert case['measured_improvement'] == max(0., case['incumbent_loss'] - best)
            assert case['possible_improvement_upper_bound'] == max(0., case['incumbent_loss'] - lower)
            if case['stage'] == 'inner':
                a = next(v for v in original['inner_options']['learned_forward'] if v['penalty'] == case['penalty'])
                b = next(v for v in original['inner_options']['learned_v2'] if v['penalty'] == case['penalty'])
                forward, voracity = a['model']['fit'], b['model']['fit']
            else:
                assert original['choices']['learned_forward']['penalty'] == original['choices']['learned_v2']['penalty']
                forward = original['outer_models']['learned_forward']['fit']
                voracity = original['outer_models']['learned_v2']['fit']
            assert forward['support'] == case['incumbent_support']
            np.testing.assert_allclose(forward['loss'], voracity['loss'], rtol=0, atol=1e-12)
            ties += 1
            cases.append(case)
    assert len(cases) == results['search']['cases'] == 14
    assert sum(len(c['all_support_fits']) for c in cases) == results['search']['all_support_fits'] == 1918
    assert max(c['measured_improvement'] for c in cases) == results['search']['maximum_measured_improvement'] == 0
    assert max(c['possible_improvement_upper_bound'] for c in cases) == results['search']['maximum_possible_improvement_bound']
    raw = read(OUT / 'compression-pairs.json')
    assert raw['new_ranker_scores'] == results['new_external_ranker_scores'] == 0
    assert raw['fresh_holdout_opened'] is results['fresh_holdout_opened'] is False
    all_keys = [r['key'] for r in raw['pairs'] + raw['excluded']]
    assert len(all_keys) == len(set(all_keys)) == 1280
    for name, summary in results['compression'].items():
        rows = [r for r in raw['pairs'] if name == 'all' or r['baseline_correct'] == (name == 'baseline_correct')]
        assert len(rows) == summary['pairs']
        for transition, counts in summary['transitions'].items():
            a, b = transition.split(' -> ')
            assert counts == dict(favorable_before=sum(r[a] > 1e-10 for r in rows),
                                  favorable_after=sum(r[b] > 1e-10 for r in rows),
                                  favorable_to_unfavorable=sum(r[a] > 1e-10 and r[b] < -1e-10 for r in rows),
                                  unfavorable_to_favorable=sum(r[a] < -1e-10 and r[b] > 1e-10 for r in rows))
        for key, values in [
            ('sketch_distance_ratio', [r['sketch_squared_separation'] / r['raw_squared_separation'] for r in rows if r['raw_squared_separation'] > 0]),
            ('head_span_fraction', [r['head_span_fraction'] for r in rows if r['head_span_fraction'] is not None]),
            ('view_covariance_offdiagonal_fraction', [r['view_covariance_offdiagonal_fraction'] for r in rows if r['view_covariance_offdiagonal_fraction'] is not None])]:
            assert summary[key]['n'] == len(values)
            np.testing.assert_allclose(list(summary[key]['quantiles'].values()), np.quantile(values, [0, .1, .5, .9, 1]), rtol=0, atol=1e-15)
    controls = read(ROOT / 'evidence/molecular-diagnosis-controls/summary.json')
    for path, digest in controls['sources_sha256'].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    assert [r['exit_code'] for r in controls['records']] == [0, 1, 1, 1, 1, 1, 0]
    assert all(r['assertion_failed'] for r in controls['records'][1:-1])
    payload = dict(complete_support_sets=14, support_fits=1918, prior_forward_voracity_objective_ties=ties,
                   pair_records=1256, exclusions=24, source_bindings_verified=True,
                   new_external_ranker_scores=0, fresh_holdout_opened=False,
                   receipts_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in sorted(OUT.glob('*.json')) if p.name != 'audit.json'})
    (OUT / 'audit.json').write_text(json.dumps(payload, indent=2) + '\n')
    print(json.dumps(payload, indent=2))


if __name__ == '__main__':
    main()
