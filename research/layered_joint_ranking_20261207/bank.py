"""Frozen joint inference over already-opened cached graphs; no fresh inputs."""
from __future__ import annotations
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
import argparse
import gzip
import hashlib
import importlib.util
import json
from multiprocessing import get_context
from pathlib import Path
import sys
import time
import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'candidate_evidence_fingerprint_20261207'
OLD=HERE.parent/'fragment_f3_20261207'
METHODS=('greedy','voracity','milp','separable','unlinked')
PRIOR_FREEZE='27df96d7274af8b5a1ffae30cc04323963171a60d469ee82f84c2a74c427ad44'
PRIOR_CENSUS='45a8f3fd4e22a2e8682d4380076adaa4883719f8090fa6f92bb71bef61336e15'


def require(value,message):
    if not value:raise AssertionError(message)

def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))

def native(value):
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,dict):return {str(k):native(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [native(v) for v in value]
    return value

def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.tmp')
    tmp.write_text(json.dumps(native(value),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    os.replace(tmp,path)

def verify_digest(actual,expected):
    require(actual==expected,'frozen digest differs')

def legacy():
    path=PRIOR/'local-work/bank-v1/feature-freeze.json'
    verify_digest(sha(path),PRIOR_FREEZE)
    for name,digest in read(path)['sources'].items():verify_digest(sha(PRIOR/name),digest)
    spec=importlib.util.spec_from_file_location('joint_prior_admission',PRIOR/'bank.py')
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
    return module

def preflight():
    previous=legacy();census,groups,inputs=previous.preflight()
    p=PRIOR/'local-work/bank-v1/census.json';verify_digest(sha(p),PRIOR_CENSUS)
    pairs=read(p)
    require(len(pairs['records'])==len(census['records'])==1280,'cohort size changed')
    for row,record in zip(pairs['records'],census['records']):
        require((row['index'],row['key'],row['candidates'])==(record['index'],record['key'],record['candidates']),'pair census alignment')
    return previous,census,groups,pairs,dict(inputs,prior_fingerprint_census_sha256=PRIOR_CENSUS,
        prior_fingerprint_freeze_sha256=PRIOR_FREEZE)

def common_available(eligible,certified,attempted):
    certified=np.asarray(certified,bool);attempted=np.asarray(attempted,bool)
    require(certified.shape==attempted.shape and certified.ndim==1,'certificate layout')
    require(np.all(~certified|attempted),'unattempted candidate cannot certify')
    require(not any(attempted[i] and not attempted[i-1] for i in range(1,len(attempted))),'attempts must form prefix')
    if eligible:
        failed=np.flatnonzero(attempted&~certified)
        require(not len(failed) or not attempted[int(failed[0])+1:].any(),'solves continued after common fallback')
    else:require(not attempted.any(),'ineligible query must not acquire joint measurements')
    return bool(eligible and len(certified)>0 and certified.all())

def validate_outputs(arrays,count):
    require(set(arrays)==set(METHODS)|{'certified','attempted'},'candidate array key mismatch')
    require(all(np.asarray(v).shape==(count,) for v in arrays.values()),'full candidate layout differs')
    require(all(np.isfinite(arrays[m]).all() for m in METHODS),'nonfinite candidate score')

def reconcile_certificate(problem,oracle,searched,known_feasible_score=None):
    """A contradicted numerical bound is unavailable, never an optimal score."""
    lower_bounds=[r['score'] for r in searched.values()]
    if known_feasible_score is not None:
        require(np.isfinite(known_feasible_score),'known feasible score must be finite')
        lower_bounds.append(known_feasible_score)
    if oracle['certified'] and oracle['score']<max(lower_bounds)-1e-8:
        from joint import numerical_refusal
        safe=numerical_refusal(problem,'external_feasible_witness_exceeds_certificate',
            raw_diagnostics=dict(claimed_score=oracle['score'],claimed_bound=oracle['bound'],
                witness_scores={m:r['score'] for m,r in searched.items()},
                known_feasible_score=known_feasible_score),nodes=oracle['nodes'])
        component={k:safe[k] for k in ('score','bound','gap','certified','status','nodes')}
        component['scope']='whole-problem analytical bound after numerical refusal'
        safe.update(time_limit=oracle['time_limit'],node_limit=oracle['node_limit'],
            elapsed_seconds=oracle['elapsed_seconds'],components=1,component_receipts=[component],
            problem_sha256=problem.digest,discarded_numerical_certificate=oracle,
            certificate_scope='whole problem analytical bound; not a componentwise optimality certificate',
            original_factor_components=oracle.get('components'))
        return safe,searched
    return oracle,None

def select_pilot(records):
    eligible=[r for r in records if r['pair_count']>0 and r['candidates']>0]
    eligible.sort(key=lambda r:hashlib.sha256(r['key'].encode()).hexdigest())
    return [dict(index=r['index'],key=r['key'],candidate_indices=list(range(min(2,r['candidates'])))) for r in eligible[:16]]

def selection_only():
    _,_,_,pairs,inputs=preflight()
    record=dict(rule='16 lowest SHA256 query keys with compatible pairs; first two candidate indices; all spectra/nodes',
        selected=select_pilot(pairs['records']),inputs=inputs,protocol_sha256=sha(HERE/'PROTOCOL.md'),
        before_new_trace_reads=True,no_labels_or_ranking_used=True)
    path=HERE/'local-work/pilot-selection.json'
    if path.exists():require(read(path)==record,'pilot selection changed')
    else:write(path,record)
    return record

def controls():
    names=('joint','search','bank','certificate','refusal');out={}
    for name in names:
        path=HERE/(name+'-controls.json');r=read(path)
        require(r['baseline_pass'] and r['restored_pass'] and r['mutants'] and all(m['killed'] for m in r['mutants'].values()),'source-removal controls failed '+name)
        for source,digest in r['sources'].items():verify_digest(sha(HERE/source),digest)
        out[path.name]=sha(path)
    return out

def freeze(output,mode,workers,inputs):
    selected=selection_only()
    sources=('bank.py','test_bank.py','bank_controls.py','joint.py','test_joint.py','joint_controls.py',
             'search.py','test_search.py','search_controls.py','PROTOCOL.md','DESIGN_NOTES.md',
             'test_certificate_regression.py','certificate_controls.py','audit_joint.py',
             'test_numerical_refusal.py','refusal_controls.py')
    frozen=dict(schema=1,inputs=inputs,sources={n:sha(HERE/n) for n in sources},controls_sha256=controls(),
        pilot_selection_sha256=sha(HERE/'local-work/pilot-selection.json'),
        config=dict(mode=mode,workers=workers,beta=.25,gamma=.25,kappa=.5,lambda_m=.5,
            work_limit=100000,milp_seconds=2.,milp_nodes=100000,common_query_fallback=True,
            short_circuit_after_uncertified=(mode=='full')),created_before_new_solves=True,holdout_sealed=True)
    path=output/'feature-freeze.json'
    if path.exists():require(read(path)==frozen,'joint feature freeze changed')
    else:write(path,frozen)
    return sha(path),frozen,selected

def calculate(task):
    from joint import build,certify
    from search import solve_both
    previous=legacy()
    record,pids,pair_record,destination,freeze_hash,mode,candidate_indices=task
    destination=Path(destination);qi=record['index'];receipt_path=destination/'queries'/f'{qi:04d}.json'
    output=receipt_path.with_suffix('.npz');traceout=receipt_path.with_suffix('.jsonl.gz')
    if receipt_path.exists():
        receipt=read(receipt_path)
        require(receipt['feature_freeze_sha256']==freeze_hash,'checkpoint freeze changed')
        verify_digest(sha(output),receipt['features_sha256']);verify_digest(sha(traceout),receipt['joint_trace_sha256'])
        return receipt
    started=time.perf_counter();ns=record['common_spectra'];nc=record['candidates'];indices=list(candidate_indices)
    trace=OLD/'cache/full/queries'/f'{qi:04d}.jsonl.gz';energy=OLD/'energy-v2/cache/full/queries'/f'{qi:04d}.npz'
    verify_digest(sha(trace),record['trace_sha256']);verify_digest(sha(energy),record['features_sha256'])
    with np.load(energy,allow_pickle=False) as values:
        row_ids=values['row_ids'].tolist();strata=values['strata'].tolist();off=values['raw_energy_offsets'];ev=values['raw_energy_values']
        require(len(off)==ns+1 and off[0]==0 and off[-1]==len(ev) and np.all(np.diff(off)>=0),'energy offsets')
        energies=[ev[off[i]:off[i+1]].tolist() for i in range(ns)]
        require(values['source_indices'].tolist()==record['common_indices'],'energy spectrum alignment')
    arrays={m:np.zeros(len(indices)) for m in METHODS};arrays.update(certified=np.zeros(len(indices),bool),attempted=np.zeros(len(indices),bool))
    eligible=bool(ns and pair_record['pair_count']>0 and nc)
    halted=False;graph_digest=hashlib.sha256();graphs=0;details=[];position={ci:i for i,ci in enumerate(indices)}
    traceout.parent.mkdir(parents=True,exist_ok=True);temporary=traceout.with_name(traceout.name+'.tmp')
    with gzip.open(trace,'rt',encoding='utf-8') as stream,gzip.open(temporary,'wt',encoding='utf-8') as out:
        header=json.loads(next(stream));previous.validate_header(header,record,pids,row_ids,strata)
        peaks={r['source_index']:r for r in header['spectra']}
        max_candidate=max(indices,default=-1) if mode=='pilot' else nc-1
        for ci,pid in enumerate(pids):
            if ci>max_candidate:break
            observations=[];original=[]
            for sj,si in enumerate(record['common_indices']):
                line=next(stream,None);require(line is not None,'missing graph cell');item=json.loads(line)
                previous.verify_graph_record(item,ci,si,pid);graph_digest.update(item['graph_sha256'].encode());graphs+=1
                original.append(item)
                observations.append(dict(spectrum_id=row_ids[sj],source_index=si,stratum=strata[sj],raw_energy=energies[sj],
                    prepared_mz=peaks[si]['mz'],prepared_intensity=peaks[si]['intensity'],graph=item['graph'],results=item['results']))
            if ci not in position:continue
            ix=position[ci]
            if ns:
                arrays['separable'][ix]=sum(r['results']['milp']['score'] for r in original)/ns
                # The original no-edges assignments were independently checked as
                # the closed-form per-peak optimum by verify_graph_record.
                arrays['unlinked'][ix]=sum(r['results']['no_edges']['score'] for r in original)/ns
            entry=dict(candidate_index=ci,pid=pid,attempted=False,certified=False)
            if eligible and (not halted or mode=='pilot'):
                before=time.perf_counter();problem=build(observations)
                require(problem.metadata['comparable_pairs']==pair_record['pair_count'] and problem.metadata['energy_pairs']==pair_record['energy_pair_count'],'joint scope differs from measured census')
                problem_hash=problem.digest;built=time.perf_counter()-before
                oracle=certify(problem,time_limit=2.,node_limit=100000);arrays['attempted'][ix]=True
                require(problem.digest==problem_hash,'oracle changed shared problem')
                arrays['certified'][ix]=bool(oracle['certified'])
                if oracle.get('score') is not None:arrays['milp'][ix]=float(oracle['score'])
                entry.update(attempted=True,certified=bool(oracle['certified']),problem_sha256=problem_hash,
                    node_count=len(problem.node_ids),factor_count=len(problem.factors),factor_counts=problem.metadata['factor_counts'],
                    build_seconds=built,milp=oracle)
                if oracle['certified']:
                    searched=solve_both(problem,work_limit=100000)
                    # Search API returns two named results, both derived from the same immutable problem.
                    if isinstance(searched,tuple):searched=dict(zip(('greedy','voracity'),searched))
                    for method in ('greedy','voracity'):
                        result=searched[method];score=problem.score(result['assignment'])
                        require(abs(score-result['score'])<=1e-9,'heuristic direct score disagreement')
                        require(result['work']<=result['work_limit']==100000,'unequal or exceeded heuristic budget')
                    require(searched['voracity']['score']>=searched['greedy']['score']-1e-9,'greedy safeguard lost')
                    oracle,witnesses=reconcile_certificate(problem,oracle,searched,known_feasible_score=arrays['separable'][ix])
                    if witnesses is not None:
                        arrays['certified'][ix]=False;arrays['milp'][ix]=oracle['score'];halted=True
                        entry.update(certified=False,milp=oracle,rejected_search_witnesses=witnesses)
                    else:
                        for method in ('greedy','voracity'):
                            arrays[method][ix]=searched[method]['score'];entry[method]=searched[method]
                    require(problem.digest==problem_hash,'search changed shared problem')
                else:halted=True
            out.write(json.dumps(native(entry),sort_keys=True,allow_nan=False)+'\n');details.append(entry)
        if mode=='full':
            require(not any(x.strip() for x in stream),'extra graph cells')
            verify_digest(graph_digest.hexdigest(),record['graph_sequence_sha256'])
            require(graphs==record['graphs_scored'],'graph count changed')
    os.replace(temporary,traceout)
    validate_outputs(arrays,len(indices))
    certified_all=bool(len(indices) and arrays['certified'].all())
    available=common_available(eligible,arrays['certified'],arrays['attempted']) if mode=='full' else bool(eligible and certified_all)
    tmp=output.with_name(output.name+'.tmp')
    with tmp.open('wb') as stream:np.savez_compressed(stream,**arrays)
    os.replace(tmp,output)
    receipt=dict(index=qi,key=record['key'],candidates=len(indices),original_candidates=nc,candidate_indices=indices,
        common_spectra=ns,eligible=eligible,certified_all=certified_all,joint_available=available,
        pair_count=pair_record['pair_count'],energy_pair_count=pair_record['energy_pair_count'],
        file=str(output.relative_to(destination)).replace('\\','/'),features_sha256=sha(output),
        joint_trace_file=str(traceout.relative_to(destination)).replace('\\','/'),joint_trace_sha256=sha(traceout),
        feature_freeze_sha256=freeze_hash,source_trace_sha256=record['trace_sha256'],source_energy_features_sha256=record['features_sha256'],
        graph_sequence_sha256=graph_digest.hexdigest(),graphs_checked=graphs,
        attempted=int(arrays['attempted'].sum()),certified=int(arrays['certified'].sum()),
        unresolved=int(np.sum(arrays['attempted']&~arrays['certified'])),
        numerical_refusals=sum(r.get('milp',{}).get('status')=='numerical_refusal' for r in details),
        budget_exhaustions={m:sum(bool(r.get(m,{}).get('exhausted',False)) for r in details) for m in ('greedy','voracity')},
        accepted_pair_moves=sum(r.get('voracity',{}).get('accepted_pair_moves',0) for r in details),
        seconds=time.perf_counter()-started,mode=mode)
    write(receipt_path,receipt);return receipt

def run(output,mode='pilot',workers=4,freeze_only=False):
    output=Path(output).resolve();require(output.is_relative_to(HERE),'output outside experiment')
    _,census,groups,pairs,inputs=preflight();freeze_hash,frozen,selected=freeze(output,mode,workers,inputs)
    if freeze_only:print(json.dumps(dict(freeze_sha256=freeze_hash,freeze_only=True)),flush=True);return
    selection={r['index']:r['candidate_indices'] for r in selected['selected']}
    tasks=[]
    for r in census['records']:
        qi=r['index']
        if mode=='pilot' and qi not in selection:continue
        indices=selection[qi] if mode=='pilot' else list(range(r['candidates']))
        tasks.append((r,groups[qi]['pids'],pairs['records'][qi],str(output),freeze_hash,mode,indices))
    began=time.perf_counter();records=[]
    with get_context('spawn').Pool(workers) as pool:
        for record in pool.imap_unordered(calculate,tasks,chunksize=1):
            records.append(record)
            if mode=='pilot' or len(records)%20==0:
                print(f'Joint {mode} {len(records)}/{len(tasks)}; certifiedqueries={sum(r["joint_available"] for r in records)}; elapsed={time.perf_counter()-began:.1f}s',flush=True)
    records.sort(key=lambda r:r['index'])
    require([r['index'] for r in records]==sorted(t[0]['index'] for t in tasks),'query universe changed')
    for name,digest in frozen['sources'].items():verify_digest(sha(HERE/name),digest)
    summary=dict(schema=1,mode=mode,queries=len(records),feature_freeze_sha256=freeze_hash,records=records,
        eligible_queries=sum(r['eligible'] for r in records),joint_available_queries=sum(r['joint_available'] for r in records),
        graphs_checked=sum(r['graphs_checked'] for r in records),attempted=sum(r['attempted'] for r in records),
        certified=sum(r['certified'] for r in records),unresolved=sum(r['unresolved'] for r in records),
        numerical_refusals=sum(r['numerical_refusals'] for r in records),
        accepted_pair_moves=sum(r['accepted_pair_moves'] for r in records),
        budget_exhaustions={m:sum(r['budget_exhaustions'][m] for r in records) for m in ('greedy','voracity')},
        seconds=time.perf_counter()-began,holdout_sealed=True,no_new_ranking_fit=True,inputs=inputs)
    write(output/'census.json',summary);print(json.dumps({k:v for k,v in summary.items() if k!='records'},indent=2),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=HERE/'local-work/pilot-v1')
    parser.add_argument('--mode',choices=('pilot','full'),default='pilot');parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--freeze-only',action='store_true');parser.add_argument('--select-only',action='store_true')
    args=parser.parse_args()
    require(1<=args.workers<=8,'workers must be1..8')
    if args.select_only:print(json.dumps(selection_only(),indent=2))
    else:run(args.output,args.mode,args.workers,args.freeze_only)
