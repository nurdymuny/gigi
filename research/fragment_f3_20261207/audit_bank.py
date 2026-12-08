"""Independent read-only audit of the completed F3 retained spectrum bank."""
import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
import hashlib,json,gzip,sys
from dataclasses import replace
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
WORK=Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26'
sys.path.insert(0,str(WORK));sys.path.insert(0,str(HERE))
import numpy as np
from casmi.fragment_score import Graph,Node,Problem
from casmi.f2_fragment_rank import features as original_features

METHODS=('greedy','voracity','milp','no_edges')


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def independent_summary(rows,energy,strata):
    """Use explicit stratum-intercept least squares as a separate slope check."""
    n=len(rows)
    if not n:return np.zeros(38),dict(known=0,used=0,used_unknown=0)
    known=np.isfinite(energy)&(energy>=0);groups={}
    for i,key in enumerate(map(tuple,strata)):
        if known[i]:groups.setdefault(key,[]).append(i)
    groups={key:indices for key,indices in groups.items()
            if len(indices)>=2 and np.ptp(energy[indices])>0}
    used=[i for indices in groups.values() for i in indices]
    slopes=np.zeros(12)
    if used:
        # Center only the actual energy column. Dummies fit separate stratum
        # intercepts while the common coefficient is the prescribed pooled slope.
        design=np.zeros((len(used),len(groups)+1));target=np.empty((len(used),12));at=0
        for column,indices in enumerate(groups.values()):
            count=len(indices);design[at:at+count,column]=1.
            design[at:at+count,-1]=energy[indices]-energy[indices].mean()
            target[at:at+count]=rows[indices];at+=count
        coefficients,_,rank,_=np.linalg.lstsq(design,target,rcond=None)
        if rank!=design.shape[1]:raise AssertionError('independent energy design lost rank')
        slopes=coefficients[-1]
    mean=rows.mean(axis=0);sd=np.sqrt(np.mean((rows-mean)**2,axis=0))
    unknown=sum(any(not field for field in key)*len(indices) for key,indices in groups.items())
    return np.r_[mean,sd,slopes,float(known.mean()),len(used)/n],dict(known=int(known.sum()),used=len(used),used_unknown=unknown)


