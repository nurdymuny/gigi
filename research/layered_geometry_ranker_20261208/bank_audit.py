"""Label-blind independent tensor/search census audit; never runs a ranker.

Reads only bank freezes, censuses, tensors and search receipts. Objective replay
is implemented directly from stored coordinates, without producer/search imports.
"""
import os
for variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[variable]='2'
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import time
import numpy as np

HERE=Path(__file__).resolve().parent
DEFAULT=HERE/'local-work/tensor-bank-v2'
AXES=('node','peak','layer','factor','incidence','energy')
FIELDS={
    'node':('node_x','node_h_shift','node_peak','node_layer','selected','selected_known',
            'selection_greedy','selection_voracity','selection_milp','selection_unlinked','selection_known'),
    'peak':('peak_x','peak_layer'),'layer':('layer_x','layer_categorical'),
    'factor':('factor_type','factor_x'),
    'incidence':('incidence_factor','incidence_node','incidence_side','incidence_weight'),
    'energy':('layer_energy_values','layer_energy_index')}
WIDTHS={'node_x':6,'peak_x':3,'layer_x':6,'layer_categorical':3,'factor_x':3}
METHODS=('greedy','voracity','milp')
SCORE_TOL=1e-9


def require(value,message):
    if not value:raise ValueError(message)


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def plain(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    if isinstance(x,dict):return {str(k):plain(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [plain(v) for v in x]
    return x


def describe(values):
    a=np.asarray(values,dtype=float)
    if not len(a):return dict(n=0)
    return dict(n=len(a),minimum=float(a.min()),mean=float(a.mean()),median=float(np.median(a)),
                p95=float(np.quantile(a,.95)),maximum=float(a.max()))


def membership(offsets):return np.repeat(np.arange(len(offsets)-1),np.diff(offsets))


def validate_arrays(arrays,nc,graph_available,assignment_available):
    require(set(arrays)=={axis+'_offsets' for axis in AXES}|{name for fields in FIELDS.values() for name in fields},'Unexpected tensor schema')
    members={};counts={}
    for axis in AXES:
        offset=arrays[axis+'_offsets']
        require(offset.dtype.kind in 'iu' and offset.shape==(nc+1,) and offset[0]==0 and np.all(np.diff(offset)>=0),'Invalid '+axis+' offsets')
        counts[axis]=int(offset[-1]);members[axis]=membership(offset)
        for name in FIELDS[axis]:
            value=arrays[name]
            require(value.shape==((counts[axis],WIDTHS[name]) if name in WIDTHS else (counts[axis],)),'Invalid '+name+' axes')
            require(np.isfinite(value).all(),'Nonfinite '+name)
    links={'node_peak':('node','peak'),'node_layer':('node','layer'),'peak_layer':('peak','layer'),
           'incidence_factor':('incidence','factor'),'incidence_node':('incidence','node'),'layer_energy_index':('energy','layer')}
    for name,(source,target) in links.items():
        index=arrays[name]
        require(index.dtype.kind in 'iu' and np.all(index>=0) and np.all(index<counts[target]),'Invalid '+name+' coordinate')
        require(np.array_equal(members[source],members[target][index]),name+' crosses candidate boundaries')
    require(np.isin(arrays['incidence_side'],[0,1]).all(),'Invalid factor side')
    require(np.isin(arrays['factor_type'],[0,1,2]).all(),'Invalid factor type')
    require(np.all(arrays['incidence_weight']>0) and np.all(arrays['factor_x'][:,0]>=0),'Invalid factor mass')
    require(np.all(arrays['node_x'][:,0]>=0) and np.isin(arrays['node_x'][:,2],[0,1]).all(),'Invalid node weights/root state')
    for name in ('selected','selected_known','selection_known')+tuple('selection_'+m for m in METHODS+('unlinked',)):
        require(arrays[name].dtype==np.bool_,'Nonboolean '+name)
    require(not arrays['selected'].any() and not arrays['selected_known'].any(),'Base tensor leaks assignment channel')
    require(np.all(arrays['selection_known']==assignment_available),'Shared assignment availability mismatch')
    for method in METHODS+('unlinked',):
        require(np.all(~arrays['selection_'+method]|arrays['selection_known']),'Unknown selection marked selected')
    layers=np.diff(arrays['layer_offsets'])
    require(bool(np.all(layers>0)) if graph_available else bool(np.all(layers==0)),'Graph availability disagrees with layers')
    if not graph_available:require(all(n==0 for n in counts.values()),'Unavailable query has graph tensors')
    return members,counts


def objective(arrays,selected,members):
    """Independent default joint objective, reconstructed from the full tensors."""
    nc=len(arrays['node_offsets'])-1
    node=arrays['node_x'];factor=arrays['factor_x'];which=members['node']
    require(selected.dtype==np.bool_ and selected.shape==(len(node),),'Invalid assignment axis')
    peaks=arrays['node_peak'][selected]
    require(len(peaks)==len(np.unique(peaks)),'Assignment violates peak exclusivity')
    layer_count=np.diff(arrays['layer_offsets'])
    unary=node[:,0]*(1.-.5*node[:,1]**2-.5*(1.-node[:,2]))/np.maximum(layer_count[which],1)
    total=np.bincount(which,weights=unary*selected,minlength=nc)
    if len(factor):
        mass=np.bincount(2*arrays['incidence_factor']+arrays['incidence_side'],
            weights=arrays['incidence_weight']*selected[arrays['incidence_node']],minlength=2*len(factor)).reshape((-1,2))
        contribution=factor[:,0]*mass.min(axis=1)
        total+=np.bincount(members['factor'],weights=contribution,minlength=nc)
    return total


def check_search(record,method):
    require(record['method']==method and record['work_limit']==100000,'Search method/budget changed')
    stages=record['stage_work'];limits=record['stage_limits']
    require(set(stages)==set(limits)=={'greedy','single','pair'},'Search stage schema changed')
    require(all(type(v) is int and 0<=v<=100000 for v in stages.values()),'Invalid stage work')
    require(record['work']==sum(stages.values())<=100000 and record['measured_delta_calls']+1==record['work'],'Uncharged or overbudget proposals')
    require(all(stages[k]<=limits[k] for k in stages),'Stage cap exceeded')
    require(record['seed_work']==stages['greedy'],'Seed work not charged')
    require(record['no_oracle_warm_start'] is True and record['dominates_full_budget_greedy_claim'] is False,'Invalid search contract')
    require(record['score']>=record['seed_score']-SCORE_TOL,'Own seed lost')
    require(record['single_quota_exhausted']==bool(limits['single']>0 and stages['single']>=limits['single']),'Singleton exhaustion mismatch')
    require(record['pair_quota_exhausted']==bool(limits['pair']>0 and stages['pair']>=limits['pair']),'Pair exhaustion mismatch')
    require(record['exhausted']==bool(record['seed_exhausted'] or record['single_quota_exhausted'] or record['pair_quota_exhausted']),'Overall exhaustion mismatch')
    if method=='greedy':
        require(limits==dict(greedy=100000,single=0,pair=0),'Greedy budget changed')
        require(abs(record['score']-record['seed_score'])<=SCORE_TOL,'Greedy result differs from its seed')
    else:
        remaining=100000-record['seed_work']
        require(limits==dict(greedy=50000,single=remaining//2,pair=remaining-remaining//2),'Refinement reservation lost')


def self_checks():
    arrays=dict(node_offsets=np.array([0,2,4]),layer_offsets=np.array([0,1,2]),
        node_x=np.array([[.4,0,0,0,0,1],[.6,0,0,0,0,1]]*2),node_peak=np.arange(4),
        factor_x=np.array([[.3,0,0],[.3,0,0]]),incidence_factor=np.array([0,0,1,1]),
        incidence_side=np.array([0,1,0,1]),incidence_node=np.arange(4),incidence_weight=np.ones(4))
    members=dict(node=np.array([0,0,1,1]),factor=np.array([0,1]))
    chosen=np.array([1,1,0,1],bool)
    np.testing.assert_allclose(objective(arrays,chosen,members),[.8,.3],rtol=0,atol=1e-15)
    removed=dict(arrays,factor_x=arrays['factor_x']*0)
    require(not np.allclose(objective(removed,chosen,members),[.8,.3]),'Relation-removal audit control cannot fire')
    invalid=dict(arrays,node_peak=np.array([0,0,2,3]))
    try:objective(invalid,chosen,members)
    except ValueError:pass
    else:raise AssertionError('Exclusivity audit control did not refuse')
    return dict(planted_objective_exact=True,relation_removal_changes_score=True,duplicate_peak_refused=True)


def run(directory,wait=False):
    directory=Path(directory);census_path=directory/'census.json';began=time.perf_counter()
    while not census_path.exists():
        require(wait,'Complete census.json is not available; no partial-bank result is reported')
        time.sleep(5)
    census=read(census_path);frozen=read(directory/'freeze.json');freeze_hash=sha(directory/'freeze.json')
    require(census['freeze_sha256']==freeze_hash and census['holdout_sealed'] is True,'Census freeze/seal changed')
    require(census['queries']==len(census['records'])==len(frozen['query_keys'])==1280,'Incomplete bank')
    require(sum(frozen['candidate_counts'])==165444 and frozen['work_limit']==100000,'Candidate universe or search budget changed')
    for name,digest in frozen['source'].items():require(sha(HERE/name)==digest,'Producer source changed: '+name)
    checks=self_checks();total=Counter();factor_counts=Counter();method_counts={m:Counter() for m in ('greedy','voracity')}
    scores={m:[] for m in METHODS};deltas=[];query_records=[];bindings={};examples=[];max_score_error=0.
    for qi,record in enumerate(census['records']):
        require(record['index']==qi and record['key']==frozen['query_keys'][qi] and record['candidates']==frozen['candidate_counts'][qi],'Query axes differ')
        path=directory/'queries'/f'{qi:04d}.npz';receipt=path.with_suffix('.json');search_path=path.with_suffix('.search.json.gz')
        require(read(receipt)==record and record['freeze_sha256']==freeze_hash,'Receipt differs from frozen census')
        require(sha(path)==record['tensor_sha256'] and path.stat().st_size==record['bytes'],'Tensor bytes differ from census')
        with np.load(path,allow_pickle=False) as raw:arrays={name:raw[name] for name in raw.files}
        nc=record['candidates'];graph=record['graph_available'];known=record['assignment_available']
        require(type(graph) is bool and type(known) is bool and (not known or graph),'Invalid availability state')
        members,counts=validate_arrays(arrays,nc,graph,known)
        for axis,name in (('node','nodes'),('peak','peaks'),('layer','layers'),('factor','factors'),('incidence','incidences')):
            require(counts[axis]==record['counts'].get(name,0),'Stored '+name+' count differs from tensors')
            total[name]+=counts[axis]
        total['energy_values']+=counts['energy'];total['candidate_entries']+=nc;total['queries']+=1
        total['graph_available_queries']+=int(graph);total['assignment_available_queries']+=int(known)
        total['graph_available_candidates']+=nc*graph;total['assignment_available_candidates']+=nc*known
        total['candidates_with_nodes']+=int(np.count_nonzero(np.diff(arrays['node_offsets'])))
        total['candidates_with_factors']+=int(np.count_nonzero(np.diff(arrays['factor_offsets'])))
        total['tensor_bytes']+=record['bytes']
        for kind,name in enumerate(('within_parent','identity','energy')):factor_counts[name]+=int(np.sum(arrays['factor_type']==kind))
        with gzip.open(search_path,'rt',encoding='utf-8') as stream:search=json.load(stream)
        require([r['candidate_index'] for r in search]==(list(range(nc)) if known else []),'Search coverage does not match query-shared assignment mask')
        bindings[str(qi)]=dict(tensor_sha256=record['tensor_sha256'],receipt_sha256=sha(receipt),search_sha256=sha(search_path))
        qcounts=Counter();local={m:objective(arrays,arrays['selection_'+m],members) for m in METHODS}
        seed=np.zeros(counts['node'],bool)
        for r in search:
            ci=r['candidate_index'];a,b=arrays['node_offsets'][ci:ci+2]
            ids=np.asarray(r['voracity']['seed_assignment'],int)
            require(np.all(ids>=0) and np.all(ids<b-a) and len(ids)==len(np.unique(ids)),'Invalid budgeted seed assignment')
            seed[a+ids]=True
        seed_score=objective(arrays,seed,members)
        for r in search:
            ci=r['candidate_index']
            for method in ('greedy','voracity'):
                sr=r[method];check_search(sr,method)
                error=abs(local[method][ci]-sr['score']);max_score_error=max(max_score_error,error)
                require(error<=SCORE_TOL,'Search score disagrees with independent tensor replay')
                for stage,work in sr['stage_work'].items():method_counts[method][stage+'_work']+=work
                for name in ('work','factor_visits','accepted_single_moves','accepted_pair_moves','seed_exhausted','single_quota_exhausted','pair_quota_exhausted','exhausted'):
                    method_counts[method][name]+=sr[name]
                method_counts[method]['candidates']+=1
                method_counts[method]['used_pair_stage']+=int(sr['stage_work']['pair']>0)
                method_counts[method]['used_single_stage']+=int(sr['stage_work']['single']>0)
                method_counts[method]['own_seed_improved']+=int(sr['score']>sr['seed_score']+SCORE_TOL)
                method_counts[method]['total_cap_reached']+=int(sr['work']==100000)
                qcounts[method+'_work']+=sr['work'];qcounts[method+'_exhausted']+=sr['exhausted']
                scores[method].append(local[method][ci])
            require(abs(seed_score[ci]-r['voracity']['seed_score'])<=SCORE_TOL,'Budgeted seed objective failed tensor replay')
            error=abs(local['milp'][ci]-r['milp_score']);max_score_error=max(max_score_error,error)
            require(error<=SCORE_TOL,'MILP comparator score failed tensor replay')
            require(max(local['greedy'][ci],local['voracity'][ci])<=local['milp'][ci]+1e-8,'Heuristic exceeded stored certified MILP comparator')
            scores['milp'].append(local['milp'][ci]);delta=local['voracity'][ci]-local['greedy'][ci];deltas.append(delta)
            if abs(delta)>SCORE_TOL:
                examples.append(dict(query_index=qi,candidate_index=ci,greedy=float(local['greedy'][ci]),voracity=float(local['voracity'][ci]),
                    milp=float(local['milp'][ci]),delta=float(delta),voracity_pair_work=r['voracity']['stage_work']['pair'],
                    voracity_accepted_pairs=r['voracity']['accepted_pair_moves']))
            qcounts['v_better']+=int(delta>SCORE_TOL);qcounts['v_worse']+=int(delta< -SCORE_TOL);qcounts['v_tied']+=int(abs(delta)<=SCORE_TOL)
        for method in ('greedy','voracity'):
            for suffix in ('work','exhausted'):require(qcounts[method+'_'+suffix]==record['counts'].get(method+'_'+suffix,0),'Search totals differ from census')
        diff=arrays['selection_greedy']!=arrays['selection_voracity'];changed=np.bincount(members['node'],weights=diff,minlength=nc)>0
        qcounts['gv_assignment_different_candidates']=int(changed.sum());qcounts['gv_selected_node_differences']=int(diff.sum())
        query_records.append(dict(index=qi,candidates=nc,graph_available=graph,assignment_available=known,counts=counts,search=dict(qcounts)))
        if (qi+1)%100==0:print(f'Bank audit verified {qi+1}/1280 queries',flush=True)
    values={m:np.asarray(x) for m,x in scores.items()};deltas=np.asarray(deltas)
    gaps={m:values['milp']-values[m] for m in ('greedy','voracity')}
    result=dict(schema=1,census_sha256=sha(census_path),freeze_sha256=freeze_hash,audit_source_sha256=sha(__file__),
        no_labels_read=True,no_ranking_fit=True,fresh_holdout_sealed=True,controls=checks,totals=dict(total),factor_types=dict(factor_counts),
        method_counts={m:dict(v) for m,v in method_counts.items()},max_independent_score_replay_error=max_score_error,
        score_tolerance=SCORE_TOL,objective_summary={m:describe(v) for m,v in values.items()},
        voracity_minus_greedy=dict(distribution=describe(deltas),better=int(np.sum(deltas>SCORE_TOL)),worse=int(np.sum(deltas< -SCORE_TOL)),
            tied=int(np.sum(np.abs(deltas)<=SCORE_TOL)),changed_assignment_candidates=sum(q['search']['gv_assignment_different_candidates'] for q in query_records),
            changed_score_queries=sum(q['search'].get('v_better',0)+q['search'].get('v_worse',0)>0 for q in query_records)),
        gaps_to_stored_milp={m:dict(distribution=describe(v),within_tolerance=int(np.sum(np.abs(v)<=SCORE_TOL))) for m,v in gaps.items()},
        largest_gains=sorted(examples,key=lambda r:r['delta'],reverse=True)[:10],largest_losses=sorted(examples,key=lambda r:r['delta'])[:10],
        query_records=query_records,artifact_bindings=bindings,seconds=time.perf_counter()-began,
        disclosures=['Search receipts were not hashed in producer census; this audit pins observed search bytes and reconciles objectives/counters with bound tensors/census.',
            'MILP comparator replays stored certified assignments; no new MILP solve is claimed.',
            'Better assignment objective does not establish better molecule ranking.',
            'Voracity retains its half-budget seed; no dominance over separate full-budget greedy is promised.'])
    (HERE/'bank-audit.json').write_text(json.dumps(plain(result),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    v=result['voracity_minus_greedy'];g=method_counts['greedy'];r=method_counts['voracity']
    report=f'''# Independent label-blind tensor bank audit

The final bank contains {total['candidate_entries']:,} candidate graphs across {total['queries']:,} opened development queries.
No labels were read and no neural model or molecular ranking was fitted by this audit.

| Tensor item | Count |
| --- | ---: |
| Explanation nodes | {total['nodes']:,} |
| Peaks, including unmatched peaks | {total['peaks']:,} |
| Spectrum layers | {total['layers']:,} |
| Relation factors | {total['factors']:,} |
| Factor incidences | {total['incidences']:,} |
| Recorded energy values | {total['energy_values']:,} |

Graphs are available for {total['graph_available_queries']:,} queries / {total['graph_available_candidates']:,} candidates.
Assignment evidence is available for {total['assignment_available_queries']:,} queries / {total['assignment_available_candidates']:,} candidates.
Unknown assignments remain explicitly unknown, with the same mask for all methods.

Every query receipt equals its frozen census entry, every tensor SHA matches the census,
all packed axes and cross-candidate boundaries are checked, and every selected assignment
obeys peak exclusivity. Final G/V/M and Voracity seed scores are independently reconstructed
from node weights, mismatch penalties, layer normalization and sparse min-factor relations.
The largest score replay discrepancy is {max_score_error:.3g}.

## Search movement under equal total proposal caps

Both methods use a 100,000 objective-proposal cap. All observed calls are charged, including
the initial empty assignment. Voracity's singleton and pair reserves are checked per candidate.
V improves its own budgeted seed on {r['own_seed_improved']:,} candidates.

Compared with separate full-budget G, V improves the objective on **{v['better']:,}** candidates,
worsens it on **{v['worse']:,}**, and ties on **{v['tied']:,}** at tolerance 1e-9.
The mean V-minus-G objective difference is {float(deltas.mean()) if len(deltas) else 0:.9g}.
Selected assignments differ on {v['changed_assignment_candidates']:,} candidates; objective scores
change in {v['changed_score_queries']:,} queries. This establishes search movement, not ranking superiority.

G uses {g['work']:,} proposals total. V uses {r['work']:,}, including {r['single_work']:,}
singleton and {r['pair_work']:,} pair proposals, accepting {r['accepted_single_moves']:,} singleton
and {r['accepted_pair_moves']:,} pair moves. V reaches a singleton quota on {r['single_quota_exhausted']:,}
candidates and a pair quota on {r['pair_quota_exhausted']:,}; its seed hits its cap on {r['seed_exhausted']:,}.
The stored MILP comparator is matched to 1e-9 by G on {result['gaps_to_stored_milp']['greedy']['within_tolerance']:,}
candidates and V on {result['gaps_to_stored_milp']['voracity']['within_tolerance']:,}.

## Evidence limits

The producer census did not contain hashes for `.search.json.gz` receipts. This audit
binds their observed bytes in `bank-audit.json`, verifies their objective values independently,
and reconciles aggregate work/exhaustion with the already bound census. It does not claim
the detailed historical counters were originally prebound. MILP assignments are replayed;
no new optimization certificate is created here. Stronger assignment scores can still fail
to improve molecule identification, which the separate ranking experiment must measure.

Run `python -B bank_audit.py` from this directory after the complete census exists.
Use `--wait` to wait for census completion. Existing producer files are never modified.
'''
    (HERE/'bank-audit.md').write_text(report,encoding='utf-8')
    print(json.dumps(plain({k:result[k] for k in ('totals','method_counts','voracity_minus_greedy','gaps_to_stored_milp','max_independent_score_replay_error')}),indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--directory',type=Path,default=DEFAULT);parser.add_argument('--wait',action='store_true')
    args=parser.parse_args();run(args.directory,args.wait)
