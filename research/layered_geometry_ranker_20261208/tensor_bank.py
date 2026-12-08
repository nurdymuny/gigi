"""Structure-preserving tensor packing; opened-only, label-blind construction.

Every supplied peak, alternative, factor and energy value survives. The old
objective is reused only to define identical discrete assignments for G/V/M;
the learned model receives the tensors, never this objective as an input.
"""
import os
for variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[variable]='1'
from pathlib import Path
import argparse
import collections
import gzip
import hashlib
import importlib.util
import json
import sys
import time
from functools import lru_cache
import numpy as np

HERE=Path(__file__).resolve().parent
G=HERE.parents[1];AUDIT=G/'research/casmi_pipeline_audit_20261208'
OLD=G/'research/layered_joint_ranking_20261207';F3=G/'research/fragment_f3_20261207'
DEST=HERE/'local-work/tensor-bank-v2'
METHODS=('greedy','voracity','milp','unlinked')
UNKNOWN={'','unknown','<unknown>','none','null','nan','na','n/a','<na>','unspecified','not available'}
WIDTHS={'node_x':6,'peak_x':3,'layer_x':6,'layer_categorical':3,'factor_x':3}
FAMILY={'node_x':'node','node_h_shift':'node','node_peak':'node','node_layer':'node','selected':'node','selected_known':'node',
        'peak_x':'peak','peak_layer':'peak','layer_x':'layer','layer_categorical':'layer',
        'factor_type':'factor','factor_x':'factor','incidence_factor':'incidence','incidence_node':'incidence',
        'incidence_side':'incidence','incidence_weight':'incidence','layer_energy_values':'energy','layer_energy_index':'energy'}
INDEX_TARGET={'node_peak':'peak','node_layer':'layer','peak_layer':'layer','incidence_factor':'factor',
              'incidence_node':'node','layer_energy_index':'layer'}
AXES=('node','peak','layer','factor','incidence','energy')


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def require(condition,message):
    if not condition:raise ValueError(message)
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
    sys.modules[name]=value;spec.loader.exec_module(value);return value


JOINT=module('geometry_rank_joint_reference',OLD/'joint.py')
require(sha(OLD/'joint.py')=='0b54ac67c5cafd86aa9c44054658fe9fdc8a01a027d3cdc92f373eb3296dbeb4','Audited graph objective changed')


def canonical_stratum(stratum):
    require(len(stratum)==4,'four acquisition condition fields required')
    result=[]
    for i,item in enumerate(stratum):
        text=str(item).strip() if item is not None else ''
        value=text if i==0 else text.casefold()
        if i==1:value={'pos':'positive','1':'positive','neg':'negative','-1':'negative'}.get(value,value)
        result.append('unknown' if value.casefold() in UNKNOWN else value)
    return result


def vocabulary(observations):
    strata=[canonical_stratum(x['stratum']) for x in observations]
    return [{label:i+1 for i,label in enumerate(sorted({s[column] for s in strata if s[column]!='unknown'}))}
            for column in (0,2,3)]


def empty_graph():
    out={}
    for key in FAMILY:
        dtype=np.float64 if key.endswith('_x') or key in ('incidence_weight','layer_energy_values') else np.int32
        if key in ('selected','selected_known'):dtype=np.bool_
        out[key]=np.zeros((0,WIDTHS[key]),dtype) if key in WIDTHS else np.zeros(0,dtype)
    return out


