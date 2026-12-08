"""Preserve the second native numerical certificate failure, before repair."""
import gzip
import hashlib
import json
from pathlib import Path
from unittest.mock import patch
import numpy as np
import bank

HERE=Path(__file__).resolve().parent
DEST=HERE/'local-work/certification-incident-34-1'


def save(path,value):
    if path.exists():raise ValueError('preserve existing incident record')
    path.write_text(json.dumps(bank.native(value),indent=2,allow_nan=False)+'\n',encoding='utf-8')


def main():
    previous,census,groups,_,inputs=bank.preflight();DEST.mkdir(exist_ok=True)
    archive=DEST/'v2-source';archive.mkdir(exist_ok=True);sources={}
    for name in ('joint.py','test_joint.py','joint_controls.py','joint-controls.json','certificate_controls.py','certificate-controls.json'):
        raw=(HERE/name).read_bytes();p=archive/name
        if p.exists():assert p.read_bytes()==raw
        else:p.write_bytes(raw)
        sources[name]=hashlib.sha256(raw).hexdigest()
    qi=34;ci=1;record=census['records'][qi];pids=groups[qi]['pids']
    trace=bank.OLD/'cache/full/queries'/f'{qi:04d}.jsonl.gz';energy=bank.OLD/'energy-v2/cache/full/queries'/f'{qi:04d}.npz'
    bank.verify_digest(bank.sha(trace),record['trace_sha256']);bank.verify_digest(bank.sha(energy),record['features_sha256'])
    with np.load(energy,allow_pickle=False) as values:
        strata=values['strata'].tolist();row_ids=values['row_ids'].tolist();off=values['raw_energy_offsets'];ev=values['raw_energy_values']
        energies=[ev[off[i]:off[i+1]].tolist() for i in range(record['common_spectra'])]
    observations=[]
    with gzip.open(trace,'rt',encoding='utf-8') as stream:
        header=json.loads(next(stream));previous.validate_header(header,record,pids,row_ids,strata);peaks={p['source_index']:p for p in header['spectra']}
        for candidate in range(ci+1):
            for sj,si in enumerate(record['common_indices']):
                item=json.loads(next(stream));previous.verify_graph_record(item,candidate,si,pids[candidate])
                if candidate==ci:observations.append(dict(spectrum_id=row_ids[sj],source_index=si,stratum=strata[sj],raw_energy=energies[sj],
                    prepared_mz=peaks[si]['mz'],prepared_intensity=peaks[si]['intensity'],graph=item['graph'],results=item['results']))
    case=dict(query_index=qi,candidate_index=ci,observations=observations,inputs=inputs,source_trace_sha256=bank.sha(trace),
        source_energy_sha256=bank.sha(energy),sources=sources,no_labels_compared=True,holdout_sealed=True)
    save(DEST/'case.json',case)
    import joint
    p=joint.build(observations);original_component=joint._milp_component;original_milp=joint.milp;captures=[]
    def component(sub,seconds,nodes):
        item=dict(node_count=len(sub.node_ids),factor_count=len(sub.factors))
        def solver(c,**kwargs):
            r=original_milp(c,**kwargs)
            chosen=np.flatnonzero(r.x[:len(sub.node_ids)]>.5).tolist() if r.x is not None else []
            canonical=joint._unary_incumbent(sub)
            item.update(raw_status=int(r.status),raw_message=str(r.message),raw_fun=float(r.fun),raw_bound=float(r.mip_dual_bound),
                raw_gap=float(r.mip_gap),raw_nodes=int(r.mip_node_count),decoded_score=sub.score(chosen),canonical_score=sub.score(canonical),
                raw_x=r.x,chosen=chosen,canonical=canonical,problem_node_ids=sub.node_ids,problem_peaks=sub.peaks,
                problem_unary=sub.unary,problem_factors=[vars(f) for f in sub.factors])
            return r
        with patch('joint.milp',side_effect=solver):
            try:result=original_component(sub,seconds,nodes);item['component_result']=result;return result
            except ValueError as exc:item['exception']=str(exc);raise
            finally:captures.append(item)
    with patch('joint._milp_component',side_effect=component):
        try:result=joint.certify(p);outcome=dict(result=result)
        except ValueError as exc:outcome=dict(exception=str(exc))
    report=dict(case_sha256=bank.sha(DEST/'case.json'),sources=sources,outcome=outcome,components=captures,
        no_labels_compared=True,holdout_sealed=True)
    save(DEST/'v2-reproduction.json',report)
    print(json.dumps(dict(case_sha256=report['case_sha256'],outcome=outcome,
        components=[{k:v for k,v in r.items() if k in ('node_count','factor_count','raw_status','raw_fun','raw_bound','raw_gap','decoded_score','canonical_score','exception')} for r in captures]),indent=2))


if __name__=='__main__':main()