def audit_trace(path,arrays,details=None):
    """First stored graph of a preselected query: same graph, all four methods."""
    with gzip.open(path,'rt',encoding='utf-8') as stream:
        header=json.loads(next(stream));record=json.loads(next(stream))
    payload=record['graph']
    graph=Graph(tuple(payload['weights']),tuple(Node(n['id'],n['peak'],n['rho'],n['root'],tuple(n['parents'])) for n in payload['nodes']),payload['provenance'])
    if graph.digest!=record['graph_sha256']:raise AssertionError('stored graph bytes fail digest replay')
    if details is not None:
        details['sample_graphs_with_parent_edges']+=int(any(node.parents for node in graph.nodes))
        details['sample_graph_parent_edges']+=sum(len(node.parents) for node in graph.nodes)
    ci=record['candidate_index'];si=record['source_index'];sj=header['source_indices'].index(si)
    # The pinned public fpnet.prep_peaks returns float32 m/z (fpnet.py:40).
    # JSON retains its numeric values but not ndarray dtype; reconstruct that
    # contract before the original ppm calculation to avoid changing rounding.
    mz=np.asarray(header['spectra'][sj]['mz'],dtype=np.float32)
    checked=0
    for method in METHODS:
        current=replace(graph,nodes=tuple(replace(n,parents=()) for n in graph.nodes)) if method=='no_edges' else graph
        result=record['results'][method];problem=Problem(current,.5)
        if abs(problem.score(result['assignment'])-result['score'])>1e-10:raise AssertionError('saved assignment ledger mismatch')
        if method!='milp' and result['work_limit']!=100000:raise AssertionError('unequal search allowance')
        if method!='milp' and result['graph_sha256']!=current.digest:raise AssertionError('method used a different graph')
        if method=='milp' and not result['certified']:raise AssertionError('missing saved strict oracle certificate')
        # Original F2 unique count is recovered exactly from its log feature.
        stored=arrays[method+'_per_spectrum'][ci,sj]
        unique_count=int(round(np.expm1(stored[1])))
        expected=original_features(current,result['assignment'],mz,unique_count,.5)
        np.testing.assert_allclose(stored[:8],expected,rtol=1e-12,atol=1e-12)
        # Independently build reachability by shortest-path relaxation.
        selected=set(result['assignment']);lookup={n.id:n for n in current.nodes}
        if details is not None:details['sample_selected_parent_links']+=sum(len(selected.intersection(lookup[key].parents)) for key in selected)
        depths={key:0 for key in selected if lookup[key].root}
        for _ in range(len(selected)):
            change=False
            for key in sorted(selected):
                if lookup[key].root:continue
                possible=[depths[p]+1 for p in lookup[key].parents if p in selected and p in depths]
                if possible and (key not in depths or min(possible)<depths[key]):depths[key]=min(possible);change=True
            if not change:break
        roots=sum(current.weights[lookup[key].peak] for key in sorted(selected) if lookup[key].root)
        support=sum(current.weights[lookup[key].peak] for key in sorted(selected) if not lookup[key].root and selected.intersection(lookup[key].parents))
        reach=sum(current.weights[lookup[key].peak] for key in sorted(selected) if not lookup[key].root and key in depths)
        depth=sum(current.weights[lookup[key].peak]*depths[key] for key in sorted(selected) if key in depths)
        np.testing.assert_allclose(stored[8:],[roots,support,reach,depth],rtol=1e-12,atol=1e-12)
        checked+=1
    return checked


