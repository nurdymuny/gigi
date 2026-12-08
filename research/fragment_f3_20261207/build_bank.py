"""Replay opened F2 graphs while retaining spectrum/condition/assignment evidence.

Only the already-opened pilot is read. Existing F2 files are immutable inputs.
All newly generated data are private local cache files beneath this directory.
"""
import os
os.environ['OMP_NUM_THREADS']='1'
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
os.environ['NUMBA_CACHE_DIR']=str(__import__('pathlib').Path(__file__).resolve().parent/'cache'/'numba')
import argparse
import gzip
import hashlib
import io
import json
import sys
import time
from dataclasses import asdict, replace
from multiprocessing import get_context
from pathlib import Path

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
WORK=Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
sys.path.insert(0,str(WORK))
sys.path.insert(0,str(HERE))
import numpy as np
import pandas as pd
from scripts.build_fragment_inputs import load_opened,RESERVATION
from scripts.build_rank_features import CACHE,POOL,load_upstream
from casmi.fragment_graph import baseline_rows,enumerate_fragments,unique_masses
from casmi.f2_fragment_graph import Prepared,build_indexed,precursor_consistent
from casmi.f2_fragment_fast import solve_fast
from casmi.f2_fragment_oracle import certify_strict
from casmi.fragment_score import Graph,Problem
from casmi.f2_fragment_rank import features as f2_features
import features as rich_features

METHODS=('greedy','voracity','milp','no_edges')
KAPPA=.5
STATE=None


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name(path.name+'.tmp')
    temporary.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    os.replace(temporary,path)


def metadata_value(value):
    if value is None:return ''
    try:
        if pd.isna(value):return ''
    except (TypeError,ValueError):pass
    return str(value)


def energy_value(value):
    try:return float(value)
    except (ValueError,TypeError):return np.nan


def initialize(destination,freeze_sha):
    global STATE
    chem,fpnet,_,frag=load_upstream()
    pool=pd.read_parquet(POOL/'pool_meta.parquet')
    STATE=(chem,fpnet,frag,pool,np.load(POOL/'pool_frag_mass.npy',mmap_mode='r'),
           np.load(POOL/'pool_frag_off.npy',mmap_mode='r'),Path(destination),freeze_sha)
    solve_fast(Graph((),()),'greedy',KAPPA)


def verify_no_edges_optimum(graph,result):
    """An edgeless graph separates by peak; verify the exact scalar optimum."""
    if any(node.parents for node in graph.nodes):raise AssertionError('no-edge control still has parents')
    p=Problem(graph,KAPPA);best={}
    for node in graph.nodes:
        value=p.unary(node)-(0 if node.root else KAPPA*graph.weights[node.peak])
        best[node.peak]=max(best.get(node.peak,0.),value)
    expected=sum(best.values())
    if abs(result['score']-expected)>1e-8:
        raise AssertionError('no-edge greedy does not reach separable optimum')


def check_mean_parity(actual,expected):
    np.testing.assert_allclose(actual,expected,rtol=1e-11,atol=1e-11,
                               err_msg='retained spectrum means changed frozen F2 features')


