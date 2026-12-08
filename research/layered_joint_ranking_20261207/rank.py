"""Same strong baseline and calibration for direct layered-inference scores.

No new graph construction occurs here and no fresh measurements are reachable.
The joint score is produced by optimization over the full supplied evidence;
it is appended only after that optimization. This is not the 14-summary model.
"""
from __future__ import annotations
import os
os.environ['OMP_NUM_THREADS']='2'
os.environ['OPENBLAS_NUM_THREADS']='2'
os.environ['MKL_NUM_THREADS']='2'
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import numpy as np

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
WORK=Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
F3=Path('C:/Users/nurdm/OneDrive/Documents/gigi/research/fragment_f3_20261207')
PRIOR=Path('C:/Users/nurdm/OneDrive/Documents/gigi/research/candidate_evidence_fingerprint_20261207')
SHARED_SHA='784c529d2f088d8fac950ec53af4250c6c0286338bb3df75455fefdf9f0deaa1'
RESERVATION='a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
METHODS=('greedy','voracity','milp')
SCALARS=METHODS+('separable','unlinked')
PIPELINES=('common_rich','greedy_joint','voracity_joint','milp_joint','separable','unlinked')
PENALTIES=(.1,1.,10.)


def require(condition,message):
    if not condition:raise ValueError(message)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
    return module


require(sha(PRIOR/'ranking.py')==SHARED_SHA,'audited numerical helper source changed')
shared=load_module('layered_joint_rank_numerics',PRIOR/'ranking.py')
Dataset=shared.Dataset
center_and_scale=shared.center_and_scale
fit_rank=shared.fit_rank
predict_saved=shared.predict_saved
validate_layout=shared.validate_layout
evaluate_full_candidates=shared.evaluate_full_candidates
offsets=shared.offsets
score_digest=shared.score_digest
jsonable=shared.jsonable
write=shared.write
trial=shared.trial
paired_report=shared.paired_report


def validate_partition(training,external,inner,fresh):
    shared.validate_partition(training,external,inner,fresh)


def choose(options):
    require(bool(options) and all(np.isfinite(o['mrr']) for o in options),'finite inner scores required')
    return max(options,key=lambda o:(o['mrr'],o['zero'],o.get('penalty',0)))


def shared_mask(old_available,cross_pair_counts,all_certified):
    old=np.asarray(old_available);pairs=np.asarray(cross_pair_counts);cert=np.asarray(all_certified)
    require(old.ndim==pairs.ndim==cert.ndim==1 and old.shape==pairs.shape==cert.shape,'query mask axes differ')
    require(old.dtype==cert.dtype==np.bool_,'availability and certification must be explicit booleans')
    require(np.isfinite(pairs).all() and np.all(pairs>=0) and np.all(pairs==np.floor(pairs)),'invalid actual cross-pair counts')
    return old & (pairs>0) & cert


def candidate_matrix(rich,scalar,row_mask,view):
    rich=np.asarray(rich,dtype=float);scalar=np.asarray(scalar,dtype=float);mask=np.asarray(row_mask)
    require(rich.ndim==2 and rich.shape[1]==38 and np.isfinite(rich).all(),'finite common candidate-by-38 rich matrix required')
    require(scalar.shape==(len(rich),) and np.isfinite(scalar).all(),'finite aligned joint score required')
    require(mask.dtype==np.bool_ and mask.shape==scalar.shape,'explicit aligned candidate mask required')
    if view=='common':return np.array(rich,copy=True,order='C')
    require(view=='joint','unknown matrix view')
    masked=np.where(mask,scalar,0.)
    return np.ascontiguousarray(np.column_stack((rich,masked)))


def validate_common_parity(result,archived):
    require(result['scores']['baseline']==archived['scores']['baseline'],'archived B0 ranks changed')
    require(result['scores']['common_rich']==archived['scores']['milp_rich'],'archived common rich reciprocal ranks changed')
    require(result['choices']['common_rich']==archived['choices']['milp_rich'],'archived common rich model choice changed')


def verify_controls(path,source_root):
    receipt=read(path)
    require(receipt['baseline_pass'] and receipt['restored_pass'],'intact/restored controls failed')
    require(receipt['mutants'] and all(m['killed'] for m in receipt['mutants'].values()),'source-removal control survived')
    for name,digest in receipt['sources'].items():require(sha(source_root/name)==digest,'control source changed: '+name)
    return sha(path)


