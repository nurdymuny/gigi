"""Actual isolated source removals for common-query fallback and bank guards."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
SOURCE=HERE/'bank.py'

def run(cwd,target='test_bank'):
    result=subprocess.run([sys.executable,'-B','-m','unittest','-v',target],cwd=cwd,capture_output=True,text=True)
    return dict(exit_code=result.returncode,output=result.stdout+result.stderr)

def main():
    baseline=run(HERE);assert baseline['exit_code']==0,baseline
    original=SOURCE.read_text(encoding='utf-8')
    definitions={
        'accept_partial_certification':('certified.all())','certified.any())','test_failed_candidate_disables_entire_query'),
        'allow_unattempted_certificate':("require(np.all(~certified|attempted),'unattempted candidate cannot certify')",'pass','test_unattempted_cannot_certify'),
        'continue_after_failed_candidate':("require(not len(failed) or not attempted[int(failed[0])+1:].any(),'solves continued after common fallback')",'pass','test_attempts_must_be_prefix_and_stop_after_failure'),
        'drop_full_candidate_shape_guard':("require(all(np.asarray(v).shape==(count,) for v in arrays.values()),'full candidate layout differs')",'pass','test_all_full_candidates_required'),
        'allow_nonfinite_score':("require(all(np.isfinite(arrays[m]).all() for m in METHODS),'nonfinite candidate score')",'pass','test_nonfinite_is_not_a_score'),
        'admit_no_measurement_pairs':("r['pair_count']>0 and r['candidates']>0","r['candidates']>0",'test_pilot_uses_metadata_only_and_all_nodes_later'),
        'ignore_source_digest':("require(actual==expected,'frozen digest differs')",'pass','test_source_digest_mismatch_refused'),
        'accept_contradicted_certificate':("if oracle['certified'] and oracle['score']<max(lower_bounds)-1e-8:",
            "if False and oracle['certified'] and oracle['score']<max(lower_bounds)-1e-8:",
            'test_false_certificate_is_unavailable_not_accepted_or_fabricated'),
        'ignore_separable_feasible_witness':('lower_bounds.append(known_feasible_score)','pass',
            'test_separable_feasible_lower_bound_also_refuses_false_certificate'),
    }
    mutants={}
    for name,(old,new,target) in definitions.items():
        assert old in original,name
        directory=HERE/'local-work/bank-mutations'/name;directory.mkdir(parents=True,exist_ok=True)
        changed=original.replace(old,new,1)
        (directory/'bank.py').write_text(changed,encoding='utf-8')
        (directory/'test_bank.py').write_bytes((HERE/'test_bank.py').read_bytes())
        (directory/'joint.py').write_bytes((HERE/'joint.py').read_bytes())
        outcome=run(directory,'test_bank.BankTests.'+target)
        outcome.update(killed=outcome['exit_code']!=0 and 'FAIL:' in outcome['output'] and 'AssertionError' in outcome['output'],
            target=target,mutant_source_sha256=hashlib.sha256(changed.encode()).hexdigest())
        assert outcome['killed'],(name,outcome)
        mutants[name]=outcome
    restored=run(HERE);assert restored['exit_code']==0,restored
    receipt=dict(baseline_pass=True,restored_pass=True,test_count=11,mutants=mutants,baseline=baseline,restored=restored,
        sources={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ('bank.py','test_bank.py','bank_controls.py','joint.py')},
        initial_red='test_bank imported before bank.py existed; ModuleNotFoundError observed, then eight tests green',
        no_measurements_read=True,isolated_actual_source_mutations=True)
    (HERE/'bank-controls.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print('11 bank tests green; all9 source mutants caught; restored green.')

if __name__=='__main__':main()