def main():
    census=json.loads((HERE/'full-census.json').read_text());freeze=json.loads((HERE/'full-feature-freeze.json').read_text())
    oldfreeze=json.loads((WORK/'evidence/fragment-f2/feature-freeze.json').read_text())
    if freeze['inputs']!=oldfreeze['inputs']:raise AssertionError('opened data changed from F2')
    for name,digest in freeze['inputs'].items():
        source=Path(name) if Path(name).is_absolute() else WORK/name
        if sha(source)!=digest:raise AssertionError('original input bytes changed during replay: '+name)
    for name,digest in oldfreeze['sources'].items():
        if sha(WORK/name)!=digest:raise AssertionError('original F2 source changed during replay: '+name)
    if census['queries']!=1280 or census['available_queries']!=940 or census['common_spectra']!=3951:raise AssertionError('common cohort changed')
    if census['graphs_scored']!=451872 or census['oracle_certified']!=451872:raise AssertionError('incomplete common graph oracle census')
    freeze_sha=sha(HERE/'full-feature-freeze.json')
    if census['feature_freeze_sha256']!=freeze_sha:raise AssertionError('census freeze mismatch')
    for name,digest in freeze['source_files'].items():
        if sha(HERE/name)!=digest:raise AssertionError('frozen F3 source changed: '+name)
    reservation=WORK/'evidence/bit-holdout/reservation.csv'
    if sha(reservation)!=freeze['reservation_sha256']:raise AssertionError('holdout reservation changed')
    eligible=[r['index'] for r in census['records'] if r['common_spectra']]
    chosen=[eligible[int(i)] for i in np.linspace(0,len(eligible)-1,32)]
    if len(set(chosen))!=32:raise AssertionError('trace audit sample must be non-vacuous and distinct')
    sample_checks=0;vectors=0;known=used=used_unknown=energy_queries=0;bytes_=0
    sample_details=dict(sample_graphs_with_parent_edges=0,sample_graph_parent_edges=0,sample_selected_parent_links=0)
    stratum_known=np.zeros(4,int);unknown_energy_queries=0;fully_known_energy_queries=0
    times={m:0. for m in METHODS};exhaust={m:0 for m in METHODS};max_error=0.
    for qi,record in enumerate(census['records']):
        if record['index']!=qi or record['feature_freeze_sha256']!=freeze_sha:raise AssertionError('record alignment/freeze mismatch')
        root=HERE/'cache/full/queries';path=root/f'{qi:04d}.npz';trace=root/f'{qi:04d}.jsonl.gz'
        if sha(path)!=record['features_sha256'] or sha(trace)!=record['trace_sha256']:raise AssertionError('retained data bytes changed')
        bytes_+=trace.stat().st_size
        for m in METHODS:times[m]+=record['timings'][m];exhaust[m]+=record['budget_exhaustions'][m]
        with np.load(path) as arrays, np.load(CACHE/'fragment-f2-v2/queries'/f'{qi:04d}.npz') as old:
            stratum_known+=np.sum(arrays['strata']!='',axis=0)
            for method in METHODS:
                raw=arrays[method+'_per_spectrum'];rich=arrays[method]
                np.testing.assert_allclose(arrays[method+'_mean'],old[method][1],rtol=1e-11,atol=1e-11)
                np.testing.assert_allclose(rich[:,:8],old[method][1],rtol=1e-11,atol=1e-11)
                for ci in range(len(rich)):
                    reproduced,stats=independent_summary(raw[ci],arrays['energies'],arrays['strata'])
                    np.testing.assert_allclose(rich[ci],reproduced,rtol=1e-10,atol=1e-10)
                    max_error=max(max_error,float(np.max(np.abs(rich[ci]-reproduced))));vectors+=1
                    if ci==0 and method=='greedy':
                        known+=stats['known'];used+=stats['used'];used_unknown+=stats['used_unknown'];energy_queries+=int(stats['used']>0)
                        unknown_energy_queries+=int(stats['used_unknown']>0)
                        fully_known_energy_queries+=int(stats['used']>0 and stats['used_unknown']==0)
            if qi in chosen:sample_checks+=audit_trace(trace,arrays,sample_details)
    if not sample_details['sample_selected_parent_links']:raise AssertionError('sampled topology audit is vacuous')
    report=dict(queries=1280,common_queries=940,baseline_fallbacks=340,common_spectra=3951,
                graphs_scored=451872,oracle_certified=451872,all_files_rehashed=True,
                independently_recomputed_rich_vectors=vectors,max_independent_reconstruction_error=max_error,
                sampled_trace_queries=chosen,sampled_assignment_ledgers=sample_checks,
                **sample_details,
                trace_sample_rule='32 equally spaced usable-query source-order positions; first graph in each; no label/outcome selection',
                trace_mz_dtype='float32, restored after JSON parsing to match pinned fpnet.prep_peaks return type',
                preprocessing_source='casmi26-v3-models/code/casmi/fpnet.py:40',
                preprocessing_source_sha256=sha(CACHE/'baseline/assets/casmi26-v3-models/code/casmi/fpnet.py'),
                energy_known_spectra=known,energy_slope_used_spectra=used,
                energy_slope_used_spectra_with_unknown_stratum_fields=used_unknown,
                energy_slope_eligible_queries=energy_queries,
                energy_slope_queries_using_any_unknown_stratum=unknown_energy_queries,
                energy_slope_queries_using_only_fully_known_strata=fully_known_energy_queries,
                stratum_known_spectra=dict(zip(('adduct','ionization_mode','instrument_type','ingest_lib'),stratum_known.tolist())),
                trace_bytes=bytes_,timings=times,budget_exhaustions=exhaust,
                holdout_sealed=True,reservation_sha256=sha(reservation),source_script_sha256=sha(Path(__file__)),
                feature_freeze_sha256=freeze_sha,census_sha256=sha(HERE/'full-census.json'),
                no_ranking_fit=True)
    (HERE/'bank-audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':main()
