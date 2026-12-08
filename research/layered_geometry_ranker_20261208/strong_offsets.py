"""Corrected condition-aware B0 offsets and an independently fitted common38 head.

Only opened development measurements are admitted. The archived nested query roles
are unchanged. B0 training offsets are genuinely cross-fitted; a common38 head's
training predictions are NOT cross-fitted. This is a local Python/SciPy reference,
not a claim to have fitted the neural ranker inside a live GIGI engine.
"""
import os
for variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[variable]='2'
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import numpy as np
from scipy import sparse

HERE=Path(__file__).resolve().parent
GIGI=HERE.parents[1]
CASMI=GIGI.parent/'voracity-casmi26'
AUDIT=HERE.parent/'casmi_pipeline_audit_20261208'
sys.path[:0]=[str(CASMI),str(AUDIT)]
sys.dont_write_bytecode=True
from casmi.bit_fit import Dataset
from casmi.strong_baseline import crossfit_baseline
import ranking_reference as reference

CONDITION_SHA='a7ab2c8cb6cb27f507f52a260ddf9fde01620e502945470e499d7408feba7f47'
MANIFEST_SHA='3528a700cc1f8e4da9b714dd64d9b51aec25c61d8bfefcf65fcbe2bf034c5214'
PENALTIES=(.1,1.,10.)


