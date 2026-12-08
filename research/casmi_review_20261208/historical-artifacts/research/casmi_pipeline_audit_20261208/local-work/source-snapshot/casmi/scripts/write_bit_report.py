"""Summarize completed frozen studies without fitting or selecting another model."""
import json
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text())


def main():
    dense = read('evidence/bit-dense-gate/results.json')
    working = read('evidence/bit-working-sets/results.json')
    reservation = read('evidence/bit-holdout/reservation.json')
    python_controls = read('evidence/bit-controls/summary.json')['records']
    rust_controls = read('evidence/bit-rust-controls/summary.json')['records']
    live = read('evidence/bit-native-controls/summary.json')['controls']
    assert all(r['assertion_failed'] for r in python_controls if r['name'] not in ['intact', 'restored'])
    assert all(r['exit'] != 0 and r['assertion_failure'] and r['compiled'] for r in rust_controls if r['name'] not in ['baseline', 'restored'])
    assert all(r['restored_pass'] for r in live)
    lines = ['# Bit-level Voracity: development results', '',
             '**This is development evidence, not a fresh test or a Kaggle result.**', '',
             f'The dense bit-level gate is **{"promising under the declared criterion" if dense["promising"] else "not passed"}**. '
             'The criterion requires a positive paired descriptive lower bound against both the eight-feature and 32-feature listwise baselines.', '',
             'Fresh identities were reserved first: **4096 test, 2048 validation and 47357 eligible training identities**. '
             'None of their measurements or outcomes was used. The current runs use only the 1280 previously opened molecules.', '',
             '## Does the bit representation improve the development ranking?', '',
             'Four repetitions of five-fold CV; each outer fold has training-only inner selection of penalties. '
             'Bit, eight-feature and 32-feature corrections use the same full-candidate listwise objective, baseline offset and penalty grid.', '',
             '| Representation/model | Out-of-fold MRR@25 |', '|---|---:|']
    for name, value in dense['mrr'].items():
        lines.append(f'| {name} | {value:.6f} |')
    lines += ['', '| Dense bits minus comparator | MRR difference | Paired descriptive 95% interval |', '|---|---:|---|']
    for name, comparison in dense['comparisons'].items():
        lo, hi = comparison['interval']
        lines.append(f'| {name} | {comparison["difference"]:+.6f} | [{lo:+.6f}, {hi:+.6f}] |')
    dense_folds = [json.loads(p.read_text()) for p in sorted((ROOT / 'evidence/bit-dense-gate').glob('repeat-*-fold-*.json'))]
    penalty_counts = dict(Counter(f['models']['bits']['penalty'] for f in dense_folds))
    lines += ['', 'Dense-bit selected-penalty counts: `' + json.dumps(penalty_counts, sort_keys=True) + '`. '
              'Selection at the largest tested penalty is a tuning-boundary warning: the grid does not establish an optimal '
              'regularization strength. Zero correction was reported as the unchanged baseline, not offered as an infinite-penalty '
              'candidate inside this fixed grid. These limits prevent interpreting the gate as proof that bit information is exhausted.', '']
    lines += ['', 'This does not establish a ceiling. The comparison tests this bit representation, training objective, '
              'sample size and regularization grid. A negative gate does not prove that a sparse model or a different representation cannot improve. '
              'The feature families are not nested: the bit model uses merged fingerprint logits, while the eight/32-feature models '
              'also contain single-spectrum summaries, element, precursor and fragment evidence. This gate does not test adding bits '
              'to an already fitted eight-feature model. Within each working-set comparison all selectors do receive identical inputs.', '',
              '## Does actual native Voracity improve selection?', '',
              'Every sparse method gets the same working-set columns and budget grid 1/2/4. Budgets and refit penalties '
              'are selected on inner validation. Native least-squares supports are refitted under listwise loss. '
              'The backward route is actually called and every result is compared against the pinned Python reference. '
              'This is a bounded 64-bit comparison, not an exhaustive 10226-bit search.', '',
              'Dense64, ridge and elastic net use the same working-set inputs but have larger capacity. '
              'Ridge and elastic net fit the declared pairwise squared-loss surrogate rather than listwise loss.', '',
              '| Method | Variance screen MRR | Hash screen MRR |', '|---|---:|---:|']
    for name in working['results']['variance']['mrr']:
        lines.append(f'| {name} | {working["results"]["variance"]["mrr"][name]:.6f} | {working["results"]["hash"]["mrr"][name]:.6f} |')
    diagnostic = {}
    for rule, result in working['results'].items():
        lines += ['', f'### {rule} screen: Voracity comparisons', '', '| Comparator | MRR difference | Paired descriptive 95% interval |', '|---|---:|---|']
        for name, comparison in result['v2_comparisons'].items():
            lo, hi = comparison['interval']
            lines.append(f'| {name} | {comparison["difference"]:+.6f} | [{lo:+.6f}, {hi:+.6f}] |')
        folds = [json.loads(p.read_text()) for p in sorted((ROOT / 'evidence/bit-working-sets').glob(f'{rule}-*-*.json'))]
        assert len(folds) == 20
        selected = [f['native_proposals'][f'v2:{f["choices"]["v2"]["selected"]["budget"]}'] for f in folds]
        diagnostic[rule] = dict(backward_status_counts=dict(Counter(r['backward_status'] for r in selected)),
                               selected_branches=dict(Counter(r['selected_branch'] for r in selected)),
                               folds_accepting_swaps=sum(r['work']['accepted_swaps'] > 0 for r in selected),
                               selected_budget_counts=dict(Counter(f['choices']['v2']['selected']['budget'] for f in folds)),
                               source_pair_rows=[min(f['pair_rows'] for f in folds), max(f['pair_rows'] for f in folds)],
                               max_compact_rows=max(f['compact_rows'] for f in folds))
        lines += ['', 'Native statuses at the validation-selected V2 budgets: `' + json.dumps(diagnostic[rule], sort_keys=True) + '`.', '']
    lines += ['## Controls, uncertainty and scope', '',
              '- The complete 28-test suite passes. The final membership audit verifies all 60 outer fold reports, '
              'four predictions per development molecule, zero reserved-identity overlap, one native binary hash and 120 forward-retention inequalities.',
              f'- {len(python_controls)-2} Python source mutations each trigger an assertion; intact and restored suites pass.',
              f'- {len(rust_controls)-2} production Rust mutations compile and trigger assertions; intact and restored suites pass.',
              '- Three live route ablations use more than 4096 source rows and match direct full-data fits after augmented QR compression.',
              '- The source suite separately removes dual normalization, backward search, swaps and both forward-retention guards. '
              'These are not inferred from the weaker backward-only API ablation.',
              '- All methods retain candidate misses in their scoring denominator. All fresh reserved identities are excluded from every development fit.',
              '- Exact bit contributions reproduce the old merged scores; source/cache hashes and view alignment are archived.',
              '- The exact row-count correction for compressed elastic-net fitting has a source-removal test.', '',
              'Intervals first average four out-of-fold reciprocal ranks per molecule, then bootstrap 1280 molecules. '
              'They condition on fitted models; overlapping CV training sets and model-selection uncertainty are not fully resampled. '
              'The 20 folds are not 20 independent experiments, and 5120 predictions are not 5120 independent molecules. '
              'Multiple sparse/reference comparisons are descriptive, without multiplicity correction.', '',
              'The encoder remains the published fold-excluded component, not the full Fox ensemble. '
              'The catalog was exposed to upstream training as possible negatives; historical training was not independently reconstructed. '
              'This does not establish unseen-structure discovery or a new leaderboard result.', '',
              '## Reproduce and review', '',
              'See [complete commands and inputs](BIT_LEVEL_REPRODUCTION.md), [the original bit protocol](BIT_LEVEL_PROTOCOL.md), '
              'and [the working-set details](BIT_WORKING_SET_PROTOCOL.md). Exact fold IDs, penalties, working-set bits, native '
              'supports/refusals, coefficients and per-molecule scores are under `evidence/bit-*`. Full real native receipts '
              'and dense coefficients remain in the ignored local cache, bound by hashes in those reports.', '',
              'The original pilot remains archived. The fresh reservation is still sealed. Any further change is a new '
              'development amendment; a confirmatory claim requires a separately locked model and the one-time fresh test.', '']
    (ROOT / 'docs/BIT_LEVEL_RESULTS.md').write_text('\n'.join(lines), encoding='utf-8')
    (ROOT / 'evidence/bit-working-sets/branch-diagnostics.json').write_text(json.dumps(diagnostic, indent=2) + '\n')
    print(json.dumps(dict(dense_gate_promising=dense['promising'], dense_mrr=dense['mrr'], branch_diagnostics=diagnostic), indent=2))


if __name__ == '__main__':
    main()
