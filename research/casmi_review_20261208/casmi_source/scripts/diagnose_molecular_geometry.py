"""Audit search completeness and representation losses; no new external ranker."""
import os
os.environ['OPENBLAS_NUM_THREADS']='4';os.environ['OMP_NUM_THREADS']='4'
import argparse,json,sys,time
from pathlib import Path
import numpy as np
from scipy import sparse
from scipy.special import expit
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.run_molecular_geometry import load_inputs,baseline_predictions,require_freeze as original_freeze,OUT as STUDY,PRIOR,CACHE
from scripts.run_bit_dense_gate import sha
from casmi.molecular_geometry import materialize,array_sha
from casmi.rank_certified import RankProblem,Fit
from casmi.geometry_diagnosis import exhaust_supports,pair_geometry
from casmi.ranking import stable_rank
OUT=ROOT/'evidence/molecular-diagnosis'


def frozen():
    original_freeze()
    paths=['docs/GEOMETRY_DIAGNOSIS_PROTOCOL.md','scripts/diagnose_molecular_geometry.py','casmi/geometry_diagnosis.py',
           'tests/test_geometry_diagnosis.py','casmi/rank_certified.py','casmi/rank_voracity.py','casmi/molecular_geometry.py']
    return dict(sources={p:sha(ROOT/p) for p in paths},study_freeze=sha(STUDY/'freeze.json'),
                study_results=sha(STUDY/'results.json'),folds={str(i):sha(STUDY/f'fold-{i}.json') for i in range(5)},
                inputs=sha(CACHE/'manifest.json'),reservation=sha(ROOT/'evidence/bit-holdout/reservation.csv'))


def check():
    assert json.loads((OUT/'freeze.json').read_text())==frozen(),'diagnostic or original sources changed'


def unpack_fit(value):return Fit(tuple(value['support']),np.array(value['coefficients']),value['loss'])


def context(data,base,r,prior,stage_name):
    info=r[stage_name+'_stage'];train=info['training_ids'];external=info['external_ids']
    offset=baseline_predictions(data,base,prior[stage_name+'_stage'],train,external)
    return info,offset


def exhaustive_fold(fold):
    check();path=OUT/f'search-{fold}.json'
    if path.exists():raise ValueError('completed search diagnostic exists')
    data,inputs,base,_=load_inputs();r=json.loads((STUDY/f'fold-{fold}.json').read_text());prior=json.loads((PRIOR/f'fold-{fold}.json').read_text())
    cases=[];started=time.perf_counter()
    for stage in ['inner','outer']:
        info,offset=context(data,base,r,prior,stage);rep=info['representations']['learned']
        x=materialize(inputs,rep['model'],info['training_ids'])/np.array(rep['scale'])
        ids=info['available_ids'];rows=data.rows(ids);x=x[rows]
        assert array_sha(x)==rep['training_matrix_sha256']
        lengths=data.lengths[ids];starts=np.r_[0,np.cumsum(lengths)[:-1]];truth=starts+inputs['truth'][ids]
        if stage=='inner':options=r['inner_options']['learned_forward'][1:]
        else:
            model=r['outer_models']['learned_forward']
            options=[] if model.get('zero_correction') else [dict(penalty=r['choices']['learned_forward']['penalty'],model=model)]
        for option in options:
            p=RankProblem(x,offset[rows],starts,truth,option['penalty'],max_fits=512)
            result=exhaust_supports(p,unpack_fit(option['model']['fit']))
            assert result['supports_checked']==137
            result.update(stage=stage,penalty=option['penalty'],matrix_sha256=array_sha(x))
            cases.append(result);print(f'fold {fold}: {stage} penalty {option["penalty"]}, all 137 supports audited',flush=True)
    check();path.write_text(json.dumps(dict(fold=fold,cases=cases,elapsed_seconds=time.perf_counter()-started,new_external_scores=0),indent=2)+'\n')