def require(value,message):
    if not value:raise ValueError(message)


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def plain(value):
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,dict):return {str(k):plain(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [plain(v) for v in value]
    return value


def write(path,value):Path(path).write_text(json.dumps(plain(value),indent=2,allow_nan=False)+'\n',encoding='utf-8')


def array_digest(array):
    array=np.ascontiguousarray(array)
    header=json.dumps(dict(shape=array.shape,dtype=array.dtype.str),sort_keys=True).encode()
    return hashlib.sha256(header+b'\0'+array.tobytes()).hexdigest()


def verify_array(array,expected):
    require(array_digest(array)==expected,'Array values, shape or dtype changed')


def validate_roles(training,external,count):
    require(len(training)==len(set(training)) and len(external)==len(set(external)),'Duplicate role identity')
    require(not set(training)&set(external),'Training/external identity overlap')
    require(all(type(i) is int and 0<=i<count for i in training+external),'Role index outside opened cohort')


def row_ids(data,ids):
    return np.concatenate([np.arange(data.starts[i],data.starts[i+1]) for i in ids]) if ids else np.array([],int)


def stage_baseline(data,matrix,available,training,external,old_offset,fitter=None):
    """OOF condition-aware offsets, with exact same-stage frozen fallback."""
    validate_roles(training,external,len(data.groups))
    available=np.asarray(available)
    require(available.dtype==np.bool_ and available.shape==(len(data.groups),),'Explicit query availability required')
    require(matrix.shape==(len(data.baseline),8),'Eight aligned condition features required')
    fitting=[i for i in training if available[i]];outside=[i for i in external if available[i]]
    fallback_training=[i for i in training if not available[i]]
    fallback_external=[i for i in external if not available[i]]
    fitter=crossfit_baseline if fitter is None else fitter
    result=fitter(data,matrix,fitting,outside)
    score=np.full(len(data.baseline),np.nan)
    tr=row_ids(data,fitting);ex=row_ids(data,outside)
    score[tr]=result.training_scores[tr];score[ex]=result.external_scores[ex]
    fallback=row_ids(data,fallback_training+fallback_external)
    score[fallback]=old_offset[fallback]
    require(np.isfinite(score[row_ids(data,training+external)]).all(),'Baseline role coverage incomplete')
    return score,dict(training_ids=training,external_ids=external,available_training_ids=fitting,
        available_external_ids=outside,fallback_training_ids=fallback_training,
        fallback_external_ids=fallback_external,fallback='original frozen B0 from the same nested stage',
        provenance=result.provenance,models=result.models,
        training_prediction_kind='out of fold',external_prediction_kind='trained on stage training identities only')


def fit_scale(data,centered,training,available):
    selected=[i for i in training if available[i] and data.lengths[i]>0]
    if not selected:return np.ones(centered.shape[1])
    second=np.array([np.mean(centered[data.starts[i]:data.starts[i+1]]**2,axis=0) for i in selected])
    return np.maximum(np.sqrt(np.mean(second,axis=0)),1e-6)


def apply_common(data,centered,offset,ids,model):
    score=offset.copy()
    if not model['zero']:
        r=row_ids(data,ids)
        score[r]+=(centered[r]/np.asarray(model['scale']))@np.asarray(model['coefficients'])
    return score


def choose(options):
    require(bool(options) and all(np.isfinite(o['mrr']) for o in options),'Finite inner scores required')
    return max(options,key=lambda o:(o['mrr'],o['zero'],o.get('penalty',0.)))


def fit_common(data,centered,available,offset,training,external,penalty):
    validate_roles(training,external,len(data.groups))
    scale=fit_scale(data,centered,training,available)
    if penalty is None:
        model=dict(zero=True,coefficients=np.zeros(centered.shape[1]),scale=scale,
                   training_ids=[],stage_training_ids=training,external_ids=external)
    else:
        ids,x,b,starts,lengths,truth=reference.training_arrays(data,centered,scale,offset,training,available)
        objective=reference.ReferenceObjective(x,b,starts,lengths,truth,penalty)
        theta,diagnostics=objective.fit()
        model=dict(zero=False,coefficients=theta,scale=scale,penalty=penalty,training_ids=ids,
                   stage_training_ids=training,external_ids=external,**diagnostics)
    score=apply_common(data,centered,offset,external,model)
    rr=reference.evaluate(data,score,external)[0]
    model.update(rr=rr,mrr=float(np.mean(list(rr.values()))),
        external_score_digest=array_digest(score[row_ids(data,external)]),
        training_prediction_kind='in sample if evaluated; never used as OOF offsets')
    return model,score


def load_inputs():
    from rebuild_inputs import load
    require(sha(HERE/'condition-features.npz')==CONDITION_SHA,'Condition feature file changed')
    require(sha(HERE/'condition-feature-manifest.json')==MANIFEST_SHA,'Condition manifest changed')
    old,oldbase,matrices,available,_,_=load()
    manifest=read(HERE/'condition-feature-manifest.json')
    require(manifest['feature_sha256']==CONDITION_SHA,'Condition manifest feature binding changed')
    require(manifest['fresh_holdout_sealed'] is True,'Condition admission did not preserve holdout')
    with np.load(HERE/'condition-features.npz',allow_pickle=False) as raw:
        base=np.array(raw['base8']);baseline=np.array(raw['baseline']);lengths=np.array(raw['lengths'])
        measured=np.array(raw['available'])
    require(np.array_equal(lengths,old.lengths),'Corrected candidate layout changed')
    require(base.shape==(len(old.baseline),8) and baseline.shape==old.baseline.shape,'Corrected feature axes differ')
    require(np.isfinite(base).all() and np.isfinite(baseline).all(),'Nonfinite corrected evidence')
    data=Dataset(old.groups,lengths,baseline)
    centered=reference.center(data,matrices['common_rich'],available)
    return data,sparse.csr_matrix(base),measured,centered,available,old,oldbase


def freeze(data,base,measured,centered,available):
    controls=read(HERE/'offset-controls.json')
    require(controls['baseline_pass'] and controls['restored_pass'] and all(x['killed'] for x in controls['mutants'].values()),'Offset source-removal controls failed')
    for name,digest in controls['sources'].items():require(sha(HERE/name)==digest,'Offset control source changed')
    local=('strong_offsets.py','test_strong_offsets.py','offset_controls.py')
    reused=[CASMI/'casmi'/name for name in ('strong_baseline.py','bit_fit.py','bit_experiment.py','ranking.py')]
    reused+=[AUDIT/name for name in ('ranking_reference.py','rebuild_inputs.py','upstream_provenance_checks.py','source-inventory.json')]
    folds={str(i):sha(CASMI/f'evidence/ranking-development-v2/fold-{i}.json') for i in range(5)}
    record=dict(schema=1,condition_features_sha256=CONDITION_SHA,condition_manifest_sha256=MANIFEST_SHA,
        sources={str(HERE/n):sha(HERE/n) for n in local},reused_sources={str(p):sha(p) for p in reused},
        controls_sha256=sha(HERE/'offset-controls.json'),original_folds_sha256=folds,
        arrays={n:array_digest(v) for n,v in dict(base8=base.toarray(),baseline=data.baseline,
            condition_available=measured,common38_centered=centered,common38_available=available,lengths=data.lengths).items()},
        config=dict(baseline='original crossfit_baseline with corrected condition arrays',
            b0_crossfit_folds=3,b0_penalties=[.001,.01,.1,1.],common38_penalties=PENALTIES,
            common38_selection='inner-only MRR; zero correction wins ties, then stronger penalty',
            common38_train_scores='in sample, not OOF; use B0 OOF offsets for joint fitting',
            original_nested_roles=True,fresh_holdout_sealed=True,live_GIGI_engine=False))
    path=HERE/'offset-freeze.json';record=plain(record)
    if path.exists():require(read(path)==record,'Offset freeze changed')
    else:write(path,record)
    common=HERE/'offset-common38.npz'
    if not common.exists():np.savez_compressed(common,centered=centered,available=available,lengths=data.lengths)
    with np.load(common,allow_pickle=False) as saved:
        for name,value in dict(centered=centered,available=available,lengths=data.lengths).items():
            verify_array(saved[name],array_digest(value))
    return sha(path)


def run(folds):
    began=time.perf_counter()
    data,base,measured,centered,available,old,oldbase=load_inputs()
    frozen=freeze(data,base,measured,centered,available)
    print('Opened development admitted: 1280 queries, 165444 candidates; corrected condition offsets',flush=True)
    for fold in folds:
        destination=HERE/f'offset-fold-{fold}.json';npz=HERE/f'offset-fold-{fold}.npz'
        if destination.exists():
            existing=read(destination);require(existing['freeze_sha256']==frozen and sha(npz)==existing['npz_sha256'],'Offset checkpoint binding changed')
            print(f'Offset fold {fold}: verified completed checkpoint',flush=True);continue
        tick=time.perf_counter();prior=read(CASMI/f'evidence/ranking-development-v2/fold-{fold}.json')
        stages={};arrays={};old_external=None
        for name in ('inner','outer'):
            stage=prior[name+'_stage'];training=stage['training_ids'];external=stage['external_ids']
            old_score=reference.offsets(old,oldbase,stage,training,external)
            score,record=stage_baseline(data,base,measured,training,external,old_score)
            record['external_rr']=reference.evaluate(data,score,external)[0]
            record['external_mrr']=float(np.mean(list(record['external_rr'].values())))
            stages[name]=record;arrays[name+'_baseline']=score
            if name=='outer':old_external=reference.evaluate(old,old_score,external)[0]
            print(f'Offset fold {fold} {name} B0 external MRR={record["external_mrr"]:.9f}',flush=True)
        inner=stages['inner'];outer=stages['outer']
        options=[];inner_scores=[]
        for penalty in (None,)+PENALTIES:
            model,score=fit_common(data,centered,available,arrays['inner_baseline'],inner['training_ids'],inner['external_ids'],penalty)
            options.append(model);inner_scores.append(score)
        chosen=choose(options);which=next(i for i,m in enumerate(options) if m is chosen)
        outer_model,outer_score=fit_common(data,centered,available,arrays['outer_baseline'],outer['training_ids'],outer['external_ids'],None if chosen['zero'] else chosen['penalty'])
        for name,score in (('inner',inner_scores[which]),('outer',outer_score)):
            clean=np.full(len(data.baseline),np.nan);r=row_ids(data,stages[name]['external_ids']);clean[r]=score[r]
            arrays[name+'_common_external']=clean
        np.savez_compressed(npz,**arrays)
        record=dict(schema=1,fold=fold,freeze_sha256=frozen,npz_sha256=sha(npz),
            stages=stages,common38=dict(inner_options=options,inner_selected=chosen,outer_model=outer_model,
                selected_penalty=None if chosen['zero'] else chosen['penalty'],
                common_array_sha256=sha(HERE/'offset-common38.npz')),
            old_baseline_external_rr=old_external,seconds=time.perf_counter()-tick,fresh_holdout_sealed=True)
        write(destination,record)
        print(f'Offset fold {fold} common38 MRR={outer_model["mrr"]:.9f}, penalty={record["common38"]["selected_penalty"]}, seconds={record["seconds"]:.1f}',flush=True)
    if all((HERE/f'offset-fold-{i}.json').exists() for i in range(5)):
        scores={n:np.full(len(data.baseline),np.nan) for n in ('baseline','common38')};rrs={n:{} for n in ('baseline','common38','old_baseline')};seen=set()
        for i in range(5):
            rec=read(HERE/f'offset-fold-{i}.json');ids=rec['stages']['outer']['external_ids'];require(not seen&set(ids),'Outer folds overlap');seen.update(ids)
            require(rec['freeze_sha256']==frozen,'Fold freeze changed')
            with np.load(HERE/f'offset-fold-{i}.npz',allow_pickle=False) as a:
                for name,key in (('baseline','outer_baseline'),('common38','outer_common_external')):
                    r=row_ids(data,ids);scores[name][r]=a[key][r]
            rrs['baseline'].update(rec['stages']['outer']['external_rr']);rrs['common38'].update(rec['common38']['outer_model']['rr']);rrs['old_baseline'].update(rec['old_baseline_external_rr'])
        require(seen==set(range(len(data.groups))),'Outer external coverage incomplete')
        require(all(np.isfinite(v).all() for v in scores.values()),'Missing external candidate scores')
        np.savez_compressed(HERE/'offset-external.npz',**scores)
        summary=dict(queries=len(data.groups),candidate_entries=len(data.baseline),mrr={k:float(np.mean(list(v.values()))) for k,v in rrs.items()},
            rr=rrs,freeze_sha256=frozen,external_npz_sha256=sha(HERE/'offset-external.npz'),fresh_holdout_sealed=True,seconds=time.perf_counter()-began)
        write(HERE/'offset-summary.json',summary);print(json.dumps(summary['mrr']),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--folds',nargs='+',type=int,default=list(range(5)))
    args=parser.parse_args();require(set(args.folds)<=set(range(5)),'Only original folds 0..4 are admissible');run(args.folds)