def validate_query_arrays(record,arrays,old_available):
    nc=record['candidates']
    require(set(arrays)==set(SCALARS+('certified','attempted')),'candidate scalar array schema differs')
    for name in SCALARS:
        a=np.asarray(arrays[name]);require(a.shape==(nc,) and np.isfinite(a).all(),'finite full-candidate scalar array required')
    certified=np.asarray(arrays['certified']);attempted=np.asarray(arrays['attempted'])
    require(certified.shape==attempted.shape==(nc,) and certified.dtype==attempted.dtype==np.bool_,'candidate certification axes differ')
    require(type(record['eligible']) is bool and type(record['certified_all']) is bool and type(record['joint_available']) is bool,'explicit query flags required')
    require(record['eligible']==(record['pair_count']>0),'actual pair eligibility differs')
    require(not record['eligible'] or bool(old_available),'joint evidence exists without original spectra')
    require(np.all(~certified | attempted),'unattempted candidate claimed certified')
    expected_certified=bool(nc>0 and certified.all()) if record['eligible'] else False
    require(record['certified_all']==expected_certified,'query certification claim differs from candidate certificates')
    actual_mask=bool(shared_mask([bool(old_available)],[record['pair_count']],[record['certified_all']])[0])
    require(record['joint_available']==actual_mask,'query joint availability differs')
    if not record['eligible']:
        require(not attempted.any() and not certified.any(),'ineligible query claims solver attempts')
    else:
        require(nc>0 and attempted[0],'eligible query lacks first attempted candidate')
        count=int(attempted.sum())
        require(np.array_equal(attempted,np.arange(nc)<count),'candidate attempts are not a prefix')
        failed=np.flatnonzero(attempted & ~certified)
        if len(failed):require(len(failed)==1 and failed[0]==count-1,'candidate attempts continue after failed certificate')
        else:require(attempted.all(),'candidate processing stopped without certificate failure')
    for name in METHODS:require(np.all(np.asarray(arrays[name])[~attempted]==0),'unattempted candidate has fabricated joint score')
    for name in ('greedy','voracity'):require(np.all(np.asarray(arrays[name])[~certified]==0),'uncertified candidate has fabricated heuristic score')
    return actual_mask


def load_inputs(bank):
    """Admit the completed joint bank after all original identity/source guards."""
    bank=Path(bank);census_path=bank/'census.json';freeze_path=bank/'feature-freeze.json'
    census=read(census_path);frozen=read(freeze_path)
    require(census['queries']==len(census['records'])==1280,'joint bank must contain all1280 queries')
    require(census['feature_freeze_sha256']==sha(freeze_path),'joint bank freeze hash changed')
    require(frozen['sources'] and frozen['controls_sha256'],'joint bank source/control evidence absent')
    for name,digest in frozen['sources'].items():require(sha(HERE/name)==digest,'joint bank source changed: '+name)
    for name,digest in frozen['controls_sha256'].items():
        require(sha(HERE/name)==digest,'joint bank control receipt changed: '+name)
        verify_controls(HERE/name,HERE)
    previous_controls=verify_controls(PRIOR/'ranking-controls.json',PRIOR)
    gate=load_module('joint_rank_old_energy_admission',F3/'run_energy_ranking.py')
    admission=gate.preflight(F3/'energy-v2')
    previous=load_module('joint_rank_old_f3_inputs',F3/'run_ranking.py')
    data,base,old,available,fresh,old_inputs=previous.load_inputs(F3/'energy-v2')
    require(frozen['inputs']['energy_census_sha256']==old_inputs['census_sha256'],'joint bank old energy census differs')
    require(frozen['inputs']['energy_freeze_sha256']==old_inputs['feature_freeze_sha256'],'joint bank old energy freeze differs')
    require(frozen['inputs']['reservation_sha256']==RESERVATION,'joint bank reservation differs')
    require(len(data.groups)==1280,'old opened cohort differs')
    old_records=read(F3/'energy-v2/full-census.json')['records']
    values={name:[] for name in SCALARS};joint_available=[]
    for i,(group,record) in enumerate(zip(data.groups,census['records'])):
        require(record['index']==i and record['key']==group['key'],'joint query identity/order differs')
        require(record['candidates']==len(group['candidates']),'joint candidate universe differs')
        require(bool(record['common_spectra']>0)==bool(available[i]),'original graph availability differs')
        require(record['feature_freeze_sha256']==sha(freeze_path),'query feature freeze changed')
        require(record['source_trace_sha256']==old_records[i]['trace_sha256'],'query graph trace provenance differs')
        require(record['source_energy_features_sha256']==old_records[i]['features_sha256'],'query energy provenance differs')
        file=(bank/record['file']).resolve()
        require(file.is_relative_to(bank.resolve()),'joint feature path escaped bank')
        require(sha(file)==record['features_sha256'],'joint score bytes changed')
        with np.load(file,allow_pickle=False) as opened:
            arrays={name:opened[name] for name in opened.files}
            joint_available.append(validate_query_arrays(record,arrays,bool(available[i])))
            for name in SCALARS:values[name].append(np.asarray(arrays[name],dtype=float))
    values={name:np.concatenate(rows) for name,rows in values.items()}
    row_mask=np.repeat(np.asarray(joint_available,bool),data.lengths)
    rich=old['milp_rich']
    matrices={'common_rich':candidate_matrix(rich,values['milp'],row_mask,'common')}
    for name in SCALARS:
        key=name+'_joint' if name in METHODS else name
        matrices[key]=candidate_matrix(rich,values[name],row_mask,'joint')
    matrices={name:matrices[name] for name in PIPELINES}
    for matrix in matrices.values():validate_layout(data,matrix,available)
    inputs=dict(old_admission=admission,old_inputs=old_inputs,joint_census_sha256=sha(census_path),
        joint_feature_freeze_sha256=sha(freeze_path),joint_available=joint_available,
        prior_fitter_controls_sha256=previous_controls,prior_fitter_source_sha256=SHARED_SHA,
        source_modules={name:sha(WORK/name) for name in ('casmi/rank_certified.py','casmi/rank_voracity.py',
            'casmi/bit_fit.py','casmi/ranking.py','casmi/evaluation.py','scripts/run_fragment_f2.py')})
    return data,base,matrices,available,fresh,inputs