def tensorize(observations,vocab,problem=None):
    if not observations:return empty_graph()
    observations=[dict(row,stratum=canonical_stratum(row['stratum'])) for row in observations]
    fresh=JOINT.build(observations)
    require(problem is None or problem.digest==fresh.digest,'Supplied geometry differs from current observations')
    problem=fresh
    out={k:[] for k in FAMILY};peak_offset=0
    scalar=[]
    for li,row in enumerate(observations):
        graph=row['graph'];mz=np.asarray(row['prepared_mz'],float);weights=np.asarray(graph['weights'],float)
        require(len(mz)==len(weights) and np.isfinite(mz).all(),'Peak coordinates and weights differ')
        precursor=float(row['precursor_mz']);require(np.isfinite(precursor) and precursor>0,'Known positive precursor required')
        raw=np.asarray(row.get('raw_energy',[]),float).reshape(-1)
        require(not len(raw) or (np.isfinite(raw).all() and (raw>=0).all()),'Invalid recorded energy: refuse rather than substitute missing')
        valid=bool(len(raw) and np.isfinite(raw).all() and (raw>=0).all())
        unique=np.unique(raw) if valid else []
        known=bool(valid and len(unique)==1);mixed=bool(valid and len(unique)>1)
        energy=float(raw[0]) if known else None;scalar.append(energy)
        if valid:
            out['layer_energy_values'].extend((raw/100.).tolist());out['layer_energy_index'].extend([li]*len(raw))
        s=row['stratum'];polarity=1. if s[1]=='positive' else -1. if s[1]=='negative' else 0.
        complete=all(value!='unknown' for value in s)
        require(s[0] in ('[M+H]+','[M-H]-'),'Original graph scope requires supported unit-charge adduct')
        require(polarity==(1. if s[0]=='[M+H]+' else -1.),'Graph polarity/adduct conflict')
        out['layer_x'].append([0. if energy is None else energy/100.,float(known),polarity,1.,float(complete),float(mixed)])
        out['layer_categorical'].append([vocab[i].get(s[col],0) for i,col in enumerate((0,2,3))])
        for pi,w in enumerate(weights):
            out['peak_x'].append([w,mz[pi]/1000.,1.]);out['peak_layer'].append(li)
        for node in graph['nodes']:
            pi=node['peak'];out['node_x'].append([weights[pi],node['rho'],float(node['root']),mz[pi]/1000.,(precursor-mz[pi])/1000.,1.])
            out['node_h_shift'].append(int(node['id'].split(':')[2])-2)
            out['node_peak'].append(peak_offset+pi);out['node_layer'].append(li)
        peak_offset+=len(weights)
    n=len(out['node_x']);out['selected']=[False]*n;out['selected_known']=[False]*n
    require(n==len(problem.node_ids),'Tensor node universe changed')
    require(np.array_equal(np.asarray(out['node_peak']),problem.peaks),'Tensor peak universe changed')
    kinds={'within_parent':0,'identity':1,'energy':2}
    for fi,factor in enumerate(problem.factors):
        li=out['node_layer'][factor.left_indices[0]];ri=out['node_layer'][factor.right_indices[0]]
        known=scalar[li] is not None and scalar[ri] is not None
        gap=abs(scalar[li]-scalar[ri])/100. if known else 0.
        out['factor_type'].append(kinds[factor.kind]);out['factor_x'].append([factor.coefficient,gap,float(known)])
        for side,ids,values in ((0,factor.left_indices,factor.left_values),(1,factor.right_indices,factor.right_values)):
            out['incidence_factor'].extend([fi]*len(ids));out['incidence_node'].extend(ids)
            out['incidence_side'].extend([side]*len(ids));out['incidence_weight'].extend(values)
    template=empty_graph()
    return {key:np.asarray(value,dtype=template[key].dtype).reshape((-1,WIDTHS[key])) if key in WIDTHS
            else np.asarray(value,dtype=template[key].dtype) for key,value in out.items()}


def pack_graphs(graphs):
    representative={'node':'node_x','peak':'peak_x','layer':'layer_x','factor':'factor_x','incidence':'incidence_node','energy':'layer_energy_values'}
    offsets={axis:np.r_[0,np.cumsum([len(g[representative[axis]]) for g in graphs])].astype(np.int64) for axis in AXES}
    out={axis+'_offsets':value for axis,value in offsets.items()}
    for key in FAMILY:
        values=[np.array(g[key],copy=True) for g in graphs]
        if key in INDEX_TARGET:
            for i,value in enumerate(values):value+=offsets[INDEX_TARGET[key]][i]
        out[key]=np.concatenate(values) if values else empty_graph()[key]
    return out


