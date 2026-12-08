"""Render the archived score tables without fitting or selecting anything."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
result = json.loads((ROOT / 'evidence/ranking-pilot-v1/results.json').read_text())
selection = json.loads((ROOT / 'evidence/ranking-pilot-v1/selection-before-test.json').read_text())
audit = json.loads((ROOT / 'evidence/fold-holdout/audit.json').read_text())
peaks = json.loads((ROOT / 'evidence/fold-holdout/peak-overlap-audit.json').read_text())
features = json.loads((ROOT / 'evidence/fold-holdout/feature-build.json').read_text())
comparison = result['primary_comparison']
lo, hi = comparison['interval']
winner = result['strongest_baseline']
v = result['test']['v2']['mrr25']; b = result['test'][winner]['mrr25']
if result['improvement_supported']:
    verdict = 'Voracity improved MRR on this local holdout relative to the baseline selected on validation.'
elif hi < 0:
    verdict = 'Voracity underperformed the baseline selected on validation on this local holdout.'
else:
    verdict = 'This local holdout does not establish an improvement from Voracity over the baseline selected on validation.'
lines = ['# Real-data CASMI ranking pilot', '', verdict, '',
         f'On {result["test_molecules"]} held-out molecules, Voracity MRR@25 was **{v:.6f}**, compared with **{b:.6f}** for `{winner}`. '
         f'The paired difference was **{comparison["difference"]:+.6f}**, with a 95% molecule-bootstrap interval **[{lo:+.6f}, {hi:+.6f}]**.', '',
         'MRR gives one point for a correct first choice, one-half for a correct second choice, and zero when the answer is absent from the first 25. '
         'Each molecule gets equal weight. Candidate-generation misses stay in the denominator.', '',
         '## Scope', '',
         'This is a controlled local experiment on real competition training spectra using a published fold-excluded FPNet encoder. '
         'FPNet supplies chemical predictions; GIGI selects and combines candidate evidence using Voracity. '
         'It is not the complete Fox ensemble or an official Kaggle/leaderboard result. '
         'The encoder excludes positive labeled spectra of these identities according to its published split; their catalog fingerprints may have been used as negative candidates. '
         'The split is molecule-disjoint, not scaffold-disjoint. Historical training execution was not independently reconstructed.', '',
         '## Data and controls', '',
         f'- Re-keyed {audit["training_structure_rows"]:,} published structures using the official scoring identity; {audit["canonical_alias_rows_removed"]} held-out alias rows crossed the pretraining boundary.',
         f'- Frozen molecule counts: {audit["counts"]["train"]} training, {audit["counts"]["validation"]} validation, {audit["counts"]["test"]} final test.',
         f'- Audited {peaks["source_rows"]:,} source spectra. Of {peaks["selected_rows"]:,} selected spectra, {peaks["removed_rows"]} exact cross-identity copies were excluded from inputs. No scored molecule was dropped.',
         f'- Candidate recall: {result["candidate_recall"]:.2%}; median candidates per test molecule: {result["candidate_count_median"]:g}. Test molecules with no remaining spectra: {result["test_without_spectra"]}.',
         f'- Learned ranking used {selection["training_pairs"]} pairs from {selection["training_molecules"]} training molecules, with {len(selection["active_features"])} active shared evidence columns.',
         '- Candidate windows use measured precursor/adduct data; no answer insertion or true-mass oracle.',
         '- All learned methods use the same molecules, hard negatives and candidate features. The dense baselines and sparse selectors have different capacities, which is intentional and disclosed.',
         '- Validation selected the comparator and hyperparameters before final test scoring. The frozen selection and per-molecule scores are archived.', '',
         '## Every declared method', '', '| Method/configuration | MRR@25 | Top 1 | Top 5 | Top 25 |', '|---|---:|---:|---:|---:|']
for name, values in result['test'].items():
    lines.append(f'| `{name}` | {values["mrr25"]:.6f} | {values["top1"]:.2%} | {values["top5"]:.2%} | {values["top25"]:.2%} |')
lines += ['', '## Native optimizer and ablations', '',
          'Sparse methods use a four-feature budget. Lower pairwise least-squares training loss is not a guarantee of better held-out ranking.', '',
          '| Method | Training loss | Backward status | Selected original feature indices |', '|---|---:|---|---|']
for name in ['forward', 'forward_swap', 'backward', 'hybrid', 'v2']:
    r = selection['fit_report'][name]
    if 'result' in r:
        a = r['result']
        lines.append(f'| `{name}` | {a["loss"]:.9f} | `{a["backward_status"]}` | {r["original_feature_indices"]} |')
    else:
        lines.append(f'| `{name}` | refused | `{r["status"]}` | none |')
lines += ['', 'Selected Voracity features:', '']
fit = selection['fit_report']['v2']
for index, coefficient in zip(fit['original_feature_indices'], fit['result']['coefficients']):
    lines.append(f'- `{features["features"][index]}`: coefficient {coefficient:+.9g} in the training-normalized frame.')
lines += ['', '| Voracity minus ablation | MRR difference | 95% paired interval |', '|---|---:|---|']
for name, c in result['ablations'].items():
    lines.append(f'| `{name}` | {c["difference"]:+.6f} | [{c["interval"][0]:+.6f}, {c["interval"][1]:+.6f}] |')
lines += ['', 'Planted live-engine tests fail when backward search, swaps or forward retention are disabled. '
          'Source-removal tests catch identity, weighting, context, measured-mass and scoring defects. '
          'A separate end-to-end mutation leaks test features into normalization; changing those test features then breaks the training-invariance assertion. '
          'These controls establish test sensitivity; they do not require a real-data ablation to lose.', '',
          'In this run the backward route completed 26 QR deletions and was eligible. Its training loss was '
          '149.164895 versus 149.006900 for forward search, so the fixed rule retained the forward solution. '
          'Two swaps lowered that loss to 148.244627, but test MRR fell from 0.840053 to 0.832523. '
          'The numerical optimizer did what it was specified to do; better training fit did not produce better held-out rankings. '
          'Backward alone scored 0.842505, but choosing it after seeing the test would change the registered method. It is retained as an ablation, not relabeled as the primary result.', '',
          'The shuffled-reranker-label diagnostic scored 0.268687, above uniform ordering at 0.108982 and far below the trained comparator. '
          'It destroys the new reranker labels, not the chemical information already learned by the frozen FPNet encoder; '
          'the selected hard-negative candidate groups also remain informative. It is therefore not an end-to-end chance-level null or a certificate of no leakage. '
          'The audit checked training/validation/test membership, exact measured copies, absence of truth fields from numerical feature construction, '
          'and invariance of fitted parameters to test-feature perturbations. The stated limitations on historical pretraining remain.', '',
          '## Reproduce and interpret', '',
          'See [the frozen protocol](FOLD_SAFE_PROTOCOL.md), [complete reproduction instructions](REPRODUCING_PILOT.md), '
          '[source terms](../THIRD_PARTY_NOTICES.md), and the machine-readable files in `evidence/ranking-pilot-v1`.', '',
          'Only the local cohort and this feature/model setup are tested. The catalog is known in advance; missing structures cannot be recovered. '
          'Neither closed-catalog identification nor an optimizer matching its reference establishes new chemistry or universal superiority over greedy search. '
          'The full public Fox ensemble remains a separate reproduction task requiring an appropriate independent evaluation set.', '']
(ROOT / 'docs/RANKING_PILOT_RESULTS.md').write_text('\n'.join(lines), encoding='utf-8')
print(verdict)