def freeze(output,inputs,matrices):
    controls_hash=verify_controls(HERE/'rank-controls.json',HERE)
    sources={name:sha(HERE/name) for name in ('rank.py','test_rank.py','rank_controls.py','PROTOCOL.md')}
    record=jsonable(dict(schema=1,inputs=inputs,source_sha256=sources,rank_controls_sha256=controls_hash,
        shared_numerics_sha256=SHARED_SHA,config=dict(pipelines=PIPELINES,penalties=PENALTIES,kappa=.5,
        matrix_widths={name:x.shape[1] for name,x in matrices.items()},
        primary='voracity_joint minus common_rich',selection='inner-only MRR; zero B0 wins ties, then stronger penalty',
        scalar_mask='old evidence AND actual cross-spectrum pairs AND every candidate jointly MILP-certified',
        masked_query_behavior='zero only the added scalar; keep common38 calibration',
        original_unavailable_behavior='exact B0 fallback',
        relationship_claim='positive intervals against common_rich, separable and unlinked',
        search_claim='positive Voracity minus greedy interval under same evidence/objective',
        intervals='2000 paired molecule bootstrap draws; seed628431; opened development only',
        full_candidates=True,holdout_sealed=True,no_submission=True)))
    destination=Path(output)/'ranking-freeze.json'
    if destination.exists():require(read(destination)==record,'ranking freeze changed')
    else:write(destination,record)
    return sha(destination)


