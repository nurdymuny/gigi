"""Preserve and reproduce the stopped pre-ranking certificate incident."""
import gzip
import hashlib
import json
from pathlib import Path
import time
import numpy as np
import bank

HERE=Path(__file__).resolve().parent
DEST=HERE/'local-work/certification-incident'


def write_new(path,value):
    if path.exists():raise ValueError('preserve prior incident evidence')
    path.write_text(json.dumps(bank.native(value),indent=2,allow_nan=False)+'\n',encoding='utf-8')


def main():
    previous,census,groups,pairs,inputs=bank.preflight()
    DEST.mkdir(exist_ok=True)
    archived=DEST/'v1-source';archived.mkdir(exist_ok=True)
    sources={}
    for name in ('joint.py','test_joint.py','joint_controls.py','joint-controls.json','search.py','search-controls.json'):
        raw=(HERE/name).read_bytes();target=archived/name
        if target.exists():assert target.read_bytes()==raw
        else:target.write_bytes(raw)
        sources[name]=hashlib.sha256(raw).hexdigest()
    qi=89;ci=95;record=census['records'][qi];pids=groups[qi]['pids']
    trace=bank.OLD/'cache/full/queries'/f'{qi:04d}.jsonl.gz';energy=bank.OLD/'energy-v2/cache/full/queries'/f'{qi:04d}.npz'
    bank.verify_digest(bank.sha(trace),record['trace_sha256']);bank.verify_digest(bank.sha(energy),record['features_sha256'])
    with np.load(energy,allow_pickle=False) as values:
        strata=values['strata'].tolist();row_ids=values['row_ids'].tolist();off=values['raw_energy_offsets'];ev=values['raw_energy_values']
        energies=[ev[off[i]:off[i+1]].tolist() for i in range(record['common_spectra'])]
    observations=[]
    with gzip.open(trace,'rt',encoding='utf-8') as stream:
        header=json.loads(next(stream));previous.validate_header(header,record,pids,row_ids,strata)
        peaks={r['source_index']:r for r in header['spectra']}
        for candidate in range(ci+1):
            for sj,si in enumerate(record['common_indices']):
                item=json.loads(next(stream));previous.verify_graph_record(item,candidate,si,pids[candidate])
                if candidate==ci:observations.append(dict(spectrum_id=row_ids[sj],source_index=si,stratum=strata[sj],raw_energy=energies[sj],
                    prepared_mz=peaks[si]['mz'],prepared_intensity=peaks[si]['intensity'],graph=item['graph'],results=item['results']))
    data=dict(query_index=qi,candidate_index=ci,observations=observations,inputs=inputs,source_trace_sha256=bank.sha(trace),
        source_energy_sha256=bank.sha(energy),sources=sources,no_labels_compared=True,holdout_sealed=True)
    if not (DEST/'case.json').exists():write_new(DEST/'case.json',data)
    else:assert bank.read(DEST/'case.json')==data
    import joint
    from search import solve_both
    p=joint.build(observations);began=time.perf_counter();oracle=joint.certify(p,time_limit=2.,node_limit=100000)
    greedy,voracity=solve_both(p,work_limit=100000)
    violations=[]
    for ids,receipt in zip(joint.components(p),oracle['component_receipts']):
        sub,mapping=joint.restrict(p,ids);reverse={g:i for i,g in enumerate(mapping)}
        assignments={method:sorted(reverse[i] for i in result['assignment'] if i in reverse) for method,result in
            [('milp',oracle),('greedy',greedy),('voracity',voracity)]}
        scores={method:sub.score(a) for method,a in assignments.items()}
        if max(scores.values())>receipt['bound']+1e-10:
            violations.append(dict(global_indices=ids,assignments=assignments,scores=scores,receipt=receipt,
                factors=[vars(f) for f in sub.factors],node_ids=sub.node_ids,peaks=sub.peaks,unary=sub.unary))
    result=dict(problem_sha256=p.digest,nodes=len(p.node_ids),factors=len(p.factors),components=len(joint.components(p)),
        greedy=greedy,voracity=voracity,milp=oracle,violating_components=violations,seconds=time.perf_counter()-began,
        case_sha256=bank.sha(DEST/'case.json'),sources=sources,diagnostic_source_sha256=bank.sha(__file__))
    write_new(DEST/'v1-reproduction.json',result)
    print(json.dumps(bank.native(dict(scores={m:result[m]['score'] for m in ('greedy','voracity','milp')},
        bound=oracle['bound'],certified=oracle['certified'],violating_components=violations,nodes=result['nodes'],factors=result['factors'])),indent=2))


if __name__=='__main__':main()
