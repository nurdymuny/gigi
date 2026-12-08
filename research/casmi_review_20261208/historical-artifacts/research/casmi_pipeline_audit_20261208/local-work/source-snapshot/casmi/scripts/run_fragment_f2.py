"""Frozen five-fold F2 ranking; saved cross-fitted offsets and sealed holdout."""
import os
os.environ['OMP_NUM_THREADS']='2';os.environ['OPENBLAS_NUM_THREADS']='2'
import sys,json,time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.build_fragment_f2 import OUT,LOCAL,METHODS,KAPPAS,sha,write,RESERVATION
from scripts.build_rank_features import CACHE
from casmi.bit_fit import Dataset
from casmi.strong_baseline import validate_provenance
from casmi.rank_study import assert_partition
from casmi.f2_fragment_rank import fit_rank,choose
from casmi.evaluation import paired_interval
PENALTIES=(.1,1.,10.)


def jsonable(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    if isinstance(x,dict):return {k:jsonable(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [jsonable(v) for v in x]
    return x


def offsets(data,base,stage,training,external):
    if stage['training_ids']!=training or stage['external_ids']!=external:raise ValueError('saved stage roles changed')
    saved=stage['baseline'];validate_provenance(saved['provenance'],set(training),set(external))
    result=np.full(len(data.baseline),np.nan)
    for record,model in zip(saved['provenance'],saved['models']):
        rows=data.rows(record['predicted_ids'])
        result[rows]=model['beta']*data.baseline[rows]+base[rows]@(np.asarray(model['coefficients'])/np.asarray(model['scale']))
    assert data.scores(result,external)==saved['external_rr'],'saved strong baseline changed'
    return result


def load():
    freeze=json.loads((OUT/'feature-freeze.json').read_text())
    for p,h in freeze['sources'].items():assert sha(ROOT/p)==h,('F2 source changed',p)
    for i,h in freeze['prior_folds'].items():assert sha(ROOT/f'evidence/ranking-development-v2/fold-{i}.json')==h
    assert sha(ROOT/'evidence/bit-holdout/reservation.csv')==RESERVATION
    root=CACHE/'bits-v1/development';manifest=json.loads((root/'manifest.json').read_text())
    for name in ('groups.json','layout.npz','base8.npz'):assert sha(root/name)==manifest['files'][name]
    groups=json.loads((root/'groups.json').read_text());fresh=set(pd.read_csv(ROOT/'evidence/bit-holdout/reservation.csv').official_key)
    assert not fresh&{g['key'] for g in groups}
    layout=np.load(root/'layout.npz');data=Dataset(groups,layout['lengths'],layout['baseline']);base=sparse.load_npz(root/'base8.npz')
    census=json.loads((OUT/'common-spectrum-census.json').read_text());assert census['queries']==len(groups)==1280
    assert census['feature_freeze_sha256']==sha(OUT/'feature-freeze.json')
    available=np.array([r['common_spectra']>0 for r in census['records']]);banks={m:[] for m in ('b1',)+METHODS}
    for qi,(group,receipt) in enumerate(zip(groups,census['records'])):
        assert receipt['index']==qi and receipt['key']==group['key'] and receipt['candidates']==len(group['candidates'])
        path=LOCAL/'queries'/f'{qi:04d}.npz';assert sha(path)==receipt['features_sha256']
        with np.load(path) as values:
            for m in banks:banks[m].append(values[m])
    banks={m:np.concatenate(values,axis=0 if m=='b1' else 1) for m,values in banks.items()}
    for m in METHODS:
        for k in range(3):np.testing.assert_allclose(banks[m][k,:,:4],banks['b1'],rtol=1e-12,atol=1e-12)
    ranking=dict(feature_freeze=sha(OUT/'feature-freeze.json'),census=sha(OUT/'common-spectrum-census.json'),
                 base_inputs={n:sha(root/n) for n in ('groups.json','layout.npz','base8.npz')},penalties=PENALTIES)
    expected=json.loads(json.dumps(ranking));p=OUT/'ranking-freeze.json'
    if p.exists():assert json.loads(p.read_text())==expected,'ranking inputs changed'
    else:write(p,expected)
    return data,base,banks,available,fresh


def trial(data,matrix,offset,train,external,available,penalty,kappa):
    model=fit_rank(data,matrix,offset,train,external,available,penalty)
    rr=data.scores(model['scores'],external);target=data.rows(external)
    return dict(zero=False,penalty=penalty,kappa=kappa,mrr=float(np.mean(list(rr.values()))),rr=rr,
                coefficients=model['coefficients'],scale=model['scale'],certificate=model['certificate'],training_ids=model['training_ids'],
                candidate_scores_sha256=__import__('hashlib').sha256(model['scores'][target].astype('<f8').tobytes()).hexdigest())


def main():
    data,base,banks,available,fresh=load();methods=('b1',)+METHODS
    index={g['key']:i for i,g in enumerate(data.groups)};all_scores={m:{} for m in ('baseline',)+methods};results=[]
    for fold in range(5):
        dest=OUT/f'fold-{fold}.json'
        if dest.exists():result=json.loads(dest.read_text())
        else:
            start=time.perf_counter();prior=json.loads((ROOT/f'evidence/ranking-development-v2/fold-{fold}.json').read_text())
            assert_partition(set(prior['train']),set(prior['test']),set(prior['inner_validation']),fresh)
            training=[index[k] for k in prior['train']];external=[index[k] for k in prior['test']];hold=[index[k] for k in prior['inner_validation']]
            fit=[i for i in training if i not in set(hold)]
            inner=offsets(data,base,prior['inner_stage'],fit,hold);outer=offsets(data,base,prior['outer_stage'],training,external)
            inner_rr=data.scores(inner,hold);outer_rr=data.scores(outer,external)
            result=dict(fold=fold,training=training,external=external,inner_validation=hold,
                inner_options={},choices={},outer_models={},scores=dict(baseline=outer_rr),
                ranking_freeze_sha256=sha(OUT/'ranking-freeze.json'))
            for m in methods:
                options=[dict(zero=True,mrr=float(np.mean(list(inner_rr.values()))),rr=inner_rr)]
                for ki,k in enumerate((0.,) if m=='b1' else KAPPAS):
                    matrix=banks[m] if m=='b1' else banks[m][ki]
                    for penalty in PENALTIES:options.append(trial(data,matrix,inner,fit,hold,available,penalty,k))
                selected=choose(options);result['inner_options'][m]=options;result['choices'][m]={k:v for k,v in selected.items() if k in ('zero','penalty','kappa','mrr')}
                if selected['zero']:prediction=outer_rr;result['outer_models'][m]=dict(zero=True)
                else:
                    matrix=banks[m] if m=='b1' else banks[m][KAPPAS.index(selected['kappa'])]
                    model=trial(data,matrix,outer,training,external,available,selected['penalty'],selected['kappa'])
                    prediction=model['rr'];result['outer_models'][m]=model
                result['scores'][m]=prediction
                print(f'F2 fold {fold} {m}: selection={result["choices"][m]}',flush=True)
            result['seconds']=time.perf_counter()-start;write(dest,jsonable(result))
        assert result['ranking_freeze_sha256']==sha(OUT/'ranking-freeze.json')
        results.append(result)
        for m in all_scores:
            assert not all_scores[m].keys()&result['scores'][m].keys();all_scores[m].update(result['scores'][m])
    assert all(len(v)==1280 for v in all_scores.values())
    comparisons={}
    for m in methods:
        for b in ('baseline','b1'):
            if m!=b:comparisons[f'{m}_minus_{b}']=paired_interval(all_scores[m],all_scores[b])
    for b in ('greedy','greedy_swap','milp','no_edges'):comparisons[f'voracity_minus_{b}']=paired_interval(all_scores['voracity'],all_scores[b])
    comparisons['milp_minus_no_edges']=paired_interval(all_scores['milp'],all_scores['no_edges'])
    summary=dict(molecules=1280,available_queries=int(available.sum()),baseline_fallback_queries=int((~available).sum()),
        mrr={m:float(np.mean(list(v.values()))) for m,v in all_scores.items()},
        top1={m:sum(x==1 for x in v.values()) for m,v in all_scores.items()},comparisons=comparisons,
        zero_selections={m:sum(r['choices'][m]['zero'] for r in results) for m in methods},
        holdout_sealed=True,reservation_sha256=sha(ROOT/'evidence/bit-holdout/reservation.csv'),
        scope='development cross-validation only; relationship deletion is diagnostic; 16 rewiring permutations not run',
        representation_gate={m:all(comparisons[f'{m}_minus_{b}']['interval'][0]>0 for b in ('baseline','b1')) for m in METHODS if m!='no_edges'})
    write(OUT/'results.json',summary);print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':main()
