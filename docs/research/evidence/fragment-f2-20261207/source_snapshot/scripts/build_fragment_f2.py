"""Full-query common-spectrum census and label-free F2 feature bank."""
import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,json,time,hashlib
from pathlib import Path
from dataclasses import replace
from multiprocessing import get_context
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.build_fragment_inputs import load_opened,write,sha,RESERVATION,LOCAL as F1LOCAL
from scripts.build_rank_features import CACHE,POOL,load_upstream
from casmi.fragment_graph import baseline_rows,enumerate_fragments,unique_masses,Refusal
from casmi.f2_fragment_graph import Prepared,build_indexed,precursor_consistent,invalidate_spectrum
from casmi.f2_fragment_fast import solve_fast
from casmi.f2_fragment_oracle import certify_strict as certify
from casmi.f2_fragment_rank import features
LOCAL=CACHE/'fragment-f2-v2';OUT=ROOT/'evidence/fragment-f2'
METHODS=('greedy','greedy_swap','voracity','milp','no_edges');KAPPAS=(.25,.5,1.)
STATE=None


def frozen(sources):
    paths=[ROOT/'casmi'/n for n in ['f2_fragment_fast.py','f2_fragment_graph.py','f2_fragment_rank.py','f2_fragment_oracle.py',
           'fragment_graph.py','fragment_score.py','fragment_search.py','fragment_oracle.py','rank_certified.py','rank_voracity.py','strong_baseline.py','bit_fit.py','evaluation.py']]
    paths +=[ROOT/'scripts'/n for n in ['build_fragment_f2.py','run_fragment_f2.py','check_fragment_f2_controls.py']]
    paths +=[ROOT/'tests/test_fragment_f2.py',ROOT/'docs/FRAGMENT_F2_PROTOCOL.md']
    return dict(sources={str(p.relative_to(ROOT)):sha(p) for p in paths},inputs=sources,
        prior_folds={str(i):sha(ROOT/f'evidence/ranking-development-v2/fold-{i}.json') for i in range(5)},
        config=dict(methods=METHODS,kappas=KAPPAS,penalties=[.1,1.,10.],work_limit=100000,
                    milp_seconds=60,milp_nodes=100000,milp_objective_scale=1e6,milp_feasibility_tolerance=1e-9,
                    workers=8,permutations='deferred; primary includes no-edges equal-capacity control'),
        reservation=RESERVATION)


def initialize():
    global STATE
    chem,fpnet,_,frag=load_upstream()
    pool=pd.read_parquet(POOL/'pool_meta.parquet')
    STATE=(chem,fpnet,frag,pool,np.load(POOL/'pool_frag_mass.npy',mmap_mode='r'),np.load(POOL/'pool_frag_off.npy',mmap_mode='r'))
    from casmi.fragment_score import Graph
    solve_fast(Graph((),()),'greedy')


