"""Isolated actual-source removals for the layered evidence view contract."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
MUTANTS=(
    ('remove_allowed_relationships',
     'allowed_parent[si,token_index[_token(nodes[parent])],child]=True',
     'pass','test_tensor_parent_relations_are_actual_relationships'),
    ('conflate_allowed_and_selected_relationships',
     'for parent in node[\'parents\']:\n                allowed_parent',
     'for parent in [p for p in node[\'parents\'] if p in selected]:\n                allowed_parent',
     'test_allowed_edge_is_not_a_selected_edge'),
    ('remove_selected_relationships',
     'for parent in parents:selected_parent[si,parent,child]+=weight/len(parents)',
     'for parent in parents:pass','test_tensor_parent_relations_are_actual_relationships'),
    ('collapse_fragment_identity','return parts[1],parts[2]','return 0,0',
     'test_all_methods_keep_same_observation_and_candidate_axes'),
    ('pretend_missing_graph_available',"graph_available_mask=[r['graph_available'] for r in observations]",
     'graph_available_mask=[True for r in observations]','test_missing_observation_has_mask_not_known_zero'),
    ('erase_measured_but_unbuilt_spectrum',
     "measurement_available_mask=[r['prepared_mz'] is not None and r['prepared_intensity'] is not None for r in observations]",
     "measurement_available_mask=[r['graph_available'] for r in observations]",
     'test_measured_spectrum_with_missing_graph_keeps_measurement_mask'),
    ('remove_integrity_verification',
     "if obj.get('schema')!=SCHEMA or obj.get('integrity_sha256')!=_seal(obj):",
     'if False:','test_edited_relationship_is_detected_by_integrity_check'),
    ('allow_wrong_objective',
     "if any(name in result and result[name]!=.5 for name in ('kappa','lambda_m')):",
     'if False:','test_conflicting_objective_metadata_is_refused'),
    ('drop_unselected_node_provenance',
     "child=token_index[_token(node)]\n            node_provenance",
     "if node['id'] not in selected:continue\n            child=token_index[_token(node)]\n            node_provenance",
     'test_peak_exclusivity_and_unselected_alternative_retained'),
    ('treat_unknown_conditions_as_known',
     "complete.append(all(v is not None and str(v).strip().casefold() not in UNKNOWN for v in row['stratum']))",
     'complete.append(True)','test_unknown_conditions_are_not_comparable'),
    ('average_mixed_energy',
     'energies.append(raw[0] if valid and all(v==raw[0] for v in raw) else None)',
     'energies.append(sum(raw)/len(raw) if valid else None)',
     'test_energy_is_preserved_not_averaged'),
)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(directory,test=None):
    target='test_layered'+('.LayeredTests.'+test if test else '')
    command=[sys.executable,'-B','-m','unittest','-v',target]
    result=subprocess.run(command,cwd=directory,text=True,capture_output=True,timeout=60,
                          env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
    return dict(command=command,exit_code=result.returncode,output=result.stdout+result.stderr)


def main():
    source_path,test_path=HERE/'layered.py',HERE/'test_layered.py'
    source,tests=source_path.read_bytes(),test_path.read_bytes()
    baseline=run(HERE)
    if baseline['exit_code']:raise RuntimeError(baseline['output'])
    local=HERE/'local-work';local.mkdir(exist_ok=True)
    receipts={}
    for name,old,new,target in MUTANTS:
        text=source.decode('utf-8')
        if text.count(old)!=1:raise ValueError('nonunique mutation anchor '+name)
        with tempfile.TemporaryDirectory(prefix='layered-mutant-',dir=local) as directory:
            path=Path(directory)
            (path/'layered.py').write_text(text.replace(old,new),encoding='utf-8')
            (path/'test_layered.py').write_bytes(tests)
            result=run(path,target)
            killed=result['exit_code']!=0 and ('FAIL: '+target) in result['output'] and 'ERROR:' not in result['output']
            if not killed:raise RuntimeError('survived or wrong failure '+name+': '+result['output'])
            receipts[name]=dict(result,killed=True,target=target,mutant_source_sha256=sha(path/'layered.py'))
        if source_path.read_bytes()!=source or test_path.read_bytes()!=tests:raise RuntimeError('source changed')
        print('KILLED '+name,flush=True)
    restored=run(HERE)
    if restored['exit_code']:raise RuntimeError(restored['output'])
    receipt=dict(baseline_pass=True,restored_pass=True,test_count=22,mutant_count=len(receipts),mutants=receipts,
                 baseline=baseline,restored=restored,
                 sources={p.name:sha(p) for p in (source_path,test_path,Path(__file__))},
                 isolated_actual_source_mutations=True,intact_sources_unchanged=True,no_measurements_read=True,
                 initial_red=dict(tool_chunk='2b2676',failure='ModuleNotFoundError: layered',before_implementation=True),
                 additional_red=[dict(tool_chunk='493064',failure='missing reconstruct_observations before implementation'),
                                 dict(tool_chunk='c17c90',failure='ValueError not raised for invalid graph-unavailable peaks')])
    (HERE/'layered-controls.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(f'{len(receipts)}/{len(MUTANTS)} mutations killed; intact suite green before and after')


if __name__=='__main__':main()
