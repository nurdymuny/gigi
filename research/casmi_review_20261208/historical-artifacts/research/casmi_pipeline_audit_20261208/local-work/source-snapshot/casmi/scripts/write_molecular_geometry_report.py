"""Render the audited geometry comparison; no fitting or model selection."""
import json,sys
from pathlib import Path
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'evidence/molecular-geometry'
sys.path.insert(0,str(ROOT))
from casmi.evaluation import paired_interval


def main():
    result=json.loads((OUT/'results.json').read_text());audit=json.loads((OUT/'audit.json').read_text())
    records=[json.loads((OUT/f'fold-{i}.json').read_text()) for i in range(5)]
    assert audit['all_scores_and_choices_reproduced'] and not audit['fresh_holdout_opened']
    per=json.loads((OUT/'per-molecule.json').read_text())
    dense_check=paired_interval(per['learned_dense'],per['strong_baseline'])
    lines=['# Herald/Prism-inspired molecular geometry: development results','',
           '**Headline: the shared geometry is implemented and passes its mechanism controls; this development run establishes no Voracity advantage over greedy.** Read the paired intervals below for the representation comparison.','',
           'A learned alignment and low-rank metric now sit above the unchanged FPNet output cache. Greedy and actual ranking Voracity receive exactly the same representation within each comparison. All 1280 opened molecules are scored once across five folds; the fresh holdout remains sealed.','',
           f'The unchanged stronger baseline scores **{result["mrr"]["strong_baseline"]:.8f} MRR@25**. The representation contrast is learned forward versus fixed forward; the search contrast is learned Voracity versus learned forward. These are different questions.','',
           '| Method | Fixed representation | Learned representation | Inner-selected representation |',
           '|---|---:|---:|---:|']
    for method,label in [('forward','Forward'),('forward_swap','Forward + swaps'),('v2','Voracity V2'),('dense','Dense listwise reference')]:
        values=[result['mrr'][f'{rep}_{method}'] for rep in ['fixed','learned','if_possible']]
        lines.append('| '+label+' | '+' | '.join(f'{v:.8f}' for v in values)+' |')
    lines+=['','| Paired contrast | MRR difference | Descriptive 95% interval |','|---|---:|---:|']
    for key,value in result['comparisons'].items():
        lo,hi=value['interval'];lines.append(f'| {key} | {value["difference"]:+.8f} | [{lo:+.8f}, {hi:+.8f}] |')
    lo,hi=dense_check['interval']
    lines+=['',f'The learned dense reference has a descriptive difference of {dense_check["difference"]:+.8f} versus the stronger baseline, with interval [{lo:+.8f}, {hi:+.8f}]. This additional contrast was computed after the frozen run to interpret its table entry; it is not a newly declared primary endpoint or a reason to select that model.']
    lines+=['','| Method | Fixed zero corrections / 5 | Learned zero corrections / 5 | Learned chosen / 5 |','|---|---:|---:|---:|']
    for method in ['forward','forward_swap','v2','dense']:
        lines.append(f'| {method} | {result["zero_choices"][f"fixed_{method}"]} | {result["zero_choices"][f"learned_{method}"]} | {result["learned_acceptances"][method]} |')
    diagnostics={'post_run_descriptive_dense_vs_baseline':dense_check}
    for rep in ['fixed','learned']:
        counts=Counter();deltas=[];gaps=[]
        for r in records:
            for j in [1,2]:
                a=r['inner_options'][f'{rep}_v2'][j];b=r['inner_options'][f'{rep}_forward'][j]
                delta=a['model']['fit']['loss']-b['model']['fit']['loss'];deltas.append(delta)
                counts['lower_training_loss_than_forward']+=delta < -1e-10
                counts['higher_inner_mrr_than_forward']+=a['mrr']>b['mrr']
                counts['lower_inner_mrr_than_forward']+=a['mrr']<b['mrr']
                for key in ['fits','backward_steps','group_trials','swaps','newton_steps']:
                    counts[key]+=a['model']['work'].get(key,0)
                counts['mean_axis_coefficients']+=sum(i<8 for i in a['model']['fit']['support'])
                counts['context_axis_coefficients']+=sum(i>=8 for i in a['model']['fit']['support'])
            if rep=='learned':
                m=r['outer_stage']['representations'][rep]['model'];l=np.array(m['head'])
                gaps.append(dict(fold=r['fold'],matched_training_distance=float(np.trace(l.T@np.array(m['positive_covariance'])@l)),
                                 hard_negative_training_distance=float(np.trace(l.T@np.array(m['negative_scatter'])@l)),
                                 multiview_training_queries=m['multiview_training_queries']))
        diagnostics[rep]=dict(counts=counts,inner_training_loss_differences=deltas,training_metric_diagnostics=gaps)
    lines+=['','## What was built','',
            'The input builder accounts for 8074 individual spectral views and all 9798 cached outputs, including polarity-specific merged views. It makes no new encoder calls. A fixed, label-independent sparse signed sketch maps every source bit into 64 coordinates. This compression is lossy.','',
            'Training matches learn a query-to-candidate alignment. Positive residual covariance and repeated-view covariance define the regularized denominator of a generalized eigenproblem; hard-negative residual scatter defines its numerator. Eight learned axes give a low-rank positive-semidefinite distance. This is a concrete metric-learning construction, not a claim that the implementation establishes a full Riemannian manifold.','',
            'Eight ordinary distance-energy coordinates and eight reliability-adjusted coordinates remain separate. The control uses the first eight fixed sketch axes, zero alignment, and the same two blocks. Both representations are centered per query and scaled using allowed training molecules. All 16 coordinates are searched; no selector-specific screen is used.','',
            'The trained ranker can assign signed weights to these coordinates. Its final score is therefore not itself constrained to be a metric distance. The repeated-view term treats variation as a regularizer while retaining both evidence blocks; it does not prove that every view difference is nuisance.','',
            '## Search diagnostics','']
    for rep in ['fixed','learned']:
        value=diagnostics[rep]
        c=value['counts'];lines += [f'- {rep.capitalize()} V2 lowered training loss relative to forward in {c["lower_training_loss_than_forward"]}/10 inner candidates; validation MRR was higher in {c["higher_inner_mrr_than_forward"]} and lower in {c["lower_inner_mrr_than_forward"]}.',
            f'- {rep.capitalize()} V2 executed {c["backward_steps"]} backward steps, {c["group_trials"]} group trials and {c["swaps"]} accepted swap iterations across those candidates. It selected {c["mean_axis_coefficients"]} ordinary and {c["context_axis_coefficients"]} contextual coefficients in total.']
    lines+=['','Swap counts include improvements within trial paths started from different supports; they are not counts of improvements over the final greedy answer. The training-loss comparisons above measure that separate question.']
    lines+=['','## Evaluation boundaries','',
            'Geometry, alignment, scales and hard negatives are learned separately inside each inner-fit and outer-training stage. The stronger baseline reuses unchanged, provenance-checked cross-fitted models. Correction penalties are 0.1/1.0 plus zero. Ties prefer zero, then stronger regularization. Representation selection uses inner validation only; ties prefer fixed.','',
            'Sparse methods have two coefficients and at most 256 support fits. Dense has 16 coefficients and is a higher-capacity reference. The study evaluates this one frozen geometry configuration and projection seed, not all metric learners or all 10226-bit directions. A representation gain belongs to the representation; an additional Voracity gain must be measured against greedy using the same geometry.','',
            'The fixed control takes eight sketch axes; the learned head can combine all 64 sketch coordinates into eight axes. The representation contrast therefore includes subspace construction, alignment and metric scaling together. It does not isolate a curvature effect or establish superiority over other learned representations.','',
            'Two queries have no usable encoder views and no candidates. They stay in the scored cohort, contribute zero reciprocal rank and receive no geometric correction. Single-view queries have no measured repeated-view variation; an empirical variance of zero is not evidence of certainty.','',
            'The 2000-draw paired intervals condition on these fitted development models. They do not include all refitting, adaptive-development or multiple-comparison uncertainty. No fresh-test, leaderboard, novelty, causal or speed claim is made. The implementation is a Python reference; no native GIGI deployment occurs.','',
            '## Verification','',
            '- All 86 repository tests pass. Nine geometry-removal controls fail their intended assertions, with intact/restored passes. Earlier ranking and solver controls remain tied to unchanged sources.',
            f'- Rebuilt {audit["learned_heads_rebuilt"]} learned heads and replayed {audit["ranking_fits_replayed"]} nonzero ranking fits without optimizing new ranking coefficients.',
            f'- Verified {audit["shared_matrix_hashes_verified"]} actual selector-input hashes. Maximum objective discrepancy: {audit["maximum_objective_error"]:.3g}; maximum discrepancy from an independent distance-block formula: {audit["maximum_independent_feature_error"]:.3g}.',
            '- Reproduced all scores, choices and paired intervals. Checked the original encoder-cache hash and fresh-reservation boundary.','',
            '## Reproduction','',
            'Read [the frozen protocol](MOLECULAR_GEOMETRY_PROTOCOL.md) and [complete reproduction instructions](MOLECULAR_GEOMETRY_REPRODUCTION.md). Exact heads, scatters, scales, coefficients, choices, scores and hashes are under `evidence/molecular-geometry/`. Raw arrays remain in the local AppData cache.','']
    (OUT/'diagnostics.json').write_text(json.dumps(diagnostics,indent=2)+'\n')
    (ROOT/'docs/MOLECULAR_GEOMETRY_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
    print('Wrote audited molecular geometry report')


if __name__=='__main__':main()
