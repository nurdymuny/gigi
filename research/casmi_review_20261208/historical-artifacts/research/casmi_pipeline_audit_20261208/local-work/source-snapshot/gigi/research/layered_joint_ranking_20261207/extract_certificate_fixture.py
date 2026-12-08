"""Re-extract the private certificate fixture from admitted development traces.

The tracked manifest contains hashes/ordinals/a feasible index assignment, not
spectra or molecular structures. Existing matching output is verified, not replaced.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np
import bank

HERE=Path(__file__).resolve().parent


def extract(output,manifest_path=None):
    previous,census,groups,_,inputs=bank.preflight()
    manifest=bank.read(manifest_path or HERE/'certificate-fixture-manifest.json');meta=manifest['case_metadata']
    for key,value in meta['inputs'].items():bank.require(inputs[key]==value,'incident admission lineage changed')
    qi=meta['query_index'];ci=meta['candidate_index'];record=census['records'][qi];pids=groups[qi]['pids']
    trace=bank.OLD/'cache/full/queries'/f'{qi:04d}.jsonl.gz';energy=bank.OLD/'energy-v2/cache/full/queries'/f'{qi:04d}.npz'
    bank.require(bank.sha(trace)==record['trace_sha256']==meta['source_trace_sha256'],'incident trace changed')
    bank.require(bank.sha(energy)==record['features_sha256']==meta['source_energy_sha256'],'incident energy changed')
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
    case=dict(query_index=qi,candidate_index=ci,observations=observations,inputs=meta['inputs'],
        source_trace_sha256=meta['source_trace_sha256'],source_energy_sha256=meta['source_energy_sha256'],
        sources=meta['sources'],no_labels_compared=True,holdout_sealed=True)
    # The archived Windows fixture used CRLF; preserve its bytes on any host.
    raw=(json.dumps(bank.native(case),indent=2,allow_nan=False)+'\n').replace('\n','\r\n').encode('utf-8')
    digest=hashlib.sha256(raw).hexdigest();bank.require(digest==manifest['case_sha256'],'extracted fixture hash differs')
    if output.exists():bank.require(output.read_bytes()==raw,'existing private fixture changed; not overwriting')
    else:output.parent.mkdir(parents=True,exist_ok=True);output.write_bytes(raw)
    print(json.dumps(dict(extracted_or_verified=True,query_index=qi,candidate_index=ci,case_sha256=digest,
                         spectra=len(observations),fresh_holdout_sealed=True,no_new_solves=True)))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=HERE/'local-work/certification-incident/case.json')
    parser.add_argument('--manifest',type=Path,default=HERE/'certificate-fixture-manifest.json')
    args=parser.parse_args();output=args.output.resolve();bank.require(output.is_relative_to(HERE/'local-work'),'private output must stay ignored')
    extract(output,args.manifest)
