"""Independent raw-graph ledger replay, without joint.build/score or search.

Admission and immutable selection precede trace reads. All output arrays are
scanned; independent mathematics uses the fixed pilot's first two candidates.
"""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
import math
from numbers import Integral
from pathlib import Path
import time

import numpy as np

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'fragment_f3_20261207'
METHODS=('greedy','voracity','milp','separable','unlinked')
UNKNOWN={'','unknown','<unknown>','none','null','nan','na','n/a','<na>','unspecified','not available'}


def require(value,message):
    if not value:raise AssertionError(message)


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def near(a,b,tol=1e-9):
    require(math.isfinite(a) and math.isfinite(b) and abs(a-b)<=tol,'independent numeric disagreement')


def energy(raw):
    if raw is None or not len(raw):return None
    values=np.asarray(raw,dtype=float)
    if not np.isfinite(values).all() or not np.all(values>=0) or not np.all(values==values[0]):return None
    return float(values[0])


def known(stratum):
    return len(stratum)==4 and all(isinstance(v,str) and v.strip().casefold() not in UNKNOWN for v in stratum)


def ledger(raw_graphs,strata,energies,assignment,beta=.25,gamma=.25,kappa=.5,lambda_m=.5):
    """Direct original-node formula; no generic-factor representation is used."""
    ns=len(raw_graphs);require(ns>0 and len(strata)==len(energies)==ns,'sample scope differs')
    flat=[(si,n) for si,g in enumerate(raw_graphs) for n in g['nodes']]
    require(all(isinstance(i,Integral) and not isinstance(i,bool) and 0<=i<len(flat) for i in assignment),'bad assignment index')
    require(len(set(assignment))==len(assignment),'duplicate assignment index')
    require(len({(flat[i][0],flat[i][1]['peak']) for i in assignment})==len(assignment),'peak exclusivity broken')
    selected=[set() for _ in raw_graphs]
    for i in assignment:selected[flat[i][0]].add(flat[i][1]['id'])
    masses=[];allowed=[];base=[];selected_tokens=[]
    for si,g in enumerate(raw_graphs):
        nodes={n['id']:n for n in g['nodes']};tokens={}
        for n in g['nodes']:
            parts=tuple(int(v) for v in n['id'].split(':'))
            require(len(parts)==3 and parts[0]==n['peak'] and parts[1]>=0 and 0<=parts[2]<=4,'node identity coordinates differ')
            tokens[n['id']]=parts[1:]
        a=defaultdict(float);terms=[]
        for key in sorted(selected[si]):
            n=nodes[key];w=float(g['weights'][n['peak']]);supported=n['root'] or any(p in selected[si] for p in n['parents'])
            terms.append(w*(1-lambda_m*n['rho']**2)-(0. if supported else kappa*w))
            a[tokens[key]]+=w
        masses.append(dict(a));base.append(math.fsum(terms));selected_tokens.append(tokens)
        allowed.append({(tokens[p],tokens[n['id']]) for n in g['nodes'] for p in n['parents']})
    pairs=[];ordered=[]
    for i in range(ns):
        for j in range(i+1,ns):
            if not known(strata[i]) or not known(strata[j]) or strata[i]!=strata[j]:continue
            pairs.append((i,j));ei=energy(energies[i]);ej=energy(energies[j])
            if ei is not None and ej is not None and ei!=ej:ordered.append((i,j) if ei<ej else (j,i))
    overlap=[]
    for i,j in pairs:
        overlap.append(math.fsum(min(masses[i][t],masses[j][t]) for t in masses[i].keys()&masses[j].keys()))
    cooccurrence=[]
    for low,high in ordered:
        incoming=defaultdict(set)
        for parent,child in allowed[low]|allowed[high]:incoming[child].add(parent)
        cooccurrence.append(math.fsum(min(value,math.fsum(masses[low].get(p,0.) for p in incoming[child]))
                                      for child,value in masses[high].items()))
    original=math.fsum(base)/ns
    shared=beta*math.fsum(overlap)/len(pairs) if pairs else 0.
    directed=gamma*math.fsum(cooccurrence)/len(ordered) if ordered else 0.
    return dict(score=original+shared+directed,base=original,identity=shared,energy=directed,
                comparable_pairs=len(pairs),energy_pairs=len(ordered),per_spectrum_base=base)