def calculate(task):
    qi,group,rows,old=task;began=time.perf_counter()
    chem,fpnet,frag,pool,masses,offset,destination,freeze_sha=STATE
    pids=group['pids'];nc=len(pids);usable=old['common_indices'];ns=len(usable)
    if old['source_spectra']!=len(rows) or old['candidates']!=nc:raise AssertionError('F2 cohort alignment changed')
    energies=np.array([energy_value(rows[si].get('collision_energy_ev')) for si in usable],float)
    strata=[tuple(metadata_value(rows[si].get(k)) for k in
                  ('adduct','ionization_mode','instrument_type','ingest_lib')) for si in usable]
    row_ids=np.array([metadata_value(rows[si].get('row_id')) for si in usable])
    pm={};pi={}
    for si in usable:
        row=rows[si]
        if row['adduct'] not in ('[M+H]+','[M-H]-'):raise AssertionError('frozen common spectrum has unsupported adduct')
        mass=float(chem.neutral_mass([row['precursor_mz']],[row['adduct']])[0])
        if not precursor_consistent(pool.iloc[pids].mass.to_numpy(),mass):raise AssertionError('frozen precursor parity changed')
        mz=np.asarray(row['ms2_mzs']);it=np.asarray(row['ms2_normalized_intensities'])
        if not np.isfinite(mz).all() or not np.isfinite(it).all() or np.any(it<0):raise AssertionError('invalid frozen peak arrays')
        pm[si],sqrt=fpnet.prep_peaks(mz,it,row['precursor_mz']);pi[si]=sqrt*sqrt
    per={m:np.zeros((nc,ns,12),float) for m in METHODS}
    means={m:np.zeros((nc,8),float) for m in METHODS}
    output={m:np.zeros((nc,38),float) for m in METHODS}
    timings={m:0. for m in METHODS};exhaustions={m:0 for m in METHODS}
    graph_hash=hashlib.sha256();mask_checks=0;certified=0;graphs_scored=0;edges=0
    trace=destination/f'{qi:04d}.jsonl.gz';temp_trace=trace.with_name(trace.name+'.tmp')
    destination.mkdir(parents=True,exist_ok=True)
    with temp_trace.open('wb') as raw:
        with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as gz:
            with io.TextIOWrapper(gz,encoding='utf-8',newline='\n') as stream:
                def emit(record):stream.write(json.dumps(record,separators=(',',':'),allow_nan=False)+'\n')
                emit(dict(kind='query',index=qi,key=group['key'],pids=pids,source_indices=usable,
                          energies=[float(x) if np.isfinite(x) else None for x in energies],
                          strata=strata,row_ids=row_ids.tolist(),freeze_sha256=freeze_sha,
                          spectra=[dict(source_index=int(si),mz=np.asarray(pm[si]).tolist(),
                                        intensity=np.asarray(pi[si]).tolist()) for si in usable]))
                for ci,pid in enumerate(pids):
                    if not ns:continue
                    fragments,bonds=enumerate_fragments(pool.iloc[pid].smiles,chem,frag)
                    cached=masses[offset[pid]:offset[pid+1]]
                    if not np.array_equal(unique_masses(fragments,masses.dtype),cached):raise AssertionError('fragment mass parity changed')
                    prepared=Prepared(fragments,bonds,frag)
                    for sj,si in enumerate(usable):
                        graph,_=build_indexed(prepared,pm[si],pi[si],rows[si]['adduct'],chem,frag,
                            source_id=f'f2:{group["key"]}:{rows[si]["row_id"]}:{pid}')
                        graph_hash.update(graph.digest.encode());graphs_scored+=1;edges+=sum(len(n.parents) for n in graph.nodes)
                        actual=np.zeros(len(pm[si]),bool)
                        for node in graph.nodes:actual[node.peak]=True
                        official=np.zeros(len(pm[si]),bool)
                        for delta in frag.ion_deltas(rows[si]['adduct']):
                            official|=frag.explain_peaks(cached,np.asarray(pm[si],float),np.sqrt(np.asarray(pi[si],float)),delta,2,.01,15.)
                        if not np.array_equal(actual,official):raise AssertionError('exact baseline match mask changed')
                        mask_checks+=1
                        bare=replace(graph,nodes=tuple(replace(n,parents=()) for n in graph.nodes))
                        results={};reference=None;best=-np.inf
                        for method in METHODS:
                            start=time.perf_counter();used=bare if method=='no_edges' else graph
                            if method=='milp':
                                result=certify_strict(graph,KAPPA,time_limit=60.,node_limit=100000)
                                if not result['certified']:raise AssertionError(f'uncertified oracle: {qi}/{ci}/{si}')
                                if result['score']<best-1e-8:raise AssertionError('oracle below known heuristic incumbent')
                                certified+=1
                            else:
                                result=solve_fast(used,'greedy' if method=='no_edges' else method,KAPPA,
                                                  limit=100000,expected_hash=used.digest)
                                exhaustions[method]+=result['budget_exhausted']
                                if method=='no_edges':verify_no_edges_optimum(bare,result)
                                else:best=max(best,result['score'])
                            timings[method]+=time.perf_counter()-start
                            if method=='greedy':reference=result['score']
                            if method in ('voracity','milp') and result['score']<reference-1e-8:raise AssertionError('greedy retention failed')
                            vector=rich_features.per_spectrum(used,result['assignment'],pm[si],len(cached),KAPPA)
                            original=f2_features(used,result['assignment'],pm[si],len(cached),KAPPA)
                            np.testing.assert_array_equal(vector[:8],original)
                            per[method][ci,sj]=vector;means[method][ci]+=vector[:8]/ns
                            results[method]=result
                        # Complete hypothesis graph retained once; methods share it.
                        # The no-edge control is reconstructed by deleting parents.
                        emit(dict(kind='graph',candidate_index=ci,pid=int(pid),source_index=int(si),
                                  graph_sha256=graph.digest,graph=asdict(graph),results=results))
                    for method in METHODS:
                        output[method][ci]=rich_features.aggregate(per[method][ci],energies,strata)
                        check_mean_parity(output[method][ci,:8],means[method][ci])
    if graph_hash.hexdigest()!=old['graph_sequence_sha256']:raise AssertionError('shared graph sequence changed')
    oldpath=CACHE/'fragment-f2-v2/queries'/f'{qi:04d}.npz'
    if sha(oldpath)!=old['features_sha256']:raise AssertionError('frozen F2 feature bytes changed')
    with np.load(oldpath) as olddata:
        for method in METHODS:check_mean_parity(means[method],olddata[method][1])
        check_mean_parity(means['greedy'][:,:4],olddata['b1'])
    for method in METHODS:
        output[method+'_mean']=means[method]
        output[method+'_per_spectrum']=per[method]
    b1_indices=np.r_[0:4,12:16,24:28,36:38]
    output['b1']=output['greedy'][:,b1_indices]
    output['b1_mean']=means['greedy'][:,:4]
    for method in METHODS:check_mean_parity(output[method][:,b1_indices],output['b1'])
    output.update(energies=energies,strata=np.array(strata,dtype=str).reshape(ns,4),
                  row_ids=row_ids,source_indices=np.array(usable,int))
    path=destination/f'{qi:04d}.npz';tmp=path.with_name(path.name+'.tmp')
    with tmp.open('wb') as stream:np.savez_compressed(stream,**output)
    os.replace(tmp,path);os.replace(temp_trace,trace)
    record=dict(index=qi,key=group['key'],candidates=nc,source_spectra=len(rows),common_spectra=ns,
                common_indices=usable,graphs_scored=graphs_scored,mask_checks=mask_checks,
                edges=edges,oracle_certified=certified,graph_sequence_sha256=graph_hash.hexdigest(),
                features_sha256=sha(path),trace_sha256=sha(trace),trace_bytes=trace.stat().st_size,
                timings=timings,budget_exhaustions=exhaustions,seconds=time.perf_counter()-began,
                feature_freeze_sha256=freeze_sha,mean_parity_passed=True)
    write(destination/f'{qi:04d}.json',record)
    return record


