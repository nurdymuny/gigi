"""Post-fit F2 mechanism diagnosis. No fitting or fresh measurement access."""
import os,sys,json,hashlib
os.environ['OMP_NUM_THREADS']='2';os.environ['OPENBLAS_NUM_THREADS']='2'
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse
WORK=Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
OUT=Path(__file__).resolve().parent
CACHE=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26'
sys.path.insert(0,str(WORK))
from scripts.run_fragment_f2 import offsets,Dataset,KAPPAS
from casmi.ranking import stable_rank

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def distribution(a):
    a=np.asarray(a,float)
    return dict(n=len(a),positive=int((a>1e-12).sum()),negative=int((a< -1e-12).sum()),
                mean=float(a.mean()) if len(a) else None,
                quantiles=dict(zip(('min','q25','median','q75','q95','max'),np.quantile(a,[0,.25,.5,.75,.95,1]).tolist())) if len(a) else {})
def ranks(data,scores):
    return data.scores(scores,list(range(len(data.groups))))
def compare(data,a,b):
    ra=ranks(data,a);rb=ranks(data,b);d=np.array([ra[g['key']]-rb[g['key']] for g in data.groups])
    return dict(mrr_first=float(np.mean(list(ra.values()))),mrr_reference=float(np.mean(list(rb.values()))),
                difference=float(d.mean()),better=int((d>0).sum()),worse=int((d<0).sum()),equal=int((d==0).sum()),
                top1_first=sum(v==1 for v in ra.values()),top1_reference=sum(v==1 for v in rb.values()))
def predict(data,matrix,offset,external,available,model):
    x=matrix.copy()
    for qi,(a,b) in enumerate(zip(data.starts[:-1],data.starts[1:])):
        if b>a:x[a:b]-=x[a:b].mean(axis=0)
        if not available[qi]:x[a:b]=0.
    x/=np.array(model['scale']);rows=data.rows(external);scores=offset.copy()
    scores[rows]+=x[rows]@np.array(model['coefficients'])
    for i in external:
        if not available[i]:scores[data.starts[i]:data.starts[i+1]]=offset[data.starts[i]:data.starts[i+1]]
    return scores