def prepare(bank):
    # Uses existing admission ONLY; its entry point does not call joint/search.
    import bank as admission
    _,old,groups,pairs,inputs=admission.preflight()
    frozen=read(bank/'feature-freeze.json');selection=read(HERE/'local-work/pilot-selection.json')
    require(frozen['inputs']==inputs,'admission inputs differ')
    require(sha(HERE/'local-work/pilot-selection.json')==frozen['pilot_selection_sha256'],'sample selection changed')
    for name,digest in frozen['sources'].items():require(sha(HERE/name)==digest,'source changed: '+name)
    for name,digest in frozen['controls_sha256'].items():
        require(sha(HERE/name)==digest,'source-removal receipt changed')
        control=read(HERE/name)
        require(control['baseline_pass'] and control['restored_pass'] and control['mutants'] and all(m['killed'] for m in control['mutants'].values()),'source-removal controls not green')
        for name,digest in control['sources'].items():require(sha(HERE/name)==digest,'control source changed')
    require(frozen['config']['beta']==frozen['config']['gamma']==.25,'coupling changed')
    require(frozen['config']['kappa']==frozen['config']['lambda_m']==.5,'base objective changed')
    require(frozen['config']['milp_seconds']==2. and frozen['config']['milp_nodes']==frozen['config']['work_limit']==100000,'work budget changed')
    receipt=dict(selection_sha256=sha(HERE/'local-work/pilot-selection.json'),selected=selection['selected'],
        feature_freeze_sha256=sha(bank/'feature-freeze.json'),audit_source_sha256=sha(__file__),
        no_replacement_rule=True,selection_before_new_trace_reads=True)
    destination=bank/'independent-audit-selection.json'
    if destination.exists():require(read(destination)==receipt,'independent audit selection/source changed')
    else:destination.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    return frozen,selection,old,groups,pairs,receipt