def compression():
    check();path=OUT/'compression-pairs.json'
    if path.exists():raise ValueError('completed compression diagnostic exists')
    data,inputs,base,_=load_inputs();root=CACHE.parent
    old=json.loads((CACHE/'manifest.json').read_text())
    source=root/'pilot-v1/fpnet-predictions.npz';pool=root/'baseline/assets/casmi26-v2-pool/pool_fp.npy'
    assert sha(source)==old['source_logits_sha256'] and sha(pool)==old['source_fingerprints_sha256']
    with np.load(source) as loaded:logits=loaded['z']
    packed=np.load(pool,mmap_mode='r');projection=sparse.load_npz(CACHE/'projection.npz')
    alignment=json.loads((root/'bits-v1/development/view-alignment.json').read_text())
    records=[];training=[];correlations=[];excluded=[]
    for fold in range(5):
        r=json.loads((STUDY/f'fold-{fold}.json').read_text());prior=json.loads((PRIOR/f'fold-{fold}.json').read_text())
        info,offset=context(data,base,r,prior,'outer');rep=info['representations']['learned'];model=rep['model']
        head=np.array(model['head']);bias=np.array(model['bias']);scale=np.array(rep['scale'])
        c=np.array(model['regularized_covariance']);s2=float(np.trace(head.T@c@head)/8)
        remainder=s2*np.linalg.solve(c,np.eye(64))-head@head.T
        assert np.linalg.eigvalsh(remainder).min()>-1e-8
        features=materialize(inputs,model,info['training_ids'])/scale
        rr_training=data.scores(offset,info['training_ids']);numerator=[];correct_numerator=[];p_energy=[];correct_p=[]
        for i,negative_rows in zip(model['training_ids'],model['negative_rows']):
            lo,hi=inputs['starts'][i:i+2];t=lo+inputs['truth'][i]
            n=(inputs['candidates'][negative_rows]-inputs['query'][i]-bias)@head
            positive=(inputs['candidates'][t]-inputs['query'][i]-bias)@head
            a=float(np.mean(np.sum(n*n,axis=1)));p=float(positive@positive)
            numerator.append(a);p_energy.append(p)
            is_correct=rr_training[data.groups[i]['key']]==1.
            if is_correct:correct_numerator.append(a);correct_p.append(p)
        a_trace=float(np.trace(head.T@np.array(model['negative_scatter'])@head))
        np.testing.assert_allclose(np.mean(numerator),a_trace,rtol=1e-10,atol=1e-10)
        training.append(dict(fold=fold,queries=len(numerator),already_correct=len(correct_numerator),
                             already_correct_fraction=len(correct_numerator)/len(numerator),
                             negative_scatter_energy_share=sum(correct_numerator)/sum(numerator),
                             positive_scatter_energy_share=sum(correct_p)/sum(p_energy)))
        # Equal molecule weights, as in training feature scaling.
        moment=sum(features[data.starts[i]:data.starts[i+1]].T@features[data.starts[i]:data.starts[i+1]]/data.lengths[i]
                   for i in info['available_ids'])/len(info['available_ids'])
        correlation=moment/np.sqrt(np.outer(np.diag(moment),np.diag(moment)))
        correlations.append(dict(fold=fold,ordinary_context_correlation=[float(correlation[j,j+8]) for j in range(8)],
                                  feature_covariance_eigenvalues=np.linalg.eigvalsh(moment).tolist()))
        for i in info['external_ids']:
            g=data.groups[i];lo,hi=inputs['starts'][i:i+2];answer=int(inputs['truth'][i])
            if not inputs['measured'][i] or answer<0 or hi-lo<2:
                excluded.append(dict(key=g['key'],measured=bool(inputs['measured'][i]),answer_available=answer>=0,candidates=int(hi-lo)));continue
            order=stable_rank(offset[lo:hi],g['candidates'])
            wrong=next(j for j in order if j!=answer)
            bits=np.unpackbits(packed[np.asarray([g['pids'][answer],g['pids'][wrong]],dtype=int)],axis=1,bitorder='big')[:,:logits.shape[1]].astype(float)
            a=alignment[i];start=a['start']+a['singles'];z=logits[start:start+a['merges']].astype(float)
            probability=expit(z).mean(axis=0);mean_logit=z.mean(axis=0)
            pair=pair_geometry(bits[0],bits[1],probability,projection,head,bias,mean_logit)
            projected=np.asarray(projection.T.dot(bits.T)).T
            np.testing.assert_allclose(projected,inputs['candidates'][[lo+answer,lo+wrong]],atol=1e-10,rtol=1e-10)
            np.testing.assert_allclose(projection.T@probability,inputs['query'][i],atol=1e-10,rtol=1e-10)
            ct=projected[0]-inputs['query'][i]-bias;cw=projected[1]-inputs['query'][i]-bias
            pair['omitted_axes_margin']=float(cw@remainder@cw-ct@remainder@ct)
            pair['completed_metric_margin']=pair['omitted_axes_margin']+pair['learned_distance_margin']
            vlo,vhi=inputs['view_starts'][i:i+2];view=inputs['views'][vlo:vhi]@head
            centered=view-view.mean(axis=0);cov=centered.T@centered/len(view)
            total=float(np.sum(cov**2));pair['view_covariance_offdiagonal_fraction']=float(np.sum((cov-np.diag(np.diag(cov)))**2)/total) if total>1e-20 else None
            raw_ct=ct@head;raw_cw=cw@head;energy_difference=raw_cw**2-raw_ct**2
            contextual=energy_difference/(1+np.diag(cov))
            np.testing.assert_allclose(contextual,energy_difference/(1+np.var(view,axis=0)),atol=1e-10)
            pair.update(key=g['key'],fold=fold,wrong_key=g['candidates'][wrong],baseline_correct=bool(order[0]==answer),
                        baseline_pair_margin=float(offset[lo+answer]-offset[lo+wrong]),single_views=len(view))
            records.append(pair)
        print(f'compression pairs audited for fold {fold}',flush=True)
    assert len(records)+len(excluded)==1280 and len({v['key'] for v in records})==len(records)
    check();path.write_text(json.dumps(dict(pairs=records,excluded=excluded,training_objective=training,feature_correlations=correlations,
                                           fresh_holdout_opened=False,new_ranker_scores=0),indent=2,allow_nan=False)+'\n')


