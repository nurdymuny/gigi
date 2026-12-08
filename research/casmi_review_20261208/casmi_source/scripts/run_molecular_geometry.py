"""Nested, shared-geometry development study; frozen encoder and sealed fresh IDs."""
import os
os.environ['OPENBLAS_NUM_THREADS']='4';os.environ['OMP_NUM_THREADS']='4'
import argparse,json,sys,time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.run_bit_dense_gate import sha,CACHE as BIT_CACHE
from scripts.run_rank_development import jsonable
from casmi.bit_fit import Dataset
from casmi.strong_baseline import validate_provenance
from casmi.rank_study import assert_partition,choose_option
from casmi.molecular_geometry import fit_geometry,fixed_metric,materialize,scale_features,shared_search,array_sha
from casmi.evaluation import paired_interval
CACHE=BIT_CACHE.parents[1]/'molecular-geometry-v1'
OUT=ROOT/'evidence/molecular-geometry'
PRIOR=ROOT/'evidence/ranking-development-v2'
METHODS=['forward','forward_swap','v2','dense'];PENALTIES=[.1,1.]


def freeze_value():
    files=['docs/MOLECULAR_GEOMETRY_PROTOCOL.md','scripts/build_molecular_geometry_inputs.py',
           'scripts/run_molecular_geometry.py','casmi/molecular_geometry.py','casmi/rank_certified.py',
           'casmi/rank_voracity.py','casmi/rank_study.py','casmi/strong_baseline.py','casmi/bit_fit.py',
           'casmi/ranking.py','casmi/evaluation.py','scripts/run_bit_dense_gate.py','scripts/run_rank_development.py']
    return dict(sources={p:sha(ROOT/p) for p in files},inputs=sha(CACHE/'manifest.json'),
                reservation=sha(ROOT/'evidence/bit-holdout/reservation.csv'),
                prior_folds={str(i):sha(PRIOR/f'fold-{i}.json') for i in range(5)},
                dimensions=8,blocks=2,budget=2,max_fits=256,penalties=PENALTIES)


def require_freeze():
    value=freeze_value()
    if json.loads((OUT/'freeze.json').read_text())!=value:raise ValueError('frozen study changed')
    return value


def load_inputs():
    manifest=json.loads((CACHE/'manifest.json').read_text());old=json.loads((BIT_CACHE/'manifest.json').read_text())
    assert sha(BIT_CACHE/'manifest.json')==manifest['source_manifest_sha256']
    for name,digest in manifest['files'].items():assert sha(CACHE/name)==digest
    for name in ['groups.json','layout.npz','base8.npz']:assert sha(BIT_CACHE/name)==old['files'][name]
    assert sha(ROOT/'evidence/bit-holdout/reservation.csv')==manifest['reservation_sha256']
    groups=json.loads((BIT_CACHE/'groups.json').read_text())
    fresh=set(pd.read_csv(ROOT/'evidence/bit-holdout/reservation.csv').official_key)
    assert not fresh&{g['key'] for g in groups}
    layout=np.load(BIT_CACHE/'layout.npz');data=Dataset(groups,layout['lengths'],layout['baseline'])
    with np.load(CACHE/'inputs.npz') as raw:inputs={key:raw[key] for key in raw.files}
    inputs['keys']=[g['key'] for g in groups]
    np.testing.assert_array_equal(inputs['starts'],data.starts)
    assert len(inputs['query'])==len(groups)
    encoder=CACHE.parent/'pilot-v1/fpnet-predictions.npz'
    assert sha(encoder)==manifest['source_logits_sha256']
    return data,inputs,sparse.load_npz(BIT_CACHE/'base8.npz'),fresh


def baseline_predictions(data,base,info,training,external):
    saved=info['baseline'];validate_provenance(saved['provenance'],set(training),set(external))
    scores=np.full(len(data.baseline),np.nan)
    for meta,model in zip(saved['provenance'],saved['models']):
        rows=data.rows(meta['predicted_ids'])
        scores[rows]=model['beta']*data.baseline[rows]+base[rows]@(np.array(model['coefficients'])/np.array(model['scale']))
    assert data.scores(scores,external)==saved['external_rr']
    return scores


def prepare(data,inputs,base,prior,training,external,stage_name):
    info=prior[stage_name+'_stage']
    assert info['training_ids']==training and info['external_ids']==external
    offset=baseline_predictions(data,base,info,training,external)
    available=[i for i in training if inputs['measured'][i] and inputs['truth'][i]>=0 and data.lengths[i]>1]
    rows=data.rows(available);lengths=data.lengths[available];starts=np.r_[0,np.cumsum(lengths)[:-1]]
    truth=starts+inputs['truth'][available]
    learned=fit_geometry(inputs,training,offset)
    models={'fixed':fixed_metric(inputs['query'].shape[1],8),'learned':learned}
    representations={};saved={}
    for name,model in models.items():
        features=materialize(inputs,model,training+external)
        scale=scale_features(features,inputs,available);features/=scale
        representations[name]=features
        saved[name]=dict(model=model,scale=scale,training_matrix_sha256=array_sha(features[rows]))
    return dict(offset=offset,rows=rows,starts=starts,truth=truth,external=external,
                features=representations,baseline_rr=data.scores(offset,external),
                saved=dict(training_ids=training,external_ids=external,available_ids=available,representations=saved))


def fit_options(data,stage,representation,penalty,methods=METHODS):
    features=stage['features'][representation];rows=stage['rows']
    fits=shared_search(features[rows],stage['offset'][rows],stage['starts'],stage['truth'],penalty,methods)
    options={};external=stage['external'];erows=data.rows(external)
    for method in methods:
        model=fits[method];fit=model['fit']
        assert model['geometry_sha256']==fits['input_sha256']
        scores=stage['offset'].copy();scores[erows]+=features[erows][:,fit.support]@fit.coefficients
        rr=data.scores(scores,external)
        options[method]=dict(penalty=penalty,mrr=float(np.mean(list(rr.values()))),rr=rr,model=model)
    return options


