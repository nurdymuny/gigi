"""Export only the first candidate of the already-frozen independent audit sample.

This is a structural roundtrip demonstration, not a new ranking experiment.
No raw data are placed in versioned evidence receipts.
"""
import gzip
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'fragment_f3_20261207'
WORK=HERE.parent.parent.parent/'voracity-casmi26'
sys.path.insert(0,str(WORK))
from layered import METHODS,build_layered,tensor_view,comparability,dumps,loads,reconstruct_observations
from bank import preflight,validate_header


def require(test,message):
    if not test:raise AssertionError(message)


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def write_new(path,value):
    path=Path(path)
    require(not path.exists(),'preserve previous artifact: '+str(path))
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def main():
    corrected,groups,guards=preflight()
    selection_path=HERE/'local-work/fingerprint-audit-selection.json'
    require(sha(selection_path)=='d268505f9dce785c6439ee61505bba1627209771a66382eafa846be53d38c9fa','audit sample changed')
    selected=read(selection_path)['selected_queries'][0]
    qi=selected['index'];ci=selected['candidate_indices'][0];pid=selected['pids'][0]
    require(ci==0 and groups[qi]['pids'][ci]==pid,'preselected candidate changed')
    bank=HERE/'local-work/bank-v1'
    require(sha(bank/'feature-freeze.json')==read(selection_path)['bank_freeze_sha256'],'bank freeze changed')
    controls=read(HERE/'layered-controls.json')
    for name,digest in controls['sources'].items():require(sha(HERE/name)==digest,'layer controls stale '+name)
    sources={name:sha(HERE/name) for name in ('layered.py','test_layered.py','layered_controls.py','export_layered_demo.py')}
    output=HERE/'local-work/layered-demo'
    freeze=dict(selection_sha256=sha(selection_path),query_index=qi,candidate_index=ci,candidate_pid=pid,
                source_files=sources,controls_sha256=sha(HERE/'layered-controls.json'),guards=guards,
                scope='first preselected audit candidate, every common spectrum, all four stored assignments',
                no_new_ranker=True,no_labels_used=True,selection_before_trace_read=True)
    freeze_path=output/'freeze.json'
    write_new(freeze_path,freeze)
    trace=OLD/'cache/full/queries'/f'{qi:04d}.jsonl.gz'
    energy=OLD/'energy-v2/cache/full/queries'/f'{qi:04d}.npz'
    record=corrected['records'][qi]
    require(sha(trace)==selected['trace_sha256'] and sha(energy)==record['features_sha256'],'saved inputs changed')
    with np.load(energy,allow_pickle=False) as values:
        strata=values['strata'].tolist();row_ids=values['row_ids'].tolist()
        offsets=values['raw_energy_offsets'];rawvalues=values['raw_energy_values']
        energies=[rawvalues[offsets[i]:offsets[i+1]].tolist() for i in range(len(row_ids))]
    observations=[]
    with gzip.open(trace,'rt',encoding='utf-8') as stream:
        header=json.loads(next(stream))
        validate_header(header,record,groups[qi]['pids'],row_ids,strata)
        peaks={r['source_index']:r for r in header['spectra']}
        for sj,si in enumerate(selected['common_indices']):
            item=json.loads(next(stream))
            require(item['candidate_index']==ci and item['pid']==pid and item['source_index']==si,'trace alignment')
            payload=json.dumps(item['graph'],sort_keys=True,separators=(',',':')).encode()
            require(hashlib.sha256(payload).hexdigest()==item['graph_sha256'],'original graph hash changed')
            observations.append(dict(spectrum_id=row_ids[sj],source_index=si,stratum=strata[sj],raw_energy=energies[sj],
                prepared_mz=peaks[si]['mz'],prepared_intensity=peaks[si]['intensity'],graph=item['graph'],results=item['results']))
    provenance=dict(trace_sha256=sha(trace),energy_features_sha256=sha(energy),export_freeze_sha256=sha(freeze_path),
                    graph_source='unchanged saved F3 graphs, before no_edges variant derivation',
                    evidence_scope='opened development sample only; no answer identity consulted')
    obj=build_layered(pid,observations,provenance)
    restored=loads(dumps(obj))
    require(restored==obj,'serialized object roundtrip differs')
    require(json.dumps(reconstruct_observations(restored),sort_keys=True)==json.dumps(observations,sort_keys=True),
            'supplied graph/peak/result reconstruction differs')
    views={method:tensor_view(obj,method) for method in METHODS}
    common=views['greedy']
    for method,view in views.items():
        for key in ('candidate_id','spectrum_ids','tokens','graph_available_mask','measurement_available_mask'):
            require(view[key]==common[key],'method evidence axes differ')
        if method=='no_edges':
            require(not view['allowed_parent']['indices'] and not view['selected_parent_mass']['indices'],
                    'removed graph variant retained relationships')
    evidence_path=output/'evidence.json'
    require(not evidence_path.exists(),'preserve prior evidence')
    evidence_path.write_text(dumps(obj),encoding='utf-8')
    write_new(output/'tensor-views.json',views)
    pairs=comparability(obj);write_new(output/'comparability.json',pairs)
    for name,digest in sources.items():require(sha(HERE/name)==digest,'source changed during export')
    receipt=dict(pass_all=True,scope='one preselected development candidate; structural export only',
        query_index=qi,candidate_index=ci,spectra=len(observations),
        original_nodes=sum(len(r['graph']['nodes']) for r in observations),
        original_parent_links=sum(len(n['parents']) for r in observations for n in r['graph']['nodes']),
        token_count=len(common['tokens']),
        sparse_views={method:{name:dict(shape=view[name]['shape'],nonzero_coordinates=len(view[name]['indices']))
                             for name in ('selected_mass','root_mass','selected_parent_mass','allowed_parent')}
                      for method,view in views.items()},
        original_graphs_preserved=True,no_edges_distinct_variant=True,all_methods_same_authoritative_evidence=True,
        supplied_records_reconstructed=True,json_roundtrip_exact=True,
        graph_available_count=sum(common['graph_available_mask']),measurement_available_count=sum(common['measurement_available_mask']),
        metadata_pair_count=len(pairs['metadata_pairs']),graph_pair_count=len(pairs['graph_pairs']),energy_pair_count=len(pairs['energy_pairs']),
        artifacts={path.name:sha(path) for path in (freeze_path,evidence_path,output/'tensor-views.json',output/'comparability.json')},
        source_files=sources,controls_sha256=sha(HERE/'layered-controls.json'),
        no_fresh_holdout_measurements_read=True,no_new_ranker=True,no_label_comparisons=True,
        limits=['Sparse token tensors are derived views; full node tables remain authoritative for peak exclusivity.',
                'Integrity seal detects edits; it is not authentication.',
                'This export does not establish learned geometry or prediction improvement.',
                'Lossless means supplied graph/measurement/result semantics, not raw acquisition or future schema fields.'])
    write_new(HERE/'layered-demo.json',receipt)
    print(json.dumps(receipt,indent=2),flush=True)


if __name__=='__main__':main()
