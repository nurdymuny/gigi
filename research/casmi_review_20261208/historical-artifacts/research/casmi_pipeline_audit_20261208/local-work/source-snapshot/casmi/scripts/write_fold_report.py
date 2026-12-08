"""Render the completed, audited fold study without fitting or tuning anything."""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from casmi.evaluation import paired_interval
OUT=ROOT/'evidence/fold-experiment'
LABELS={'forward':'Greedy OLS','forward_swap':'OLS + swaps','v2':'Native Voracity V2','dense':'Dense correction'}


def main():
    result=json.loads((OUT/'results.json').read_text())
    audit=json.loads((OUT/'audit.json').read_text())
    assert audit['outer_reports']==40 and audit['fresh_overlap']==0
    lines=['# Fold-if-possible: development results','',
           '**Headline: this v1 passed its mechanism checks but did not improve molecular ranking.** On variance-selected bits, folded greedy scored 0.82912956 MRR and folded Voracity 0.82908701, versus 0.82988436 for unchanged FPNet. Voracity with validation-controlled folding scored 0.82907154. The hash screen found no stable pairs and correctly retained raw coordinates. These are development results, not fresh-test results.','',
           'This study separates coordinate preparation from search. Both greedy and actual native Voracity receive the same transformed columns, coefficient budgets, training pairs, validation rules and listwise refit. Nothing here opens the fresh holdout.','',
           '## What was frozen','',
           'Four repetitions of five molecule folds on the already-opened 1280-molecule development cohort; two shared working-set rules (variance and hash), at most 64 bits, sparse budgets 1/2/4, and a zero-correction option. Penalties are 0.001, 0.01, 0.1, 1, 10 and 100. All choices use inner validation. Raw methods were rerun under these same settings. Both protocols and source hashes were recorded before fitting.','',
           'The coordinate map retains both shared and contrast directions. Stable pairs must agree across two training halves. The exact candidate-row quotient separately preserves multiplicities, the individual-answer numerator and the inverse map to all original identities. The notebook-inspired graph certificate requires AP=PB and an observable constant within each cell.','',
           '## Ranking results','',
           'MRR@25, averaged across four out-of-fold predictions per molecule. Higher is better. “If possible” chooses folded only when its inner-validation MRR is strictly better; ties keep raw.']
    diagnostics={}
    for rule,summary in result['results'].items():
        lines+=['',f'### {rule.capitalize()} working set','',
                '| Method | Raw | Folded | If possible | Fold chosen / 20 |',
                '|---|---:|---:|---:|---:|']
        for method,label in LABELS.items():
            values=[summary['mrr'][f'{rep}_{method}'] for rep in ['raw','folded','if_possible']]
            lines.append(f'| {label} | '+ ' | '.join(f'{v:.8f}' for v in values)+f' | {summary["accepted_folds"][method]} |')
        lines+=['',f'Unchanged merged FPNet: **{summary["mrr"]["fpnet_merged"]:.8f}**.','',
                '| Paired contrast | Difference | Descriptive 95% interval |',
                '|---|---:|---:|']
        for name,contrast in summary['comparisons'].items():
            lo,hi=contrast['interval']
            lines.append(f'| {name} | {contrast["difference"]:+.8f} | [{lo:+.8f}, {hi:+.8f}] |')
        per=json.loads((OUT/f'per-molecule-{rule}.json').read_text())
        baseline_comparisons={}
        for rep in ['raw','folded','if_possible']:
            for method in ['forward','v2']:
                name=f'{rep}_{method} minus fpnet_merged'
                if name in summary['comparisons']:continue
                contrast=paired_interval(per[f'{rep}_{method}'],per['fpnet_merged'])
                baseline_comparisons[name]=contrast
                lo,hi=contrast['interval']
                lines.append(f'| {name} | {contrast["difference"]:+.8f} | [{lo:+.8f}, {hi:+.8f}] |')
        diagnostics[f'{rule}_additional_baseline_comparisons']=baseline_comparisons
        records=[json.loads(p.read_text()) for p in sorted(OUT.glob(f'{rule}-*-*.json'))]
        counts=summary['pair_counts']
        lines+=['',f'Stable paired directions: {min(counts)}–{max(counts)} pairs per full training fit; {sum(v==0 for v in counts)}/20 fits used the unfurled identity map.','',
                '| Representation | V2 budget counts | Backward status, nonzero selected models | Selected branch | Accepted swaps |',
                '|---|---|---|---|---:|']
        for rep in ['raw','folded']:
            budgets=Counter();status=Counter();branch=Counter();swaps=0;footprints=[];reductions=[]
            for record in records:
                fitted=record['representations'][rep]
                choice=fitted['choices']['v2'];budget=choice['selected']['budget'];budgets[budget]+=1
                footprints.append([choice['fitted_coefficients'],choice['original_bit_count']])
                if budget:
                    p=fitted['native_proposals'][f'v2:{budget}']
                    status[p['backward_status']]+=1;branch[p['selected_branch']]+=1;swaps+=p['work']['accepted_swaps']
                for selected in fitted['choices'].values():
                    model=selected['model']
                    if 'original_rows' in model:reductions.append([model['original_rows'],model['quotient_rows']])
            lines.append(f'| {rep} | {dict(sorted(budgets.items()))} | {dict(status)} | {dict(branch)} | {swaps} |')
            diagnostics[f'{rule}_{rep}']=dict(budgets=dict(budgets),backward=dict(status),branch=dict(branch),accepted_swaps=swaps,
                                             v2_coefficient_and_original_bit_counts=footprints,selected_model_row_counts=reductions)
            if reductions:
                saved=[(a-b)/a for a,b in reductions]
                diagnostics[f'{rule}_{rep}']['row_reduction_fraction_range']=[min(saved),max(saved)]
        lines+=['','V2 support size and original-bit footprint for each full fit are retained in `diagnostics.json`; one folded coefficient may cover two raw bits. Zero-budget models deliberately use unchanged FPNet and do not use a selected native proposal.']
        for rep in ['raw','folded']:
            stats=diagnostics[f'{rule}_{rep}']
            variants=[r['representations'][rep] for r in records]
            tuning_differences=sum((v['choices']['forward']['selected']['budget'],v['choices']['forward']['selected']['penalty']) !=
                                   (v['choices']['v2']['selected']['budget'],v['choices']['v2']['selected']['penalty']) for v in variants)
            proposal_differences=sum(v['native_proposals'][f'forward:{k}']['support'] != v['native_proposals'][f'v2:{k}']['support']
                                     for v in variants for k in [1,2,4])
            stats['forward_v2_tuning_differences']=tuning_differences
            stats['forward_v2_full_proposal_differences']=proposal_differences
            lines+=['',f'{rep.capitalize()}: greedy and V2 chose different budget/penalty settings in {tuning_differences}/20 fits; their full-training supports differed in {proposal_differences}/60 matched-budget proposals. Inner selection can therefore change final rankings even when the selected full-training V2 branch is forward.']
            if 'row_reduction_fraction_range' in stats:
                lo,hi=stats['row_reduction_fraction_range']
                footprint=stats['v2_coefficient_and_original_bit_counts']
                lines+=['',f'{rep.capitalize()} selected-model row savings range: {100*lo:.6f}%–{100*hi:.6f}%. V2 covers more raw bits than fitted coefficients in {sum(b>a for a,b in footprint)}/20 full fits. These figures describe representation and computational sharing, not measured runtime.']
    lines+=['','## Interpretation and limits','',
            'The comparison that isolates search is folded Voracity versus folded greedy. Folded versus raw greedy isolates representation preparation within this pipeline. A lower sparse least-squares training loss does not guarantee a better molecule rank: selection uses squared margins, then listwise coefficients are refitted. The method retains the greedy training-loss candidate; it has no theorem guaranteeing validation or test MRR dominance.','',
            'This is a bounded working-set experiment, not a joint search over all 10226 bits. The variance rule favors variable bits; the hash rule is a second declared sensitivity check. They do not establish performance under every screening rule. Sparse budgets match fitted coefficients, not raw-bit coverage. Rotation and per-coordinate regularization can change fitted models even though the transform preserves information.','',
            'The earlier eight-feature listwise reference scored 0.85621864 on these development folds. It is context, not a newly tuned comparator. The current results must also be judged against that stronger archived model, not only against unchanged FPNet. No fresh ranking benefit, novelty or speed advantage follows from passing the mechanism checks.','',
            'Intervals resample molecules after averaging their four predictions. They condition on fitted models and do not include all refitting, development or multiple-comparison uncertainty. The old test molecules are development data now. The fresh 4096-test and 2048-validation reservation is unchanged and unopened.','',
            'The exact row quotient groups only identical feature rows with identical baseline offsets. Selected-model row counts are in `diagnostics.json`; construction and certificate costs would need inclusion in any future speed comparison. Row savings alone are not a speed benchmark.','',
            '## Mechanism checks and audit','',
            '- All 39 repository tests pass. The initial missing-module red runs and final intact run are archived.',
            '- Eight coordinate-removal/refusal checks fail their intended assertions, then pass after restoration. Two are distinct assertions against the same contrast-erasure mutation.',
            '- Seven quotient/certificate source mutations fail: multiplicity, individual numerator, exact equality, inverse lift, weighted scaling, observable compatibility and equitability.',
            '- On a learned contrast fixture, the live GIGI engine lowers one-coordinate residual loss from 0.9987767064 to 5.84e-31 for BOTH greedy and V2. Removing folding or its contrast breaks recovery. This is a planted numerical result, not a chemical accuracy result.',
            '- Native backward, swap and retention-route ablations also break their planted gates. The backward-only route changes more than one path; isolated retention source tests remain in the prior 14 Rust controls, whose source hashes were rechecked here.',
            '- The notebook graph test preserves the four-step walk count of 14, and refuses a query that distinguishes merged nodes.',
            f'- The completed audit verifies {audit["outer_reports"]} outer reports, {audit["native_retention_checks"]} native retention comparisons, {audit["inner_acceptance_checks"]} inner acceptance decisions, all receipt hashes, and zero overlap with fresh reserved identities.',
            '- Real-input full-versus-quotient loss, gradient and inverse-lift parity is checked independently for both working-set rules. See `audit.json` for measured numerical errors.','',
            '## Reproduction and provenance','',
            'See [reproduction instructions](FOLD_REPRODUCTION.md), [frozen coordinate protocol](FOLD_PROTOCOL.md), and [query-certificate amendment](FOLD_QUERY_CERTIFICATE_AMENDMENT.md). Evidence is in `evidence/fold-experiment/`. The exact native requests/responses remain in the local cache, hash-bound by each report. No production engine code or service was changed.','',
            'The conceptual clarification came from [Bee’s graph-fold notebook](https://www.davisgeometric.com/notebook/good-will-hunting-graph-fold): preserve the requested observable, rather than assuming correlation alone makes a safe quotient.','']
    (OUT/'diagnostics.json').write_text(json.dumps(diagnostics,indent=2)+'\n',encoding='utf-8')
    (ROOT/'docs/FOLD_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
    print('Wrote docs/FOLD_RESULTS.md and evidence/fold-experiment/diagnostics.json')


if __name__=='__main__':main()
