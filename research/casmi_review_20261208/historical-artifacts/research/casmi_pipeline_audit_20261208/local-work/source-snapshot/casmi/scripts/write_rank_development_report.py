"""Render audited frozen ranking CV results. No optimization or model selection."""
import json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'evidence/ranking-development-v2'


def main():
    summary=json.loads((OUT/'results.json').read_text());audit=json.loads((OUT/'audit.json').read_text())
    records=[json.loads((OUT/f'fold-{i}.json').read_text()) for i in range(5)]
    assert audit['outer_molecules']==1280 and not audit['fresh_holdout_opened']
    no_search_difference=all(summary['comparisons'][f'{o}_folded_v2 minus {o}_folded_forward']['interval']==[0.,0.] for o in ['gradient','hash'])
    lines=['# Ranking-aware Voracity: five-fold development results','',
           ('**Headline: no ranking advantage over greedy in this frozen development run.** Selected folded Voracity and folded forward have identical per-molecule reciprocal ranks within each access order.' if no_search_difference else 'The paired search comparisons below determine the evidence for a ranking advantage.'),'',
           'All 1280 previously opened molecules receive one out-of-fold prediction per method. This is development evidence. The fresh 4096-test and 2048-validation reservation remains sealed.','',
           f'The current cross-fitted eight-feature baseline has outer MRR@25 **{summary["mrr"]["strong_baseline"]:.8f}**. Every correction starts from the same stronger baseline in its fold.','',
           f'Gradient-priority V2 selects zero correction in {summary["zero_choices"]["gradient_folded_v2"]}/5 folds; fixed hash-order V2 does so in {summary["zero_choices"]["hash_folded_v2"]}/5. These are validation choices. A tie caused by selecting the baseline is not evidence that the nonzero algorithms are equivalent.','',
           '## Frozen comparison','',
           'Five outer folds, the existing 205-query inner validation split per fold, correction penalties 0.1/1.0 plus zero correction, sparse budget 2, four scheduled blocks and a maximum 12-coordinate working window. Each path has at most 192 support fits per window; V2 pays for and retains its scheduled greedy reference. The dense model uses the union of the same four blocks at greater coefficient capacity.','',
           'Raw and folded methods share measured scales, grouped feature access and block order. Folded coefficients can cover two original bits; raw-bit footprints are recorded separately. Each model visits about 40 coordinates of the 10226-coordinate catalog. Retaining the rest in a catalog does not mean this run searched them.','',
           'Models are selected only by inner-validation MRR. Ties prefer zero correction, then stronger regularization. The additional if-possible rule selects folded only for a strict inner-validation improvement over raw. Outer results never choose a model.']
    diagnostics={}
    for order in ['gradient','hash']:
        lines+=['',f'## {order.capitalize()} block order','',
                '| Method | Raw MRR | Folded MRR | If-possible MRR |',
                '|---|---:|---:|---:|']
        for method,label in [('forward','Ranking forward'),('forward_swap','Forward + swaps'),('v2','Ranking Voracity'),('dense','Dense listwise reference')]:
            values=[summary['mrr'][f'{order}_{rep}_{method}'] for rep in ['raw','folded','if_possible']]
            lines.append(f'| {label} | '+' | '.join(f'{v:.8f}' for v in values)+' |')
        lines+=['','| Paired contrast | Difference | Descriptive 95% interval |','|---|---:|---:|']
        for name,value in summary['comparisons'].items():
            if not name.startswith(order+'_'):continue
            lo,hi=value['interval'];lines.append(f'| {name} | {value["difference"]:+.8f} | [{lo:+.8f}, {hi:+.8f}] |')
        lines+=['','| Method | Raw zero corrections / 5 | Folded zero corrections / 5 | Fold chosen / 5 |','|---|---:|---:|---:|']
        for method in ['forward','forward_swap','v2','dense']:
            lines.append(f'| {method} | {summary["zero_choices"][f"{order}_raw_{method}"]} | {summary["zero_choices"][f"{order}_folded_{method}"]} | {summary["folded_acceptances"][f"{order}_if_possible_{method}"]} |')
        for rep in ['raw','folded']:
            counts=Counter();footprints=[];visited=[];penalties=Counter();loss_deltas=[];mrr_deltas=[];contrast_access=[]
            for r in records:
                key=f'{order}_{rep}_v2';selected=r['outer_models'][key];penalties[str(r['choices'][key]['penalty'])]+=1
                contrast_ids={p['columns'][1] for p in r['outer_stage']['bank']['pairs']}
                if not selected.get('zero_correction'):
                    footprints.append([len(selected['fit']['support']),len(selected['raw_bit_footprint'])])
                    counts['outer_nonzero']+=1
                    if rep=='folded':counts['outer_selected_contrasts']+=len(set(selected['fit']['support'])&contrast_ids)
                inner_contrasts={p['columns'][1] for p in r['inner_stage']['bank']['pairs']}
                for option_index,option in enumerate(r['inner_options'][key][1:],1):
                    model=option['model'];counts['inner_runs']+=1;visited.append(len(model['visited_coordinates']))
                    contrast_access.append(len(set(model['visited_coordinates'])&inner_contrasts))
                    forward=r['inner_options'][f'{order}_{rep}_forward'][option_index]
                    delta=model['fit']['loss']-forward['model']['fit']['loss'];loss_deltas.append(delta)
                    mrr_deltas.append(option['mrr']-forward['mrr'])
                    counts['lower_training_loss_than_forward']+=delta < -1e-10
                    counts['higher_inner_mrr_than_forward']+=option['mrr']>forward['mrr']
                    counts['lower_inner_mrr_than_forward']+=option['mrr']<forward['mrr']
                    if rep=='folded':counts['inner_selected_contrasts']+=len(set(model['fit']['support'])&inner_contrasts)
                    counts['retained_greedy']+=model['reference'].get('retained_greedy',False)
                    for trace in model['trace']:
                        for field in ['fits','reference_fits','group_trials','backward_steps','swaps']:counts[field]+=trace['work'].get(field,0)
                        counts['unfinished_windows']+=not trace['complete']
            diagnostics[f'{order}_{rep}']=dict(counts=counts,outer_penalties=penalties,outer_coefficient_and_bit_counts=footprints,
                                               inner_visited_range=[min(visited),max(visited)],
                                               inner_contrast_access_range=[min(contrast_access),max(contrast_access)],
                                               inner_training_loss_differences=loss_deltas,inner_mrr_differences=mrr_deltas)
            lines+=['',f'{rep.capitalize()} V2: {counts["inner_runs"]} nonzero inner candidate runs; the final candidate retained the scheduled greedy result in {counts["retained_greedy"]}. Visited-coordinate range {min(visited)}–{max(visited)}. Selected outer penalties/zero: {dict(penalties)}.']
            lines += ['',f'At the same penalty, V2 lowers training loss relative to forward in {counts["lower_training_loss_than_forward"]}/{counts["inner_runs"]} inner candidates; validation MRR is higher in {counts["higher_inner_mrr_than_forward"]} and lower in {counts["lower_inner_mrr_than_forward"]}.']
            if rep=='folded':
                lines += ['',f'The visited blocks expose {min(contrast_access)}–{max(contrast_access)} explicit contrast coordinates per inner candidate. Across the ten inner candidate fits, V2 selects {counts["inner_selected_contrasts"]} contrast coefficients in total; across selected nonzero outer fits, it selects {counts["outer_selected_contrasts"]}. A shared pair coordinate is not counted as a contrast.']
    lines+=['','## What this does and does not establish','',
            'Folded Voracity minus folded forward isolates the search comparison within the same representation, baseline and access policy. Folded forward minus raw forward measures the representation change under the fixed coefficient budget. The if-possible comparisons include inner model selection. The dense reference has greater capacity.','',
            'The gradient order is informed by training gradients; the fixed hash order changes that access preference while retaining training-learned groups. Agreement across orders is useful sensitivity evidence, not proof of neutrality. Different orders may expose different portions of the catalog. This run does not evaluate all 10226 features jointly or every cross-block combination.','',
            'A penalty at 0.1 or 1.0 is at a boundary of this deliberately small grid. Zero correction is offered explicitly. A rejection of nonzero corrections is a model-selection result, not a broken mechanism. The greedy safeguard is for a fixed training objective and policy, not an unseen-MRR guarantee.','',
            'The baseline, access policy and model selection differ from older least-squares experiments. Differences from those archived numbers cannot be attributed solely to the new objective. The original engineering table with only 32 external queries is not the accuracy comparator.','',
            'Intervals resample molecules 2000 times (seed 628431), conditioning on these fitted models. They omit full refitting uncertainty, repeated-partition variation, adaptive development and multiplicity adjustment. No fresh-test, leaderboard, novelty or speed claim follows.','',
            '## Audit and controls','',
            f'- Replayed {audit["nonzero_models_replayed"]} nonzero models and all zero corrections without fitting new coefficients.',
            f'- Rebuilt {audit["catalogs_rebuilt_from_training_only"]} catalogs from their allowed training data and replayed {audit["baseline_provenance_checks"]} baseline provenance records.',
            f'- Maximum absolute saved-objective discrepancy: {audit["maximum_objective_error"]:.3g}. All saved molecule scores and paired intervals reproduced.',
            f'- Verified {audit["greedy_retention_replays"]} V2 reference retentions, shared access, work limits, model choices and complete out-of-fold coverage.',
            f'- Verified {audit["dense_basis_equivalence_checks"]} raw/folded dense fits describe the same model within their numerical stationarity bounds; complete paired coordinates and L2 regularization make this an orthogonal change of basis.',
            '- All 76 repository tests pass. Seven study-source and five numerical-solver removal checks fail and pass after restoration; the 19 prior ranking checks remain tied to unchanged verified implementation hashes.',
            '- The first attempt stopped on numerical refusals. All five folds restarted under the documented solver amendment: the same objective, independently checked stationarity and Newton refinement when needed. Original sources, the completed first fold and refusal logs are retained; results are not mixed across attempts.',
            '- Fresh identities have zero overlap with the development cohort and remain unopened.','',
            '## Reproduction','',
            'Read [the frozen protocol](RANKING_DEVELOPMENT_PROTOCOL.md), [numerical amendment](RANKING_SOLVER_AMENDMENT.md) and [reproduction guide](RANKING_DEVELOPMENT_REPRODUCTION.md). Complete evidence, exact choices, source hashes and molecule-level scores are in `evidence/ranking-development-v2/`. The incomplete initial attempt is in `evidence/ranking-development/`. The implementation remains the Python reference; this study does not deploy a native engine change.','']
    (OUT/'diagnostics.json').write_text(json.dumps(diagnostics,indent=2)+'\n')
    (ROOT/'docs/RANKING_DEVELOPMENT_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
    print('Wrote audited development report')


if __name__=='__main__':main()