def audit(bank,frozen,selection,old,groups,pairs,selection_receipt):
    began=time.perf_counter();census=read(bank/'census.json')
    require(census['feature_freeze_sha256']==sha(bank/'feature-freeze.json'),'census freeze differs')
    mode=census['mode'];selected={r['index']:r for r in selection['selected']}
    expected=sorted(selected) if mode=='pilot' else list(range(1280))
    require([r['index'] for r in census['records']]==expected,'audit query universe differs')
    require(census['queries']==len(expected),'audit query count differs')
    scanned=attempted=certified=unresolved=available=numerical_refusals=0;records={};skipped=[]
    for record in census['records']:
        qi=record['index'];source=old['records'][qi];nc=source['candidates']
        wanted=selected[qi]['candidate_indices'] if mode=='pilot' else list(range(nc))
        require(record['candidate_indices']==wanted and record['candidates']==len(wanted) and record['original_candidates']==nc,'candidate universe changed')
        require(record['key']==source['key'],'query identity changed')
        require(record['feature_freeze_sha256']==census['feature_freeze_sha256'],'record freeze differs')
        require(record['source_trace_sha256']==source['trace_sha256'] and record['source_energy_features_sha256']==source['features_sha256'],'source provenance changed')
        path=(bank/record['file']).resolve();trace=(bank/record['joint_trace_file']).resolve()
        require(path.is_relative_to(bank) and trace.is_relative_to(bank),'output path escaped')
        require(sha(path)==record['features_sha256'] and sha(trace)==record['joint_trace_sha256'],'output bytes changed')
        with np.load(path,allow_pickle=False) as data:
            require(set(data.files)==set(METHODS)|{'certified','attempted'},'output schema differs')
            arrays={name:data[name].copy() for name in data.files}
        require(all(a.shape==(len(wanted),) for a in arrays.values()),'candidate shape differs')
        require(arrays['certified'].dtype==bool and arrays['attempted'].dtype==bool,'certificate masks not Boolean')
        for name in METHODS:require(np.isfinite(arrays[name]).all() and (arrays[name]>=-1e-9).all() and (arrays[name]<=1.5+1e-8).all(),'candidate score range differs')
        c=arrays['certified'];a=arrays['attempted']
        require(np.all(~c|a),'unattempted candidate certified')
        require(np.all(arrays['greedy'][~c]==0.) and np.all(arrays['voracity'][~c]==0.) and np.all(arrays['milp'][~a]==0.),'unavailable score manufactured')
        require(np.all(arrays['voracity'][c]>=arrays['greedy'][c]-1e-9),'greedy safeguard broken')
        require(np.all(arrays['milp'][c]>=arrays['voracity'][c]-1e-8) and np.all(arrays['milp'][c]>=arrays['separable'][c]-1e-8),'oracle below feasible reference')
        require(np.all(arrays['separable']>=arrays['unlinked']-1e-9),'parent removal improved exact optimum')
        expected_eligible=bool(source['common_spectra'] and pairs['records'][qi]['pair_count']>0 and nc)
        require(record['eligible']==expected_eligible,'joint applicability differs')
        if not expected_eligible:require(not a.any(),'ineligible query was attempted')
        if mode=='full':
            require(not any(a[i] and not a[i-1] for i in range(1,len(a))),'attempts not prefix')
            failed=np.flatnonzero(a&~c)
            if len(failed):require(not a[failed[0]+1:].any(),'short circuit failed')
        expected_available=bool(expected_eligible and len(c) and c.all())
        require(record['joint_available']==record['certified_all']==expected_available,'common fallback differs')
        require(record['attempted']==int(a.sum()) and record['certified']==int(c.sum()) and record['unresolved']==int(np.sum(a&~c)),'record counts differ')
        # Read every saved solver receipt; do not infer numerical refusals from
        # zeros, skipped candidates, timeouts, or an aggregate counter alone.
        refusals=0;trace_count=0
        with gzip.open(trace,'rt',encoding='utf-8') as stream:
            for ix,line in enumerate(stream):
                item=json.loads(line);trace_count+=1
                require(ix<len(wanted) and item['candidate_index']==wanted[ix],'joint trace order differs')
                require(item['attempted']==bool(a[ix]) and item['certified']==bool(c[ix]),'joint trace mask differs')
                if not item['attempted']:continue
                result=item['milp'];near(result['score'],float(arrays['milp'][ix]))
                require(result['certified']==bool(c[ix]),'native certificate mask differs')
                require(math.isfinite(result['bound']) and result['bound']>=result['score']-1e-8,'saved safe bound invalid')
                if result['status']=='numerical_refusal':
                    require(not result['certified'],'numerical refusal promoted to certificate')
                    diagnostics=[result] if 'reason' in result else [p for p in result['component_receipts'] if p['status']=='numerical_refusal']
                    require(diagnostics and all(p.get('reason') and 'raw_diagnostics' in p for p in diagnostics),'numerical refusal lost diagnostic evidence')
                    require('greedy' not in item and 'voracity' not in item,'refused scores available for ranking')
                    refusals+=1
                if 'rejected_search_witnesses' in item:
                    require(result['status']=='numerical_refusal' and 'discarded_numerical_certificate' in result,'external witness lost discarded certificate')
                    require(all(arrays[m][ix]==0. for m in ('greedy','voracity')),'rejected witness became feature')
        require(trace_count==len(wanted),'joint trace candidate count differs')
        require(record['numerical_refusals']==refusals and refusals<=record['unresolved'],'numerical refusal counts differ')
        numerical_refusals+=refusals
        records[qi]=(record,arrays);scanned+=len(wanted);attempted+=int(a.sum());certified+=int(c.sum());unresolved+=int(np.sum(a&~c));available+=expected_available
    require((census['attempted'],census['certified'],census['unresolved'],census['joint_available_queries'])==(attempted,certified,unresolved,available),'aggregate counts differ')
    require(census['numerical_refusals']==numerical_refusals,'aggregate numerical refusal count differs')
    details=[];graphs_read=0;max_error=0.;method_counts=defaultdict(int)
    for qi,pick in sorted(selected.items()):
        record,arrays=records[qi];source=old['records'][qi];pids=groups[qi]['pids']
        original=OLD/'cache/full/queries'/f'{qi:04d}.jsonl.gz';energy_path=OLD/'energy-v2/cache/full/queries'/f'{qi:04d}.npz'
        require(sha(original)==source['trace_sha256'] and sha(energy_path)==source['features_sha256'],'sample inputs changed')
        with np.load(energy_path,allow_pickle=False) as stored:
            strata=stored['strata'].tolist();offset=stored['raw_energy_offsets'];values=stored['raw_energy_values']
            energies=[values[offset[i]:offset[i+1]].tolist() for i in range(source['common_spectra'])]
            row_ids=stored['row_ids'].tolist();source_indices=stored['source_indices'].tolist()
        require(source_indices==source['common_indices'],'sample energy spectrum scope differs')
        joint_entries={}
        with gzip.open(bank/record['joint_trace_file'],'rt',encoding='utf-8') as stream:
            for line in stream:
                item=json.loads(line)
                if item['candidate_index']>max(pick['candidate_indices']):break
                joint_entries[item['candidate_index']]=item
        with gzip.open(original,'rt',encoding='utf-8') as stream:
            header=json.loads(next(stream));require(header['row_ids']==row_ids and header['strata']==strata and header['source_indices']==source_indices,'sample header alignment differs')
            for ci in pick['candidate_indices']:
                raw=[];original_items=[]
                for si in source_indices:
                    item=json.loads(next(stream));require((item['candidate_index'],item['source_index'],item['pid'])==(ci,si,pids[ci]),'sample cell alignment differs')
                    payload=json.dumps(item['graph'],sort_keys=True,separators=(',',':')).encode()
                    require(hashlib.sha256(payload).hexdigest()==item['graph_sha256'],'sample graph hash differs')
                    raw.append(item['graph']);original_items.append(item);graphs_read+=1
                entry=joint_entries[ci];require(entry['pid']==pids[ci],'new candidate provenance differs')
                ix=record['candidate_indices'].index(ci)
                require(entry['attempted']==bool(arrays['attempted'][ix]) and entry['certified']==bool(arrays['certified'][ix]),'trace certificate differs')
                near(arrays['separable'][ix],math.fsum(item['results']['milp']['score'] for item in original_items)/len(raw))
                near(arrays['unlinked'][ix],math.fsum(item['results']['no_edges']['score'] for item in original_items)/len(raw))
                if not entry['attempted']:
                    skipped.append(dict(index=qi,candidate_index=ci,reason='not attempted by common fallback; no replacement'))
                    continue
                require(entry['node_count']==sum(len(g['nodes']) for g in raw),'node alternative lost')
                for method,result in entry.get('rejected_search_witnesses',{}).items():
                    computed=ledger(raw,strata,energies,result['assignment'])
                    near(computed['score'],result['score'])
                    require(result['work']<=result['work_limit']==100000,'rejected witness exceeded search budget')
                    require(not entry['certified'] and arrays[method][ix]==0.,'rejected witness used in ranking')
                    details.append(dict(index=qi,candidate_index=ci,method='rejected_'+method,
                        max_absolute_error=abs(computed['score']-result['score']),**computed))
                    method_counts['rejected_'+method]+=1
                for method in ('milp','greedy','voracity'):
                    if method not in entry:
                        require(not entry['certified'] and method!='milp','certified method result missing')
                        skipped.append(dict(index=qi,candidate_index=ci,method=method,reason='MILP unresolved; heuristic not attempted'))
                        continue
                    result=entry[method];computed=ledger(raw,strata,energies,result['assignment'])
                    error=abs(computed['score']-result['score']);near(computed['score'],result['score']);near(computed['score'],float(arrays[method][ix]))
                    require(computed['comparable_pairs']==record['pair_count'] and computed['energy_pairs']==record['energy_pair_count'],'direct measured pair scope differs')
                    if method=='milp':
                        require(result['time_limit']==2. and result['node_limit']==100000 and result['nodes']<=100000,'MILP budget differs')
                        require(math.isfinite(result['bound']) and result['bound']>=computed['score']-1e-8,'MILP bound invalid')
                        near(result['gap'],max(0.,result['bound']-computed['score']),1e-8)
                        pieces=result['component_receipts']
                        require(result['nodes']==sum(c['nodes'] for c in pieces),'component nodes not summed')
                        near(result['score'],math.fsum(c['score'] for c in pieces),1e-8)
                        near(result['bound'],math.fsum(c['bound'] for c in pieces),1e-8)
                        if result['certified']:
                            require(result['gap']<=1e-8 and all(c['certified'] for c in pieces),'incomplete optimality certificate')
                        require(result['certified']==entry['certified'],'MILP certificate mismatch')
                    else:
                        require(result['work']<=result['work_limit']==100000,'heuristic budget differs')
                        require(result['work']==sum(result['stage_work'].values()),'stage work not summed')
                        require(result['no_oracle_warm_start'] is True,'privileged warm start')
                        near(result['greedy_score'],entry['greedy']['score'])
                    details.append(dict(index=qi,candidate_index=ci,method=method,max_absolute_error=error,**computed))
                    method_counts[method]+=1;max_error=max(max_error,error)
    return dict(pass_all=True,mode=mode,formula='direct raw graph unary/support sum and dictionary token/ancestry comparisons; no joint.build, joint.score or search calls',
        queries_scanned=len(records),candidate_query_entries=scanned,attempted=attempted,certified=certified,unresolved=unresolved,numerical_refusals=numerical_refusals,
        joint_available_queries=available,selected_queries=len(selected),selected_candidate_queries=sum(len(s['candidate_indices']) for s in selected.values()),
        source_graphs_independently_read=graphs_read,assignment_scores_independently_replayed=sum(method_counts.values()),method_counts=dict(method_counts),
        maximum_absolute_error=max_error,skipped=skipped,no_replacements=True,no_labels_compared=True,no_new_solves=True,holdout_sealed=True,
        feature_freeze_sha256=sha(bank/'feature-freeze.json'),bank_census_sha256=sha(bank/'census.json'),selection=selection_receipt,
        audit_source_sha256=sha(__file__),seconds=time.perf_counter()-began,checks=details)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--bank',type=Path,default=HERE/'local-work/pilot-v1')
    parser.add_argument('--freeze-only',action='store_true');parser.add_argument('--output',type=Path)
    args=parser.parse_args();bank=args.bank.resolve();require(bank.is_relative_to(HERE),'bank escaped research folder')
    frozen,selected,old,groups,pairs,selection=prepare(bank)
    if args.freeze_only:print(json.dumps(selection));return
    output=args.output or bank/'independent-audit.json';require(not output.exists(),'preserve existing independent audit')
    result=audit(bank,frozen,selected,old,groups,pairs,selection)
    output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','selection')},indent=2))


if __name__=='__main__':main()
