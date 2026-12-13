"""Post-hoc arithmetic on frozen AN1 receipts. No inference, generation or fitting.

Reads only the explicitly named, already-open Tier 0 package and corrected run.
Writes aggregates only, refusing to overwrite an existing audit.
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
import numpy as np


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rr(order, truth):
    return 1 / (order.index(truth) + 1) if truth in order[:25] else 0.


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--package', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    assert not args.out.exists(), 'refusing to overwrite audit'
    freeze = json.loads((args.run / 'FREEZE.json').read_text())
    for name, expected in freeze['files'].items():
        assert digest(args.run / name) == expected, 'frozen artifact changed'
    pins = {
        'np_lists.json': 'd6bbb34ce974f23d14523572e7dfa226c1809ce91f3159b92b8d35b6e38b5d10',
        'np_b0.npz': 'd1d6e651175988a29542f3ec8192c9f47c491a62136702acd0180e464616abca',
    }
    for name, expected in pins.items():
        assert digest(args.package / name) == expected, 'Tier 0 input mismatch'
    entries = json.loads((args.package / 'np_lists.json').read_text())
    rows = json.loads((args.run / 'per-query-private.json').read_text())
    old = np.load(args.package / 'np_b0.npz', allow_pickle=False)
    old_index = {str(mid): i for i, mid in enumerate(old['molecule_ids'])}
    counters, operations, hit_operations = Counter(), Counter(), Counter()
    base_restricted, insertion, reordering, top25_new = [], [], [], []
    for index, (mid, entry) in enumerate(entries.items()):
        row = rows[index]
        assert row['index'] == index
        saved = np.load(args.run / 'queries' / f'{index:03d}.npz', allow_pickle=False)
        detail = json.loads((args.run / 'queries' / f'{index:03d}.json').read_text())
        assert detail['opaque_id'] == mid
        base = set(entry['identities'])
        truth = entry['truth']
        order = saved['ranking'].tolist()
        restricted = [x for x in order if x in base]
        assert set(restricted) == base
        i = old_index[mid]
        lo, hi = old['offsets'][i:i+2]
        ids, scores = old['identities'][lo:hi].tolist(), old['b0'][lo:hi]
        assert ids == entry['identities']
        original = [ids[j] for j in sorted(range(len(ids)), key=lambda j: (-scores[j], ids[j]))]
        assert rr(original, truth) == row['c0']
        assert rr(order, truth) == row['rr_ii']
        r = rr(restricted, truth)
        base_restricted.append(r)
        insertion.append(row['rr_ii'] - r)
        reordering.append(r - row['c0'])
        counters['base_order_changed'] += restricted != original
        counters['truth_rank_among_base_changed'] += restricted.index(truth) != original.index(truth)
        counters['new_candidates_above_truth'] += any(x not in base for x in order[:order.index(truth)])
        counters['new_candidate_top1'] += order[0] not in base
        top25_new.append(sum(x not in base for x in order[:25]))
        counters['truth_top1_before'] += original[0] == truth
        counters['truth_top1_after'] += order[0] == truth
        counters['truth_top25_before'] += truth in original[:25]
        counters['truth_top25_after'] += truth in order[:25]
        counters['arm_ii_at_cap'] += row['n_ii'] == 50
        counters['arm_ii_zero_products'] += row['n_ii'] == 0
        counters['generation_hits_on_baseline_top1'] += row['gen_hit'] and row['c0'] == 1.
        for product in detail['products_ii']:
            operations[product['op']] += 1
        for product in detail['products_i']:
            if product['identity'] == truth:
                hit_operations[product['op']] += 1
    a = np.array([r['rr_i'] for r in rows])
    d = np.array([r['rr_ii'] - r['c0'] for r in rows])
    n = np.array([r['n_ii'] for r in rows])
    assert np.all(np.array(insertion) <= 0)
    assert np.allclose(np.array(insertion) + reordering, d, rtol=0, atol=1e-15)
    # New exploratory uncertainty calculation, not a changed registered gate.
    # Preserve paired query dependence between the two counterfactual arms.
    rng = np.random.default_rng(20261212)
    indices = rng.integers(0, len(rows), (10000, len(rows)))
    mixtures = {}
    for f in (0., .25, .5, .75, 1.):
        v = f * a + (1-f) * d
        mixtures[str(f)] = {'mean': float(v.mean()),
                            'paired_ci95': np.quantile(v[indices].mean(axis=1), [.025, .975]).tolist()}
    result = {
        'kind': 'post_hoc_saved_an1_audit', 'queries': len(rows),
        'no_inference_generation_fitting_or_holdout': True,
        'freeze_sha256': digest(args.run / 'FREEZE.json'), 'package_pins': pins,
        'query_counts': dict(counters),
        'arm_ii_product_counts': {'total': int(n.sum()), 'mean': float(n.mean()),
                                'median': float(np.median(n)), 'quantiles': np.quantile(n,[0,.25,.5,.75,1]).tolist()},
        'arm_ii_operation_counts': dict(operations), 'arm_i_hit_operations': dict(hit_operations),
        'mean_new_candidates_top25': float(np.mean(top25_new)),
        'arm_ii_rank_decomposition': {
            'base_only_under_saved_union_scores_mrr': float(np.mean(base_restricted)),
            'base_reordering_contribution': float(np.mean(reordering)),
            'new_candidate_insertion_contribution': float(np.mean(insertion)),
            'total': float(d.mean()),
            'note': 'Descriptive telescoping identity from stored orders, not a new scored intervention.'},
        'mixture_sensitivity': mixtures,
        'proxy_break_even_missing_fraction': float(-d.mean() / (a.mean()-d.mean())),
        'conditional_mean_rr_when_generated': float(a.sum()/sum(r['gen_hit'] for r in rows)),
        'mixture_note': 'Assumes hidden missing/present strata transport these proxy averages. Missing fraction is unknown. Intervals condition on f and this proxy; no hidden-set interval.',
    }
    with args.out.open('x', encoding='utf-8') as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write('\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