def run(bank,output,freeze_only=True):
    began=time.perf_counter()
    data,base,matrices,available,fresh,inputs=load_inputs(bank)
    frozen_hash=freeze(output,inputs,matrices)
    if freeze_only:
        print('Layered ranking frozen; no development fit performed',flush=True);return
    index={g['key']:i for i,g in enumerate(data.groups)}
    scores={name:{} for name in ('baseline',)+PIPELINES};results=[];parity=[]
    for fold in range(5):
        prior=read(WORK/f'evidence/ranking-development-v2/fold-{fold}.json')
        validate_partition(prior['train'],prior['test'],prior['inner_validation'],fresh)
        training=[index[k] for k in prior['train']];external=[index[k] for k in prior['test']]
        hold=[index[k] for k in prior['inner_validation']];fitting=[i for i in training if i not in set(hold)]
        inner=offsets(data,base,prior['inner_stage'],fitting,hold)
        outer=offsets(data,base,prior['outer_stage'],training,external)
        inner_rr=evaluate_full_candidates(data,inner,hold);outer_rr=evaluate_full_candidates(data,outer,external)
        destination=Path(output)/f'fold-{fold}.json'
        if destination.exists():
            result=read(destination)
            require(result['ranking_freeze_sha256']==frozen_hash,'checkpoint freeze changed')
            require((result['training'],result['external'],result['inner_validation'])==(training,external,hold),'checkpoint partition changed')
            require(result['scores']['baseline']==outer_rr,'checkpoint B0 changed')
        else:
            result=dict(fold=fold,training=training,external=external,inner_validation=hold,
                inner_options={},choices={},outer_models={},scores=dict(baseline=outer_rr),ranking_freeze_sha256=frozen_hash)
        for name in PIPELINES:
            matrix=matrices[name]
            if name not in result['outer_models']:
                options=[dict(zero=True,mrr=float(np.mean(list(inner_rr.values()))),rr=inner_rr)]
                options.extend(trial(data,matrix,inner,fitting,hold,available,p) for p in PENALTIES)
                selected=choose(options)
                result['inner_options'][name]=options
                result['choices'][name]={k:v for k,v in selected.items() if k in ('zero','penalty','kappa','mrr')}
                if selected['zero']:
                    model=dict(zero=True,rr=outer_rr,external_ids=external,candidate_scores_sha256=score_digest(outer[data.rows(external)]))
                else:model=trial(data,matrix,outer,training,external,available,selected['penalty'])
                result['outer_models'][name]=model;result['scores'][name]=model['rr'];write(destination,result)
                print(f'Layered fold{fold} {name}: {result["choices"][name]}, externalMRR={np.mean(list(model["rr"].values())):.9f}',flush=True)
            model=result['outer_models'][name]
            replay=predict_saved(data,matrix,outer,external,available,model)
            require(score_digest(replay[data.rows(external)])==model['candidate_scores_sha256'],'saved score replay changed')
            require(evaluate_full_candidates(data,replay,external)==model['rr']==result['scores'][name],'saved ranks changed')
            for qi in external:
                if not available[qi]:
                    a,b=data.starts[qi:qi+2];require(score_digest(replay[a:b])==score_digest(outer[a:b]),'original unavailable fallback changed')
        archived=read(F3/f'energy-v2/evidence-replay-v2/fold-{fold}.json')
        validate_common_parity(result,archived)
        parity.append(dict(fold=fold,common_rich_choices_and_reciprocal_ranks_exact=True))
        results.append(result)
        for name in scores:
            require(not scores[name].keys() & result['scores'][name].keys(),'outer molecule duplicated')
            scores[name].update(result['scores'][name])
    require(all(len(rr)==1280 for rr in scores.values()),'incomplete outer molecule evaluation')
    write(Path(output)/'common-parity.json',dict(comparators=len(parity),checks=parity))
    pairs={(method+'_joint',reference) for method in METHODS for reference in ('baseline','common_rich','separable','unlinked')}
    pairs.update((('voracity_joint','greedy_joint'),('voracity_joint','milp_joint'),('separable','unlinked')))
    comparisons={a+'_minus_'+b:paired_report(scores[a],scores[b]) for a,b in sorted(pairs)}
    lower=lambda reference:comparisons['voracity_joint_minus_'+reference]['interval'][0]
    report=dict(scope='repeatedly opened development; conditional exploratory intervals, not fresh confirmation or Kaggle score',
        ranking_freeze_sha256=frozen_hash,molecules=1280,available_queries=int(available.sum()),
        baseline_fallback_queries=int((~available).sum()),joint_available_queries=sum(inputs['joint_available']),
        joint_scalar_masked_queries=1280-sum(inputs['joint_available']),
        mrr={k:float(np.mean(list(v.values()))) for k,v in scores.items()},
        top1={k:sum(x==1 for x in v.values()) for k,v in scores.items()},comparisons=comparisons,
        primary='voracity_joint_minus_common_rich',representation_gate=lower('common_rich')>0,
        relationship_gate=all(lower(r)>0 for r in ('common_rich','separable','unlinked')),
        search_advantage_gate=lower('greedy_joint')>0,
        zero_selections={name:sum(r['choices'][name]['zero'] for r in results) for name in PIPELINES},
        common_rich_parity_exact=True,holdout_sealed=True,reservation_sha256=RESERVATION,
        score_vectors_replayed=5*len(PIPELINES)*4,wall_seconds=time.perf_counter()-began)
    write(Path(output)/'results.json',report);print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--bank',type=Path,default=HERE/'local-work/bank-v1')
    parser.add_argument('--output',type=Path,default=HERE/'local-work/ranking-v1')
    parser.add_argument('--run',action='store_true',help='Execute frozen ranking; default only freezes')
    args=parser.parse_args();run(args.bank.resolve(),args.output.resolve(),freeze_only=not args.run)