def calculate(task):
    qi,group,rows=task;start=time.perf_counter()
    chem,fpnet,frag,pool,masses,offset=STATE;pids=group['pids'];nc=len(pids);ns=len(rows)
    common=np.zeros(ns,bool);reasons={};pm=[];pi=[]
    for si,row in enumerate(rows):
        pm.append(None);pi.append(None)
        if row['adduct'] not in ('[M+H]+','[M-H]-'):reasons[str(si)]='unsupported_relation_adduct';continue
        if not nc:reasons[str(si)]='no_candidates';continue
        mass=float(chem.neutral_mass([row['precursor_mz']],[row['adduct']])[0])
        if not np.isfinite(mass) or mass<=0:reasons[str(si)]='invalid_precursor';continue
        if not precursor_consistent(pool.iloc[pids].mass.to_numpy(),mass):reasons[str(si)]='candidate_precursor_inconsistent';continue
        mz=np.asarray(row['ms2_mzs']);intensity=np.asarray(row['ms2_normalized_intensities'])
        if not np.isfinite(mz).all() or not np.isfinite(intensity).all() or np.any(intensity<0):reasons[str(si)]='invalid_peak_data';continue
        pm[si],sqrt=fpnet.prep_peaks(mz,intensity,row['precursor_mz']);pi[si]=sqrt*sqrt;common[si]=True
    metadata_count=int(common.sum());graphs=[[None]*ns for _ in pids];unique=[];witnesses=[];graph_built=0
    for ci,pid in enumerate(pids):
        if not common.any():break
        try:
            fs,bonds=enumerate_fragments(pool.iloc[pid].smiles,chem,frag)
            cached=masses[offset[pid]:offset[pid+1]]
            if not np.array_equal(unique_masses(fs,masses.dtype),cached):raise Refusal('provenance_mass_parity_failed')
            prepared=Prepared(fs,bonds,frag);unique.append(len(cached))
        except Refusal as e:
            for si in np.flatnonzero(common):reasons[str(si)]=str(e);witnesses.append(dict(spectrum=int(si),pid=int(pid),reason=str(e)))
            common[:]=False;break
        for si in np.flatnonzero(common):
            try:
                graph,_=build_indexed(prepared,pm[si],pi[si],rows[si]['adduct'],chem,frag,source_id=f'f2:{group["key"]}:{rows[si]["row_id"]}:{pid}')
                graph_built+=1
                actual=np.zeros(len(pm[si]),bool)
                for n in graph.nodes:actual[n.peak]=True
                official=np.zeros(len(pm[si]),bool)
                for delta in frag.ion_deltas(rows[si]['adduct']):official|=frag.explain_peaks(cached,np.asarray(pm[si],float),np.sqrt(np.asarray(pi[si],float)),delta,2,.01,15.)
                if not np.array_equal(actual,official):raise Refusal('graph_match_parity_failed')
                graphs[ci][si]=graph
            except Refusal as e:
                invalidate_spectrum(graphs,common,si,ci);reasons[str(si)]=str(e);witnesses.append(dict(spectrum=int(si),pid=int(pid),reason=str(e)))
    usable=np.flatnonzero(common);count=len(usable)
    output={method:np.zeros((3,nc,8)) for method in METHODS};output['b1']=np.zeros((nc,4))
    timings={m:0. for m in METHODS};exhaustions={m:0 for m in METHODS};graph_hash=hashlib.sha256();decisions=hashlib.sha256()
    solved=0;certified=0;min_retention=0.;edges=0
    for ci,pid in enumerate(pids):
        for si in usable:
            graph=graphs[ci][si];graph_hash.update(graph.digest.encode());edges+=sum(len(n.parents) for n in graph.nodes);solved+=1
            output['b1'][ci]+=features(graph,(),pm[si],unique[ci],0)[:4]/count
            bare=replace(graph,nodes=tuple(replace(n,parents=()) for n in graph.nodes))
            for ki,k in enumerate(KAPPAS):
                reference=None;best_heuristic=-np.inf
                for method in METHODS:
                    began=time.perf_counter()
                    if method=='milp':
                        result=certify(graph,k)
                        if not result['certified']:raise RuntimeError(f'uncertified F2 MILP: query {qi}, pid {pid}, spectrum {si}, kappa {k}')
                        certified+=1;used=graph
                    else:
                        used=bare if method=='no_edges' else graph
                        result=solve_fast(used,'greedy' if method=='no_edges' else method,k,expected_hash=used.digest)
                        exhaustions[method]+=result['budget_exhausted']
                    timings[method]+=time.perf_counter()-began
                    if method=='greedy':reference=result['score']
                    if method in ('greedy','greedy_swap','voracity'):best_heuristic=max(best_heuristic,result['score'])
                    if method in ('greedy_swap','voracity','milp'):
                        check=best_heuristic if method=='milp' else reference
                        if result['score']<check-1e-8:raise AssertionError(f'retention/certificate failure query={qi} pid={pid} spectrum={si} kappa={k} method={method}: {result["score"]} below {check}')
                    row=features(used,result['assignment'],pm[si],unique[ci],k)
                    output[method][ki,ci]+=row/count
                    decisions.update(json.dumps([ci,int(si),ki,method,result['assignment'],result['score']],separators=(',',':')).encode())
    destination=LOCAL/'queries';destination.mkdir(exist_ok=True,parents=True)
    path=destination/f'{qi:04d}.npz';np.savez_compressed(path,**output)
    report=dict(index=qi,key=group['key'],candidates=nc,source_spectra=ns,metadata_common=metadata_count,
                common_spectra=count,common_indices=usable.tolist(),reasons=reasons,first_failure_witnesses=witnesses,
                graph_builds=graph_built,graphs_scored=solved,edges=edges,oracle_certified=certified,
                graph_sequence_sha256=graph_hash.hexdigest(),decision_sequence_sha256=decisions.hexdigest(),
                features_sha256=sha(path),timings=timings,budget_exhaustions=exhaustions,seconds=time.perf_counter()-start)
    write(destination/f'{qi:04d}.json',report);return report


def main():
    OUT.mkdir(exist_ok=True,parents=True);LOCAL.mkdir(exist_ok=True,parents=True)
    groups,spectra,pool,masses,offset,chem,fpnet,frag,sources=load_opened()
    for name,src in [('fast-parity.json','casmi/f2_fragment_fast.py'),('graph-parity.json','casmi/f2_fragment_graph.py')]:
        receipt=json.loads((OUT/name).read_text());assert receipt['source_sha256']==sha(ROOT/src),'acceleration parity is stale'
    controls=json.loads((OUT/'controls/summary.json').read_text())
    for p,h in controls['sources'].items():assert sha(ROOT/p)==h,'stale F2 controls'
    current=json.loads(json.dumps(frozen(sources)));path=OUT/'feature-freeze.json'
    if path.exists():assert json.loads(path.read_text())==current,'F2 feature freeze changed'
    else:write(path,current)
    rows={k:baseline_rows(v) for k,v in spectra.groupby('official_key',sort=False)}
    tasks=[];records=[]
    for i,g in enumerate(groups):
        r=rows.get(g['key'],[]);assert len(r)==g['spectra']
        p=LOCAL/'queries'/f'{i:04d}.json'
        if p.exists():
            record=json.loads(p.read_text());assert sha(p.with_suffix('.npz'))==record['features_sha256'];records.append(record)
        else:tasks.append((i,g,r))
    with get_context('spawn').Pool(processes=8,initializer=initialize) as workers:
        for r in workers.imap_unordered(calculate,tasks,chunksize=1):
            records.append(r)
            print(f'F2 inputs {len(records)}/1280: query={r["index"]}, common={r["common_spectra"]}/{r["source_spectra"]}, graphs={r["graphs_scored"]}, seconds={r["seconds"]:.1f}',flush=True)
    records.sort(key=lambda r:r['index'])
    write(OUT/'common-spectrum-census.json',dict(queries=len(records),available_queries=sum(r['common_spectra']>0 for r in records),
        metadata_available_queries=sum(r['metadata_common']>0 for r in records),common_spectra=sum(r['common_spectra'] for r in records),
        graphs_scored=sum(r['graphs_scored'] for r in records),oracle_certified=sum(r['oracle_certified'] for r in records),
        queries_returning_baseline=sum(r['common_spectra']==0 for r in records),records=records,
        feature_freeze_sha256=sha(path),holdout_sealed=True))
    print('F2 feature bank complete',flush=True)


if __name__=='__main__':main()