def main():
    evidence=WORK/'evidence/fragment-f2';root=CACHE/'bits-v1/development'
    freeze=read(evidence/'feature-freeze.json')
    for p,h in freeze['sources'].items():assert sha(WORK/p)==h,('F2 source changed',p)
    for i,h in freeze['prior_folds'].items():assert sha(WORK/f'evidence/ranking-development-v2/fold-{i}.json')==h
    reservation=WORK/'evidence/bit-holdout/reservation.csv';expected='a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
    assert sha(reservation)==expected
    fresh=set(pd.read_csv(reservation).official_key);manifest=read(root/'manifest.json')
    groups=read(root/'groups.json');assert not fresh&{g['key'] for g in groups}
    for n in ('groups.json','layout.npz','base8.npz'):assert sha(root/n)==manifest['files'][n]
    layout=np.load(root/'layout.npz');data=Dataset(groups,layout['lengths'],layout['baseline']);base=sparse.load_npz(root/'base8.npz')
    census=read(evidence/'common-spectrum-census.json');available=np.array([r['common_spectra']>0 for r in census['records']])
    assert census['queries']==len(groups)==1280
    assert census['feature_freeze_sha256']==sha(evidence/'feature-freeze.json')
    banks={m:[] for m in ('greedy','voracity','milp')};feature_sources={}
    for i,record in enumerate(census['records']):
        assert record['index']==i and record['key']==groups[i]['key'] and record['candidates']==len(groups[i]['candidates'])
        p=CACHE/'fragment-f2-v2/queries'/f'{i:04d}.npz';assert sha(p)==record['features_sha256']
        feature_sources[p.name]=record['features_sha256']
        with np.load(p) as f:
            for m in banks:banks[m].append(f[m])
    banks={m:np.concatenate(v,axis=1) for m,v in banks.items()}
    n=len(data.baseline);saved={m:np.full(n,np.nan) for m in ('baseline','greedy','voracity','milp')}
    variants={host:{name:np.full(n,np.nan) for name in ('all','objective','coverage','support','ppm')} for host in ('greedy','voracity')}
    coefficients=[]
    for fold in range(5):
        result=read(evidence/f'fold-{fold}.json');prior=read(WORK/f'evidence/ranking-development-v2/fold-{fold}.json')
        train=result['training'];external=result['external'];rows=data.rows(external)
        offset=offsets(data,base,prior['outer_stage'],train,external);saved['baseline'][rows]=offset[rows]
        for method in ('greedy','voracity','milp'):
            model=result['outer_models'][method];ki=KAPPAS.index(result['choices'][method]['kappa'])
            own=predict(data,banks[method][ki],offset,external,available,model)
            assert hashlib.sha256(own[rows].astype('<f8').tobytes()).hexdigest()==model['candidate_scores_sha256']
            assert data.scores(own,external)==model['rr'];saved[method][rows]=own[rows]
            coefficients.append(dict(fold=fold,method=method,kappa=KAPPAS[ki],
                standardized_coefficients=model['coefficients'],unscaled_coefficients=(np.array(model['coefficients'])/model['scale']).tolist()))
            if method not in variants:continue
            alternate='voracity' if method=='greedy' else 'greedy'
            for name,col in [('all',None),('objective',4),('coverage',5),('support',6),('ppm',7)]:
                matrix=banks[alternate][ki] if col is None else banks[method][ki].copy()
                if col is not None:matrix[:,col]=banks[alternate][ki,:,col]
                scores=predict(data,matrix,offset,external,available,model);variants[method][name][rows]=scores[rows]
    for values in saved.values():assert np.isfinite(values).all()
    host_comparisons={host:{v:compare(data,a,saved[host]) for v,a in variants[host].items()} for host in variants}
    fixed_k={}
    for ki,kappa in enumerate(KAPPAS):
        delta=banks['voracity'][ki]-banks['greedy'][ki];gS=banks['greedy'][ki,:,0]+banks['greedy'][ki,:,4]
        vS=banks['voracity'][ki,:,0]+banks['voracity'][ki,:,4]
        assert np.max(np.abs(delta[:,:4]))<1e-12
        assert np.min(delta[:,4])>=-1e-8
        stats={'changed_candidate_vectors':0,'changed_true_vectors':0,'changed_wrong_vectors':0,
               'strict_mean_objective_gain_vectors':0,'equal_mean_objective_changed_vectors':0,
               'changed_baseline_top25_wrong_vectors':0,'changed_below_baseline_top25_wrong_vectors':0,
               'available_candidate_vectors':0,'available_true_vectors':0,'available_wrong_vectors':0,
               'baseline_top25_wrong_vectors':0,'below_baseline_top25_wrong_vectors':0,
               'queries_changed':0,'eligible_truth_queries':0,'true_S_gains':[],'best_baseline_wrong_S_gains':[],
               'true_minus_best_baseline_wrong_S_gain':[],'ranker_true_margin_changes':[]}
        for i,(a,b) in enumerate(zip(data.starts[:-1],data.starts[1:])):
            if not available[i] or b<=a:continue
            changed=np.any(np.abs(delta[a:b,4:])>1e-12,axis=1);stats['changed_candidate_vectors']+=int(changed.sum());stats['queries_changed']+=bool(changed.any())
            strict=delta[a:b,4]>1e-12
            stats['strict_mean_objective_gain_vectors']+=int(strict.sum())
            stats['equal_mean_objective_changed_vectors']+=int((changed&~strict).sum())
            ids=groups[i]['candidates'];truth=ids.index(groups[i]['key']) if groups[i]['key'] in ids else None
            order=stable_rank(saved['baseline'][a:b],ids);top=set(order[:25])
            stats['available_candidate_vectors']+=b-a;stats['available_true_vectors']+=int(truth is not None)
            stats['available_wrong_vectors']+=b-a-int(truth is not None)
            stats['baseline_top25_wrong_vectors']+=len(top)-int(truth in top)
            stats['below_baseline_top25_wrong_vectors']+=(b-a-len(top))-int(truth is not None and truth not in top)
            for j in np.flatnonzero(changed):
                if j==truth:stats['changed_true_vectors']+=1
                else:
                    stats['changed_wrong_vectors']+=1
                    stats['changed_baseline_top25_wrong_vectors' if j in top else 'changed_below_baseline_top25_wrong_vectors']+=1
            if truth is None or b-a<2:continue
            stats['eligible_truth_queries']+=1;wrong=next(j for j in order if j!=truth)
            gain=delta[a+truth,4];wrong_gain=delta[a+wrong,4]
            stats['true_S_gains'].append(gain);stats['best_baseline_wrong_S_gains'].append(wrong_gain)
            stats['true_minus_best_baseline_wrong_S_gain'].append(gain-wrong_gain)
        for key in ('true_S_gains','best_baseline_wrong_S_gains','true_minus_best_baseline_wrong_S_gain'):
            stats[key]=distribution(stats[key])
        del stats['ranker_true_margin_changes']
        # Pure assignment score is a diagnostic, not a trained/selected new method.
        rawg=saved['baseline'].copy();rawv=rawg.copy()
        for i,(a,b) in enumerate(zip(data.starts[:-1],data.starts[1:])):
            if available[i]:rawg[a:b]=gS[a:b];rawv[a:b]=vS[a:b]
        stats['unfitted_raw_assignment_score']=compare(data,rawv,rawg)
        for key in ('available_candidate_vectors','available_wrong_vectors','baseline_top25_wrong_vectors','below_baseline_top25_wrong_vectors'):
            stats[key]=int(stats[key])
        rawm=saved['baseline'].copy();mS=banks['milp'][ki,:,0]+banks['milp'][ki,:,4]
        for i,(a,b) in enumerate(zip(data.starts[:-1],data.starts[1:])):
            if available[i]:rawm[a:b]=mS[a:b]
        stats['unfitted_milp_vs_greedy_assignment_score']=compare(data,rawm,rawg)
        fixed_k[str(kappa)]=stats
    contractions={}
    for host in variants:
        alt=variants[host]['all'];reference=saved[host];margin_changes=[];abs_effects=[];crosses=[]
        for i,(a,b) in enumerate(zip(data.starts[:-1],data.starts[1:])):
            if not available[i] or b-a<2 or groups[i]['key'] not in groups[i]['candidates']:continue
            t=groups[i]['candidates'].index(groups[i]['key']);wrong=[j for j in range(b-a) if j!=t]
            original_margin=reference[a+t]-max(reference[a:b][wrong]);new_margin=alt[a+t]-max(alt[a:b][wrong])
            margin_changes.append(new_margin-original_margin);abs_effects.append(float(np.max(np.abs(alt[a:b]-reference[a:b]))))
            crosses.append(bool((original_margin>0)!=(new_margin>0)))
        contractions[host]=dict(true_vs_best_wrong_margin_change=distribution(margin_changes),
            maximum_candidate_score_change_per_query=distribution(abs_effects),strict_first_place_margin_crossings=sum(crosses))
    report=dict(scope='post-fit diagnosis on opened development data; no new fitting, selection, or fresh measurement access',
        molecules=len(groups),available=int(available.sum()),fixed_kappa=fixed_k,
        separately_fitted_voracity_vs_greedy=compare(data,saved['voracity'],saved['greedy']),
        separately_fitted_milp_vs_greedy=compare(data,saved['milp'],saved['greedy']),
        fixed_model_feature_swaps=host_comparisons,margin_diagnostics=contractions,coefficients=coefficients,
        reproduced_fitted_score_vectors=15,fresh_holdout_sealed=True,
        aggregation_limit='Saved NPZ arrays contain spectrum-averaged summaries only. Per-spectrum cancellation and lost graph identities cannot be measured from these files.',
        no_fit=True,source_script_sha256=sha(Path(__file__)),
        source_evidence={n:sha(evidence/n) for n in ('feature-freeze.json','ranking-freeze.json','common-spectrum-census.json','results.json')},
        fold_sha256={str(i):sha(evidence/f'fold-{i}.json') for i in range(5)},
        feature_files_sha256=feature_sources)
    (OUT/'diagnostics.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('feature_files_sha256','coefficients')},indent=2))

if __name__=='__main__':main()