def unpack_graph(packed,index):
    out={}
    for key,axis in FAMILY.items():
        a,b=packed[axis+'_offsets'][index:index+2];value=packed[key][a:b].copy()
        if key in INDEX_TARGET:value-=packed[INDEX_TARGET[key]+'_offsets'][index]
        out[key]=value
    return out


def validate_bank_manifest(frozen,authorized):
    require(frozen['query_keys']==[g['key'] for g in authorized],'Unadmitted query identity/order')
    require(frozen['candidate_counts']==[len(g['candidates']) for g in authorized],'Candidate universe differs')


@lru_cache(maxsize=4)
def bank_contract(directory):
    directory=Path(directory);frozen=read(directory/'freeze.json')
    groups_path=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26/bits-v1/development/groups.json'
    require(sha(groups_path)==frozen['opened_groups_sha256']=='26323348786ad683c088da000fb18f8cfc08bc6526a382092d7b87d4fb274022','Unadmitted candidate bank')
    validate_bank_manifest(frozen,read(groups_path))
    for name,expected in frozen['source'].items():require(sha(HERE/name)==expected,'Tensor producer source changed')
    return frozen,sha(directory/'freeze.json')


def load_query(index,directory=DEST):
    directory=Path(directory);frozen,freeze_hash=bank_contract(str(directory.resolve()))
    require(0<=index<len(frozen['query_keys']),'Query outside opened bank')
    path=directory/'queries'/f'{index:04d}.npz';receipt=read(path.with_suffix('.json'))
    require(receipt['freeze_sha256']==freeze_hash and receipt['tensor_sha256']==sha(path),'Tensor integrity mismatch')
    require(receipt['key']==frozen['query_keys'][index] and receipt['candidates']==frozen['candidate_counts'][index],'Candidate identity/count changed')
    with np.load(path,allow_pickle=False) as source:values={k:source[k] for k in source.files}
    count=len(values['node_offsets'])-1
    require(count==frozen['candidate_counts'][index],'Tensor candidate count differs')
    graphs=[unpack_graph(values,i) for i in range(count)]
    selections={}
    for method in METHODS:
        selections[method]=[dict(selected=values['selection_'+method][values['node_offsets'][i]:values['node_offsets'][i+1]],
                                 selected_known=values['selection_known'][values['node_offsets'][i]:values['node_offsets'][i+1]]) for i in range(count)]
    return graphs,selections


def preflight():
    sys.path.insert(0,str(AUDIT))
    import rebuild_inputs as admission
    data,_,_,_,_,_=admission.load()
    # Metadata only: observations remain confined to the admitted opened file.
    import pandas as pd
    cache=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26/pilot-v1'
    frame=pd.read_parquet(cache/'spectra.parquet',columns=['official_key','row_id','precursor_mz'])
    require(set(frame.official_key)<=set(g['key'] for g in data.groups),'Unopened source row')
    precursors={int(row.row_id):float(row.precursor_mz) for row in frame.itertuples()}
    energy=read(F3/'energy-v2/full-census.json');joint=read(OLD/'local-work/full-v4/census.json')
    strata=[]
    for i in range(len(data.groups)):
        with np.load(F3/'energy-v2/cache/full/queries'/f'{i:04d}.npz',allow_pickle=False) as raw:
            strata.extend(dict(stratum=s) for s in raw['strata'].tolist())
    vocab=vocabulary(strata)
    return data.groups,energy['records'],joint['records'],precursors,vocab


