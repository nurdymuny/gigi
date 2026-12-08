"""First gates only: label-blind, full-size-eligible F1 graph/oracle audit.

No ranking labels, MRR, training, fresh measurements or Kaggle submission.
"""
import os
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import argparse,hashlib,heapq,json,math,sys,time
from collections import Counter
from dataclasses import asdict
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.build_fragment_inputs import load_opened,write,OUT,LOCAL,sha,RESERVATION
from casmi.fragment_graph import enumerate_fragments,unique_masses,build_graph,Refusal,baseline_rows
from casmi.fragment_score import Problem
from casmi.fragment_search import solve
from casmi.fragment_oracle import certify,enumerate_exact


def freeze():
    paths=list((ROOT/'casmi').glob('fragment_*.py'))+[ROOT/'tests/test_fragments.py',
            ROOT/'scripts/run_fragment_study.py',ROOT/'scripts/build_fragment_inputs.py',ROOT/'scripts/check_fragment_controls.py',
            ROOT/'scripts/audit_fragment_study.py']
    import platform,scipy,rdkit
    from scipy.optimize._highspy import _core as highs
    value=dict(sources={str(p.relative_to(ROOT)):sha(p) for p in paths},
               inputs=sha(OUT/'input-manifest.json'),census=sha(OUT/'f1-census.json'),reservation=RESERVATION,
               environment=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                                rdkit=rdkit.__version__,highs='.'.join(str(getattr(highs,'HIGHS_VERSION_'+part)) for part in ('MAJOR','MINOR','PATCH')),oracle_threads=1),
               config=dict(kappas=[.25,.5,1.],lambda_m=.5,graph_sample=200,work_limit=100000,
                           oracle_seconds=60,oracle_nodes=100000,seed=2026120701))
    path=OUT/'implementation-freeze.json'
    if path.exists() and json.loads(path.read_text())!=value:raise ValueError('implementation freeze changed')
    write(path,value);return value


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--prepare-only',action='store_true');args=parser.parse_args()
    start=time.perf_counter();groups,spectra,pool,masses,offset,chem,fpnet,frag,sources=load_opened()
    metadata={k:baseline_rows(v) for k,v in spectra.groupby('official_key',sort=False)}
    if any(len(metadata.get(g['key'],[]))!=g['spectra'] for g in groups):raise ValueError('baseline spectrum selection mismatch')
    # Keep first 10,000 hash-ordered proposals, enough to select 200 eligible
    # graphs without sorting/storing the million-item population. If exhausted,
    # report insufficient census; never select by an objective or a label.
    def population():
        for qi,g in enumerate(groups):
            for ri,row in enumerate(metadata.get(g['key'],[])):
                for pid in g['pids']:
                    key=f"2026120701|{g['key']}|{row['row_id']}|{pid}"
                    yield hashlib.sha256(key.encode()).hexdigest(),qi,ri,pid
    proposals=heapq.nsmallest(10000,population());graphdir=LOCAL/'graphs';graphdir.mkdir(exist_ok=True,parents=True)
    selected=[];refusals=Counter();attempts=0;weights=[];inventory={};prepared={}
    for key,qi,ri,pid in proposals:
        attempts+=1;row=metadata[groups[qi]['key']][ri]
        try:
            if row['adduct'] not in ('[M+H]+','[M-H]-'):raise Refusal('unsupported_relation_adduct')
            observed=float(chem.neutral_mass([row['precursor_mz']],[row['adduct']])[0])
            if not np.isfinite(observed) or observed<=0:raise Refusal('invalid_precursor')
            if abs(float(pool.iloc[pid].mass)-observed)/observed*1e6>10:raise Refusal('candidate_precursor_inconsistent')
            rawmz=np.asarray(row['ms2_mzs']);rawi=np.asarray(row['ms2_normalized_intensities'])
            if not np.isfinite(rawmz).all() or not np.isfinite(rawi).all() or np.any(rawi<0):raise Refusal('invalid_peak_data')
            if pid not in inventory:inventory[pid]=enumerate_fragments(pool.iloc[pid].smiles,chem,frag)
            fs,bonds=inventory[pid];cached=masses[offset[pid]:offset[pid+1]]
            if not np.array_equal(unique_masses(fs,masses.dtype),cached):raise Refusal('provenance_mass_parity_failed')
            if (qi,ri) not in prepared:prepared[qi,ri]=fpnet.prep_peaks(rawmz,rawi,row['precursor_mz'])
            pm,pi=prepared[qi,ri]
            graph,records=build_graph(fs,bonds,pm,pi*pi,row['adduct'],chem,frag,source_id=key)
            actual=np.zeros(len(pm),bool)
            for n in graph.nodes:actual[n.peak]=True
            official=np.zeros(len(pm),bool)
            for delta in frag.ion_deltas(row['adduct']):official|=frag.explain_peaks(cached,np.asarray(pm,float),np.sqrt(np.asarray(pi*pi,float)),delta,2,.01,15.)
            if not np.array_equal(actual,official):raise Refusal('provenance_graph_match_parity_failed')
            zero=solve(graph,'greedy',0,0)['score'];expected=float(sum(w for w,ok in zip(graph.weights,official) if ok))
            if abs(zero-expected)>1e-8:raise Refusal('zero_penalty_coverage_failed')
            write(graphdir/(key+'.json'),asdict(graph))
            selected.append(dict(key=key,query=qi,spectrum=int(row['row_id']),pid=int(pid),
                                 peaks=len(graph.weights),nodes=len(graph.nodes),edges=sum(len(n.parents) for n in graph.nodes),
                                 graph_sha256=graph.digest,provenance_mass_parity=True,match_mask_parity=True,
                                 zero_penalty_coverage_error=abs(zero-expected)))
            weights.extend(graph.weights)
        except Refusal as e:refusals[str(e)]+=1
        if len(selected)==200:break
    census=dict(selected=selected,attempts=attempts,refusals=dict(refusals),eligible_selected=len(selected),
                sample_rule='first 200 eligible graphs in SHA256 order; at most first 10000 population proposals inspected',
                weight_quantiles=np.quantile(weights,[0,.25,.5,.75,.95,1]).tolist() if weights else [],
                common_query_aggregation='not evaluated; individual graph audit only',
                fresh_measurements_loaded=False)
    write(OUT/'f1-census.json',census);print(f"graph census: {len(selected)} selected / {attempts} attempted; {dict(refusals)}",flush=True)
    if args.prepare_only:return
    parity=json.loads((OUT/'f0-parity.json').read_text())
    if not parity['baseline_parity_passed']:raise ValueError('F0 parity has not passed; no F1 scores')
    control=json.loads((OUT/'controls/summary.json').read_text())
    for p,digest in control['sources_sha256'].items():
        if sha(ROOT/p)!=digest:raise ValueError('mutation controls stale')
    frozen=freeze();from casmi.fragment_score import Graph,Node
    results=[];resultdir=OUT/'f1-graphs';resultdir.mkdir(exist_ok=True)
    for index,item in enumerate(selected):
        path=resultdir/(item['key']+'.json')
        if path.exists():results.append(json.loads(path.read_text()));continue
        saved=json.loads((graphdir/(item['key']+'.json')).read_text())
        graph=Graph(tuple(saved['weights']),tuple(Node(n['id'],n['peak'],n['rho'],n['root'],tuple(n['parents'])) for n in saved['nodes']),saved['provenance'])
        if graph.digest!=item['graph_sha256']:raise ValueError('cached graph changed')
        report=dict(**item,runs=[])
        for kappa in (.25,.5,1.):
            runs={}
            for method in ('greedy','greedy_swap','voracity'):
                began=time.perf_counter();runs[method]=solve(graph,method,kappa,expected_hash=item['graph_sha256']);runs[method]['seconds']=time.perf_counter()-began
            if runs['voracity']['score']+1e-9<runs['greedy']['score']:raise AssertionError('greedy retention failed')
            began=time.perf_counter();oracle=certify(graph,kappa);oracle['seconds']=time.perf_counter()-began
            alternatives=Counter(n.peak for n in graph.nodes);count=math.prod(v+1 for v in alternatives.values())
            if len(graph.weights)<=10 and len(graph.nodes)<=24 and count<=1000000:
                exact=enumerate_exact(graph,kappa);oracle['enumeration']=exact
                if oracle['certified'] and abs(exact['score']-oracle['score'])>1e-8:raise AssertionError('MILP enumeration disagreement')
            for run in runs.values():
                if oracle['certified'] and run['score']>oracle['score']+1e-8:raise AssertionError('heuristic exceeds certified optimum')
            report['runs'].append(dict(kappa=kappa,methods=runs,oracle=oracle))
        write(path,report);results.append(report)
        print(f'F1 complete {index+1}/{len(selected)}; nodes={len(graph.nodes)}',flush=True)
    gaps=set();closed=set();certified=0;exhausted=Counter()
    for r in results:
        for run in r['runs']:
            methods=run['methods'];o=run['oracle']
            for method,m in methods.items():exhausted[method]+=int(m['budget_exhausted'])
            if not o['certified']:continue
            certified+=1
            if o['score']-methods['greedy']['score']>1e-6:
                gaps.add(r['key'])
                if methods['voracity']['score']-methods['greedy']['score']>1e-6:closed.add(r['key'])
    summary=dict(stage='F1',graphs=len(results),parameter_runs=sum(len(r['runs']) for r in results),certified=certified,
                 distinct_greedy_gap_graphs=len(gaps),distinct_voracity_closes_gap_graphs=len(closed),
                 search_opportunity_passed=len(gaps)>=10 and len(closed)>=5,budget_exhaustions=dict(exhausted),
                 seconds=time.perf_counter()-start,holdout_sealed=True,ranking_run=False,
                 implementation_freeze_sha256=sha(OUT/'implementation-freeze.json'))
    write(OUT/'f1-summary.json',summary);print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':main()