def source_freeze(sources,mode):
    old=json.loads((WORK/'evidence/fragment-f2/feature-freeze.json').read_text())
    for name,digest in old['sources'].items():
        if sha(WORK/name)!=digest:raise AssertionError(f'old F2 source changed: {name}')
    newnames=['build_bank.py','features.py','test_bank.py','PROTOCOL.md']
    if mode=='full':newnames+=['test_features.py','controls.py','run_ranking.py','test_ranking.py','check_ranking_controls.py']
    return dict(schema=1,mode=mode,kappa=KAPPA,methods=METHODS,source_files={name:sha(HERE/name) for name in newnames},
                original_f2_freeze_sha256=sha(WORK/'evidence/fragment-f2/feature-freeze.json'),
                original_census_sha256=sha(WORK/'evidence/fragment-f2/common-spectrum-census.json'),
                inputs=sources,reservation_sha256=RESERVATION,
                config=dict(work_limit=100000,milp_seconds=60,milp_nodes=100000,workers=8,
                            original_common_indices_only=True,no_new_labels=True))


def verify_control_receipt(path):
    receipt=json.loads(Path(path).read_text())
    if receipt.get('baseline_pass') is not True or receipt.get('restored_pass') is not True:
        raise AssertionError(f'intact/restored tests not green: {path}')
    mutants=receipt.get('mutants',{})
    if not mutants or not all(r.get('killed') is True for r in mutants.values()):
        raise AssertionError(f'non-vacuous source-removal controls required: {path}')
    for name,digest in receipt['sources'].items():
        if sha(HERE/name)!=digest:raise AssertionError(f'stale source-removal controls: {name}')
    return sha(path)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--smoke-count',type=int,default=0)
    parser.add_argument('--full',action='store_true');parser.add_argument('--workers',type=int,default=8)
    args=parser.parse_args()
    if bool(args.smoke_count)==bool(args.full):parser.error('choose positive --smoke-count or --full')
    if args.smoke_count<0 or not 1<=args.workers<=8:parser.error('invalid bounded work arguments')
    mode='full' if args.full else 'smoke'
    control_receipts={}
    if args.full:
        for name in ('feature-controls.json','ranking-controls.json'):
            control_receipts[name]=verify_control_receipt(HERE/name)
    groups,spectra,_,_,_,_,_,_,sources=load_opened()
    if len(groups)!=1280:raise AssertionError('opened cohort size changed')
    census=json.loads((WORK/'evidence/fragment-f2/common-spectrum-census.json').read_text())
    if census['queries']!=1280:raise AssertionError('F2 census size changed')
    freeze=source_freeze(sources,mode);freeze['controls']=control_receipts;freeze=json.loads(json.dumps(freeze))
    freeze_path=HERE/(mode+'-feature-freeze.json')
    if freeze_path.exists():
        if json.loads(freeze_path.read_text())!=freeze:raise AssertionError('frozen F3 feature build changed')
    else:write(freeze_path,freeze)
    freeze_sha=sha(freeze_path);destination=HERE/'cache'/mode/'queries'
    destination.mkdir(parents=True,exist_ok=True)
    selected=range(1280) if args.full else range(min(args.smoke_count,1280))
    rows={key:baseline_rows(frame) for key,frame in spectra.groupby('official_key',sort=False)}
    tasks=[];records=[]
    for qi in selected:
        group=groups[qi];old=census['records'][qi]
        if old['index']!=qi or old['key']!=group['key']:raise AssertionError('original query order changed')
        subset=rows.get(group['key'],[])
        if len(subset)!=group['spectra']:raise AssertionError('original source view selection changed')
        receipt=destination/f'{qi:04d}.json'
        if receipt.exists():
            record=json.loads(receipt.read_text())
            if record['feature_freeze_sha256']!=freeze_sha:raise AssertionError('resume belongs to another freeze')
            if sha(receipt.with_suffix('.npz'))!=record['features_sha256']:raise AssertionError('resume feature file changed')
            if sha(destination/f'{qi:04d}.jsonl.gz')!=record['trace_sha256']:raise AssertionError('resume trace changed')
            records.append(record)
        else:tasks.append((qi,group,subset,old))
    started=time.perf_counter()
    with get_context('spawn').Pool(processes=args.workers,initializer=initialize,initargs=(str(destination),freeze_sha)) as workers:
        for record in workers.imap_unordered(calculate,tasks,chunksize=1):
            records.append(record)
            print(f'F3 {mode} {len(records)}/{len(selected)} query={record["index"]} spectra={record["common_spectra"]} graphs={record["graphs_scored"]} sec={record["seconds"]:.1f}',flush=True)
    records.sort(key=lambda r:r['index'])
    result=dict(mode=mode,queries=len(records),available_queries=sum(r['common_spectra']>0 for r in records),
                baseline_fallback_queries=sum(r['common_spectra']==0 for r in records),
                common_spectra=sum(r['common_spectra'] for r in records),graphs_scored=sum(r['graphs_scored'] for r in records),
                oracle_certified=sum(r['oracle_certified'] for r in records),records=records,
                feature_freeze_sha256=freeze_sha,holdout_sealed=True,wall_seconds=time.perf_counter()-started,
                source_freeze_path=freeze_path.name)
    write(HERE/(mode+'-census.json'),result)
    print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2),flush=True)


if __name__=='__main__':main()