def build_query(task):
    qi,group,record,saved_record,precursors,vocab,directory,freeze_hash=task
    from budget_search import solve_both
    directory=Path(directory);target=directory/'queries'/f'{qi:04d}.npz';receipt=target.with_suffix('.json')
    if receipt.exists():
        prior=read(receipt);require(prior['freeze_sha256']==freeze_hash and sha(target)==prior['tensor_sha256'],'Stale tensor checkpoint')
        return prior
    began=time.perf_counter();nc=len(group['candidates']);ns=record['common_spectra']
    trace=F3/'cache/full/queries'/f'{qi:04d}.jsonl.gz';energy=F3/'energy-v2/cache/full/queries'/f'{qi:04d}.npz'
    require(sha(trace)==record['trace_sha256'] and sha(energy)==record['features_sha256'],'Frozen source changed')
    with np.load(energy,allow_pickle=False) as raw:
        strata=raw['strata'].tolist();rowids=raw['row_ids'].tolist();indices=raw['source_indices'].tolist()
        offset=raw['raw_energy_offsets'];ev=raw['raw_energy_values']
        energies=[ev[offset[i]:offset[i+1]].tolist() for i in range(ns)]
    old_entries={}
    assignment_available=bool(ns and (saved_record['joint_available'] or saved_record['pair_count']==0))
    if saved_record['joint_available']:
        old_trace=OLD/'local-work/full-v4'/saved_record['joint_trace_file']
        require(sha(old_trace)==saved_record['joint_trace_sha256'],'Archived assignment trace changed')
        with gzip.open(old_trace,'rt',encoding='utf-8') as stream:old_entries={r['candidate_index']:r for r in map(json.loads,stream)}
    graphs=[];selections={m:[] for m in METHODS};known=[];stats=collections.Counter();search_records=[]
    with gzip.open(trace,'rt',encoding='utf-8') as stream:
        header=json.loads(next(stream));require(header['pids']==group['pids'],'Candidate order changed')
        peaks={r['source_index']:r for r in header['spectra']}
        for ci,pid in enumerate(group['pids']):
            obs=[];original=[]
            for sj,si in enumerate(indices):
                row=json.loads(next(stream));require((row['candidate_index'],row['pid'],row['source_index'])==(ci,pid,si),'Graph cell order changed')
                original.append(row)
                obs.append(dict(graph=row['graph'],stratum=canonical_stratum(strata[sj]),raw_energy=energies[sj],
                    prepared_mz=peaks[si]['mz'],prepared_intensity=peaks[si]['intensity'],precursor_mz=precursors[int(rowids[sj])]))
            problem=JOINT.build(obs) if ns else None
            graph=tensorize(obs,vocab,problem);graphs.append(graph);n=len(graph['node_x'])
            stats.update(nodes=n,peaks=len(graph['peak_x']),layers=len(graph['layer_x']),factors=len(graph['factor_type']),incidences=len(graph['incidence_node']))
            selected={m:np.zeros(n,bool) for m in METHODS};is_known=assignment_available
            if is_known:
                if ci in old_entries:
                    archived=old_entries[ci];require(problem.digest==archived['problem_sha256'],'Condition changes require fresh MILP; cannot reuse certificate')
                    oracle=archived['milp'];require(oracle['certified'],'Uncertified assignment reuse')
                    assignment=oracle['assignment'];require(abs(problem.score(assignment)-oracle['score'])<1e-9,'Archived oracle score changed')
                else:
                    assignment=[];node_start=0
                    for row in original:
                        lookup={node['id']:j for j,node in enumerate(row['graph']['nodes'])}
                        assignment.extend(node_start+lookup[key] for key in row['results']['milp']['assignment']);node_start+=len(lookup)
                    require(problem.metadata['comparable_pairs']==0,'Cannot combine independent MILPs with cross factors')
                greedy,voracity=solve_both(problem,work_limit=100000)
                for m,result in (('greedy',greedy),('voracity',voracity)):
                    require(result['work']<=100000,'Exceeded fair work cap')
                    selected[m][result['assignment']]=True
                    stats[m+'_work']+=result['work'];stats[m+'_exhausted']+=int(result['exhausted'])
                selected['milp'][assignment]=True
                search_records.append(dict(candidate_index=ci,greedy={k:v for k,v in greedy.items() if k!='assignment'},voracity={k:v for k,v in voracity.items() if k!='assignment'},milp_score=float(problem.score(assignment))))
            # Relation-free assignment is the exact independent unary choice.
            if ns and is_known:
                best={}
                for ni,(pi,value) in enumerate(zip(problem.peaks,problem.unary)):
                    if value>0 and (int(pi) not in best or value>best[int(pi)][0]):best[int(pi)]=(value,ni)
                selected['unlinked'][[item[1] for item in best.values()]]=True
            for m in METHODS:selections[m].append(selected[m])
            known.append(np.full(n,is_known,bool))
        require(not any(line.strip() for line in stream),'Extra graph cells')
    packed=pack_graphs(graphs)
    for m in METHODS:packed['selection_'+m]=np.concatenate(selections[m]) if nc else np.zeros(0,bool)
    packed['selection_known']=np.concatenate(known) if nc else np.zeros(0,bool)
    target.parent.mkdir(parents=True,exist_ok=True)
    temporary=target.with_suffix('.tmp')
    with temporary.open('wb') as stream:np.savez_compressed(stream,**packed)
    os.replace(temporary,target)
    with gzip.open(target.with_suffix('.search.json.gz'),'wt',encoding='utf-8') as stream:json.dump(search_records,stream)
    result=dict(index=qi,key=group['key'],candidates=nc,graph_available=bool(ns),assignment_available=assignment_available,
        counts=dict(stats),tensor_sha256=sha(target),freeze_sha256=freeze_hash,seconds=time.perf_counter()-began,
        bytes=target.stat().st_size,source_trace_sha256=record['trace_sha256'])
    receipt.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--indices',default='0,1,9');parser.add_argument('--full',action='store_true');parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args();groups,energy,joint,precursors,vocab=preflight()
    DEST.mkdir(parents=True,exist_ok=True)
    source={name:sha(HERE/name) for name in ('tensor_bank.py','budget_search.py')}
    freeze=dict(schema=2,source=source,vocabulary=vocab,candidate_counts=[len(g['candidates']) for g in groups],query_keys=[g['key'] for g in groups],
                opened_groups_sha256='26323348786ad683c088da000fb18f8cfc08bc6526a382092d7b87d4fb274022',storage_precision='float64; network explicitly casts to float32',
                assignment_mask='all candidate assignments common; unknown does not remove full graph',work_limit=100000)
    frozen=DEST/'freeze.json'
    if frozen.exists():require(read(frozen)==freeze,'Tensor feature freeze changed')
    else:frozen.write_text(json.dumps(freeze,indent=2)+'\n',encoding='utf-8')
    freeze_hash=sha(frozen);indices=list(range(len(groups))) if args.full else [int(x) for x in args.indices.split(',')]
    tasks=[(i,groups[i],energy[i],joint[i],precursors,vocab,str(DEST),freeze_hash) for i in indices]
    from concurrent.futures import ProcessPoolExecutor
    results=[]
    with ProcessPoolExecutor(max_workers=args.workers) as workers:
        for record in workers.map(build_query,tasks,chunksize=1):
            results.append(record)
            if len(results)%20==0 or len(results)==len(tasks):print(f'tensor bank {len(results)}/{len(tasks)} queries; {sum(r["bytes"] for r in results)/1e6:.1f} MB',flush=True)
    output=DEST/('census.json' if args.full else 'pilot-census.json')
    output.write_text(json.dumps(dict(queries=len(results),records=results,freeze_sha256=freeze_hash,holdout_sealed=True),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
