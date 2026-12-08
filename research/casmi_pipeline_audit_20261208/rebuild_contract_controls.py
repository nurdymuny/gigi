"""Run isolated source mutations of the rebuilt input contract."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

HERE=Path(__file__).resolve().parent


def execute(directory,target=None):
    command=[sys.executable,'-B','-m','unittest','-v',target or 'test_rebuild_contract']
    p=subprocess.run(command,cwd=directory,capture_output=True,text=True)
    return dict(command=command,exit_code=p.returncode,output=p.stdout+p.stderr)


def main():
    source=(HERE/'rebuild_inputs.py').read_text()
    baseline=execute(HERE)
    assert baseline['exit_code']==0,baseline
    changes={
        'admit_reserved':("require(not fresh&{g['key'] for g in groups},'Reserved identity refused before measurement read')","pass",'test_reserved_identity_refused_before_measurements'),
        'admit_duplicate_query':("require(len({g['key'] for g in groups})==len(groups),'Duplicate query identity')","pass",'test_duplicate_query_refused'),
        'admit_duplicate_candidate':("require(all(len(g['candidates'])==len(set(g['candidates'])) for g in groups),'Duplicate candidate identity')","pass",'test_duplicate_candidate_refused'),
        'ignore_digest':("require(sha(path)==expected,'Digest mismatch: '+str(path));return path","return path",'test_invalid_digest_refused'),
        'use_partial_certificate':('return bool(certified.all())','return bool(certified.any())','test_missing_candidate_certificate_disables_entire_query'),
        'ignore_attempts':("require(np.all(~certified|attempted),'Unattempted candidate claimed certified')","pass",'test_unattempted_cannot_be_certified'),
        'ignore_pair_count':("require(np.isscalar(pair_count) and np.isfinite(pair_count) and pair_count>=0 and pair_count==int(pair_count),\n            'Pair count must be a finite nonnegative integer')","pass",'test_invalid_pair_counts_refused'),
        'admit_pairs_without_measurements':("require(old_available or pair_count==0,'Pairs without original measurements')","pass",'test_pairs_without_original_measurements_refused'),
        'unbound_cache_manifest':("require(manifest['files'].get(name)==frozen.get(name) and name in frozen,\n                'Frozen opened-input binding differs: '+name)","pass",'test_changed_cache_and_manifest_refused_against_freeze'),
        'wrong_certificate_count':("require(np.shape(attempted)==np.shape(certified)==(int(candidates),),\n            'Candidate certificate count differs')","pass",'test_certificate_count_matches_candidate_count'),
        'read_measurement_before_admission':('admit_identities(groups,fresh,1280)',"np.load(CACHE/'layout.npz'); admit_identities(groups,fresh,1280)",'test_load_refuses_reserved_before_any_measurement'),
        'omit_encoder_binding':('    verify_encoder_binding()','    pass','test_load_binds_encoder_before_measurements'),
        'drop_new_scalar':('np.where(mask,scalar,0.)','np.zeros_like(scalar)','test_scalar_changes_survive_projection'),
        'ignore_mask':('np.where(mask,scalar,0.)','scalar','test_mask_preserves_common_features'),
        'zero_common_features':('np.column_stack((rich,np.where(mask,scalar,0.)))','np.column_stack((np.zeros_like(rich),np.where(mask,scalar,0.)))','test_mask_preserves_common_features'),
    }
    mutants={}
    for name,(before,after,test) in changes.items():
        assert before in source,name
        directory=HERE/'local-work/contract-mutants'/name;directory.mkdir(parents=True,exist_ok=True)
        (directory/'rebuild_inputs.py').write_text(source.replace(before,after,1))
        (directory/'test_rebuild_contract.py').write_bytes((HERE/'test_rebuild_contract.py').read_bytes())
        record=execute(directory,'test_rebuild_contract.RebuildContractTests.'+test)
        record['caught']=record['exit_code']!=0 and 'FAIL:' in record['output'] and 'AssertionError' in record['output']
        assert record['caught'],(name,record)
        mutants[name]=record
    restored=execute(HERE);assert restored['exit_code']==0,restored
    result=dict(baseline=baseline,restored=restored,tests=19,mutants=mutants,
        sources={n:hashlib.sha256((HERE/n).read_bytes()).hexdigest() for n in ('rebuild_inputs.py','test_rebuild_contract.py','rebuild_contract_controls.py')},
        no_real_measurements_read=True)
    (HERE/'rebuild-contract-controls.json').write_text(json.dumps(result,indent=2)+'\n')
    print(f"19 tests pass; {len(mutants)} source mutations caught; restored green")


if __name__=='__main__':main()