def describe(values):
    values=np.array([v for v in values if v is not None],float)
    return dict(n=len(values),quantiles=dict(zip(['min','p10','median','p90','max'],np.quantile(values,[0,.1,.5,.9,1]).tolist()))) if len(values) else dict(n=0)


def summarize():
    check()
    if (OUT/'results.json').exists():raise ValueError('diagnostic results exist')
    search=[json.loads((OUT/f'search-{i}.json').read_text()) for i in range(5)]
    cases=[c for r in search for c in r['cases']];compression=json.loads((OUT/'compression-pairs.json').read_text())
    subsets={}
    for name,rows in [('all',compression['pairs']),('baseline_errors',[r for r in compression['pairs'] if not r['baseline_correct']]),
                      ('baseline_correct',[r for r in compression['pairs'] if r['baseline_correct']])]:
        transitions={}
        for a,b in [('logit_margin','probability_distance_margin'),('probability_distance_margin','sketch_distance_margin'),
                    ('sketch_distance_margin','aligned_sketch_distance_margin'),('aligned_sketch_distance_margin','learned_distance_margin'),
                    ('learned_distance_margin','completed_metric_margin')]:
            transitions[a+' -> '+b]=dict(favorable_before=sum(r[a]>1e-10 for r in rows),favorable_after=sum(r[b]>1e-10 for r in rows),
                                        favorable_to_unfavorable=sum(r[a]>1e-10 and r[b]<-1e-10 for r in rows),
                                        unfavorable_to_favorable=sum(r[a]<-1e-10 and r[b]>1e-10 for r in rows))
        subsets[name]=dict(pairs=len(rows),raw_aliases=sum(r['raw_squared_separation']==0 for r in rows),
                           new_sketch_aliases=sum(r['raw_squared_separation']>0 and r['sketch_squared_separation']<1e-20 for r in rows),
                           new_head_aliases=sum(r['sketch_squared_separation']>1e-20 and r['head_squared_separation']<1e-20 for r in rows),
                           new_energy_aliases=sum(r['head_squared_separation']>1e-20 and r['energy_difference_norm']<1e-12 for r in rows),
                           sketch_distance_ratio=describe([r['sketch_squared_separation']/r['raw_squared_separation'] for r in rows if r['raw_squared_separation']>0]),
                           head_span_fraction=describe([r['head_span_fraction'] for r in rows]),
                           view_covariance_offdiagonal_fraction=describe([r['view_covariance_offdiagonal_fraction'] for r in rows]),transitions=transitions)
    result=dict(search=dict(cases=len(cases),supports_per_case=137,all_support_fits=sum(r['supports_checked'] for r in cases),
                            cases_with_improvement_over_1e_8=sum(r['measured_improvement']>1e-8 for r in cases),
                            maximum_measured_improvement=max(r['measured_improvement'] for r in cases),
                            maximum_possible_improvement_bound=max(r['possible_improvement_upper_bound'] for r in cases),
                            positive_pair_interactions=[r['positive_pair_interactions'] for r in cases],
                            maximum_pair_interaction=max(r['maximum_pair_interaction'] for r in cases)),
                compression=subsets,excluded=compression['excluded'],training_objective=compression['training_objective'],
                ordinary_context_correlation=describe([v for r in compression['feature_correlations'] for v in r['ordinary_context_correlation']]),
                fresh_holdout_opened=False,new_external_ranker_scores=0)
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();g=parser.add_mutually_exclusive_group(required=True)
    g.add_argument('--prepare',action='store_true');g.add_argument('--fold',type=int,choices=range(5));g.add_argument('--compression',action='store_true');g.add_argument('--summarize',action='store_true')
    args=parser.parse_args()
    if args.prepare:
        OUT.mkdir(exist_ok=True);value=frozen();path=OUT/'freeze.json'
        if path.exists():assert json.loads(path.read_text())==value
        else:path.write_text(json.dumps(value,indent=2)+'\n')
        print('Diagnostic scope and sources frozen; original study unchanged')
    elif args.fold is not None:exhaustive_fold(args.fold)
    elif args.compression:compression()
    else:summarize()