def run_fold(fold):
    require_freeze();path=OUT/f'fold-{fold}.json'
    if path.exists():raise ValueError('completed fold exists; do not overwrite')
    began=time.perf_counter();data,inputs,base,fresh=load_inputs();prior=json.loads((PRIOR/f'fold-{fold}.json').read_text())
    assert_partition(set(prior['train']),set(prior['test']),set(prior['inner_validation']),fresh)
    index={g['key']:i for i,g in enumerate(data.groups)}
    train=[index[k] for k in prior['train']];hold=[index[k] for k in prior['inner_validation']]
    external=[index[k] for k in prior['test']];held=set(hold);fit=[i for i in train if i not in held]
    r=dict(fold=fold,train=prior['train'],test=prior['test'],inner_validation=prior['inner_validation'],
           inner_options={},choices={},outer_models={},scores={},acceptance={},fresh_holdout_opened=False)
    print(f'fold {fold}: fitting inner geometry',flush=True)
    inner=prepare(data,inputs,base,prior,fit,hold,'inner');r['inner_stage']=inner['saved']
    zero=dict(penalty=None,mrr=float(np.mean(list(inner['baseline_rr'].values()))),rr=inner['baseline_rr'],model={'zero_correction':True})
    for rep in ['fixed','learned']:
        for method in METHODS:r['inner_options'][f'{rep}_{method}']=[zero]
        for penalty in PENALTIES:
            for method,option in fit_options(data,inner,rep,penalty).items():r['inner_options'][f'{rep}_{method}'].append(option)
            print(f'fold {fold}: inner {rep} penalty={penalty} complete',flush=True)
        for method in METHODS:
            key=f'{rep}_{method}';selected=choose_option(r['inner_options'][key])
            r['choices'][key]=dict(penalty=selected['penalty'],inner_mrr=selected['mrr'])
    del inner
    print(f'fold {fold}: fitting outer geometry',flush=True)
    outer=prepare(data,inputs,base,prior,train,external,'outer');r['outer_stage']=outer['saved']
    r['scores']['strong_baseline']=outer['baseline_rr']
    for rep in ['fixed','learned']:
        for penalty in PENALTIES:
            methods=[m for m in METHODS if r['choices'][f'{rep}_{m}']['penalty']==penalty]
            if methods:
                for method,option in fit_options(data,outer,rep,penalty,methods).items():
                    r['outer_models'][f'{rep}_{method}']=option['model'];r['scores'][f'{rep}_{method}']=option['rr']
        for method in METHODS:
            key=f'{rep}_{method}'
            if r['choices'][key]['penalty'] is None:r['outer_models'][key]={'zero_correction':True};r['scores'][key]=outer['baseline_rr']
        print(f'fold {fold}: outer {rep} complete',flush=True)
    for method in METHODS:
        rep='learned' if r['choices'][f'learned_{method}']['inner_mrr']>r['choices'][f'fixed_{method}']['inner_mrr'] else 'fixed'
        r['acceptance'][method]=rep;r['scores'][f'if_possible_{method}']=r['scores'][f'{rep}_{method}']
    r['elapsed_seconds']=time.perf_counter()-began
    require_freeze();assert sha(CACHE.parent/'pilot-v1/fpnet-predictions.npz')==json.loads((CACHE/'manifest.json').read_text())['source_logits_sha256']
    path.write_text(json.dumps(jsonable(r),indent=2,allow_nan=False)+'\n')
    print(f'fold {fold}: saved in {r["elapsed_seconds"]:.1f}s',flush=True)


def summarize():
    require_freeze()
    if (OUT/'results.json').exists():raise ValueError('completed results exist; do not overwrite')
    records=[json.loads((OUT/f'fold-{i}.json').read_text()) for i in range(5)];per={};seen=set()
    for r in records:
        assert not seen&set(r['test']);seen.update(r['test'])
        for key,rr in r['scores'].items():assert set(rr)==set(r['test']);per.setdefault(key,{}).update(rr)
    assert len(seen)==1280
    pairs=[('learned_forward','fixed_forward'),('learned_v2','learned_forward'),('learned_v2','learned_forward_swap'),
           ('if_possible_v2','strong_baseline'),('if_possible_v2','if_possible_forward'),('learned_v2','learned_dense')]
    result=dict(mrr={k:float(np.mean(list(v.values()))) for k,v in per.items()},
                comparisons={a+' minus '+b:paired_interval(per[a],per[b]) for a,b in pairs},
                zero_choices={key:sum(r['choices'][key]['penalty'] is None for r in records) for key in records[0]['choices']},
                learned_acceptances={m:sum(r['acceptance'][m]=='learned' for r in records) for m in METHODS},
                molecules=1280,folds=5,fresh_holdout_opened=False,encoder_inference=False)
    (OUT/'per-molecule.json').write_text(json.dumps(per,indent=2)+'\n');(OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();g=parser.add_mutually_exclusive_group(required=True)
    g.add_argument('--prepare',action='store_true');g.add_argument('--fold',type=int,choices=range(5));g.add_argument('--summarize',action='store_true')
    args=parser.parse_args()
    if args.prepare:
        OUT.mkdir(exist_ok=True);value=freeze_value();path=OUT/'freeze.json'
        if path.exists():assert json.loads(path.read_text())==value
        else:path.write_text(json.dumps(value,indent=2)+'\n')
        print('Frozen shared-geometry study before any fit')
    elif args.fold is not None:run_fold(args.fold)
    else:summarize()
