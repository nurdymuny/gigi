"""Replay all geometry and ranking receipts without fitting new ranking weights."""
import os
os.environ['OPENBLAS_NUM_THREADS']='4';os.environ['OMP_NUM_THREADS']='4'
import sys,json
from pathlib import Path
import numpy as np
from scipy import sparse
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.run_molecular_geometry import require_freeze,load_inputs,prepare,OUT,PRIOR,METHODS,CACHE
from scripts.run_bit_dense_gate import sha
from casmi.rank_study import assert_partition,choose_option
from casmi.rank_certified import RankProblem
from casmi.bit_experiment import listwise_value_gradient
from casmi.evaluation import paired_interval


def main():
    require_freeze();data,inputs,base,fresh=load_inputs();index={g['key']:i for i,g in enumerate(data.groups)}
    seen=set();per={};fits=0;heads=0;max_error=0.;max_block_error=0.;shared=0
    for fold in range(5):
        r=json.loads((OUT/f'fold-{fold}.json').read_text());prior=json.loads((PRIOR/f'fold-{fold}.json').read_text())
        for key in ['train','test','inner_validation']:assert r[key]==prior[key]
        assert_partition(set(r['train']),set(r['test']),set(r['inner_validation']),fresh)
        assert not seen&set(r['test']);seen.update(r['test'])
        train=[index[k] for k in r['train']];hold=[index[k] for k in r['inner_validation']]
        external=[index[k] for k in r['test']];held=set(hold);fit=[i for i in train if i not in held]
        for stage_name,training,testing in [('inner',fit,hold),('outer',train,external)]:
            stage=prepare(data,inputs,base,prior,training,testing,stage_name);saved=r[stage_name+'_stage']
            assert stage['saved']['training_ids']==saved['training_ids'] and stage['saved']['available_ids']==saved['available_ids']
            assert stage['saved']['external_ids']==saved['external_ids'];rows=stage['rows']
            for rep in ['fixed','learned']:
                actual=stage['saved']['representations'][rep];recorded=saved['representations'][rep]
                assert actual['training_matrix_sha256']==recorded['training_matrix_sha256']
                np.testing.assert_array_equal(actual['scale'],recorded['scale'])
                for field in actual['model']:
                    if isinstance(actual['model'][field],np.ndarray):np.testing.assert_array_equal(actual['model'][field],recorded['model'][field])
                    else:assert actual['model'][field]==recorded['model'][field]
                model=recorded['model'];head=np.array(model['head']);bias=np.array(model['bias']);scale=np.array(recorded['scale'])
                if rep=='learned':
                    a=np.array(model['negative_scatter']);c=np.array(model['regularized_covariance'])
                    np.testing.assert_allclose(a@head,(c@head)*np.array(model['eigenvalues']),atol=1e-8,rtol=1e-8)
                    assert set(model['training_ids'])<=set(training)
                    assert model['training_keys']==[inputs['keys'][i] for i in model['training_ids']]
                    assert all(inputs['measured'][i] for i in model['training_ids']);heads+=1
                # Independent formula: project each side separately, then subtract.
                for i in training+testing:
                    lo,hi=inputs['starts'][i:i+2];vlo,vhi=inputs['view_starts'][i:i+2]
                    if hi==lo:continue
                    if not inputs['measured'][i]:assert np.all(stage['features'][rep][lo:hi]==0);continue
                    delta=inputs['candidates'][lo:hi]@head-inputs['query'][i]@head-bias@head
                    energy=-delta*delta;views=inputs['views'][vlo:vhi]@head
                    reliability=1+np.var(views,axis=0)
                    independently=np.concatenate([energy,energy/reliability],axis=1)
                    independently=(independently-independently.mean(axis=0))/scale
                    error=float(np.max(abs(independently-stage['features'][rep][lo:hi])))
                    max_block_error=max(max_block_error,error)
                    np.testing.assert_allclose(independently,stage['features'][rep][lo:hi],atol=1e-9,rtol=1e-9)
                for method in METHODS:
                    key=f'{rep}_{method}'
                    if stage_name=='inner':
                        options=r['inner_options'][key];assert [v['penalty'] for v in options]==[None,.1,1.]
                        chosen=choose_option(options);assert r['choices'][key]==dict(penalty=chosen['penalty'],inner_mrr=chosen['mrr'])
                    else:options=[dict(model=r['outer_models'][key],penalty=r['choices'][key]['penalty'],rr=r['scores'][key])]
                    for option in options:
                        if option['model'].get('zero_correction'):
                            assert option['rr']==stage['baseline_rr'];continue
                        entry=option['model'];f=entry['fit'];support=f['support'];coef=np.array(f['coefficients']);penalty=option['penalty']
                        assert entry['geometry_sha256']==recorded['training_matrix_sha256'];shared+=1
                        assert len(support)==len(set(support)) and set(support)<=set(range(16))
                        if method!='dense':assert len(support)<=2
                        assert entry['work']['fits']<=256 and entry['complete']
                        x=stage['features'][rep][rows];offset=stage['offset'][rows]
                        p=RankProblem(x,offset,stage['starts'],stage['truth'],penalty)
                        objective,gradient=p.evaluate(coef,support,False)
                        np.testing.assert_allclose(objective,f['loss'],rtol=0,atol=1e-9)
                        reference=listwise_value_gradient(coef,sparse.csr_matrix(x[:,support]),offset,stage['starts'],stage['truth'],penalty)[0]
                        max_error=max(max_error,abs(reference-f['loss']))
                        np.testing.assert_allclose(reference,f['loss'],rtol=0,atol=1e-9)
                        gap=float(gradient@gradient/(2*penalty));assert gap<=1e-10
                        np.testing.assert_allclose(gap,entry['gap_bound'],rtol=1e-12,atol=1e-20)
                        scores=stage['offset'].copy();erows=data.rows(testing)
                        scores[erows]+=stage['features'][rep][erows][:,support]@coef
                        assert data.scores(scores,testing)==option['rr']
                        if stage_name=='inner':np.testing.assert_allclose(option['mrr'],np.mean(list(option['rr'].values())),rtol=0,atol=1e-15)
                        fits+=1
                if stage_name=='inner':
                    for j in [1,2]:
                        values={m:r['inner_options'][f'{rep}_{m}'][j]['model']['fit']['loss'] for m in METHODS}
                        assert values['v2']<=values['forward']+1e-10
                        assert values['forward_swap']<=values['forward']+1e-10
                        assert values['dense']<=min(values.values())+1e-8
            if stage_name=='outer':assert r['scores']['strong_baseline']==stage['baseline_rr']
        for method in METHODS:
            chosen='learned' if r['choices'][f'learned_{method}']['inner_mrr']>r['choices'][f'fixed_{method}']['inner_mrr'] else 'fixed'
            assert r['acceptance'][method]==chosen and r['scores'][f'if_possible_{method}']==r['scores'][f'{chosen}_{method}']
        for name,rr in r['scores'].items():assert set(rr)==set(r['test']);per.setdefault(name,{}).update(rr)
        print(f'audited geometry fold {fold}',flush=True)
    assert seen==set(index) and per==json.loads((OUT/'per-molecule.json').read_text())
    summary=json.loads((OUT/'results.json').read_text())
    for key,rr in per.items():np.testing.assert_allclose(summary['mrr'][key],np.mean(list(rr.values())),atol=1e-14,rtol=0)
    for key,value in summary['comparisons'].items():a,b=key.split(' minus ');assert value==paired_interval(per[a],per[b])
    controls=0
    for name in ['molecular-geometry-controls','rank-controls','rank-solver']:
        receipt=json.loads((ROOT/f'evidence/{name}/summary.json').read_text())
        for path,digest in receipt['sources_sha256'].items():assert sha(ROOT/path)==digest
        for check in receipt['records']:
            if check['name'] in ['intact','restored']:assert check['exit_code']==0
            else:assert check['exit_code']!=0 and check['assertion_failed'];controls+=1
    report=dict(molecules=len(seen),learned_heads_rebuilt=heads,ranking_fits_replayed=fits,shared_matrix_hashes_verified=shared,
                maximum_objective_error=max_error,maximum_independent_feature_error=max_block_error,
                source_removal_checks_verified=controls,fresh_holdout_opened=False,encoder_cache_unchanged=True,
                all_scores_and_choices_reproduced=True,new_ranking_fits=0)
    (OUT/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
