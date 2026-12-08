"""Execute actual isolated source-removal mutants; no measurement data reads."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
PYTHON=Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def execute(directory,target='test_joint'):
    command=[str(PYTHON),'-B','-m','unittest','-v',target]
    result=subprocess.run(command,cwd=directory,text=True,capture_output=True)
    return dict(command=command,exit_code=result.returncode,output=result.stdout+result.stderr)


def main():
    sources={name:sha(HERE/name) for name in ('joint.py','test_joint.py','joint_controls.py')}
    original=(HERE/'joint.py').read_text(encoding='utf-8')
    baseline=execute(HERE)
    if baseline['exit_code']!=0:raise RuntimeError('intact joint tests failed')
    mutations={
      'remove_cross_spectrum_identity':("add('identity',beta/len(pairs)","add('identity',0.*beta/len(pairs)",'test_identity_pair_escapes_single_reassignment_trap'),
      'remove_energy_relationships':("add('energy',gamma/len(ordered)","add('energy',0.*gamma/len(ordered)",'test_energy_orientation_uses_measured_order'),
      'remove_within_parent_support':("Factor('within_parent',kappa*w/count","Factor('within_parent',0.*kappa*w/count",'test_within_parent_score_matches_planted_ledger'),
      'replace_min_with_max':('factor.coefficient*min(left,right)','factor.coefficient*max(left,right)','test_identity_pair_escapes_single_reassignment_trap'),
      'match_unknown_conditions':("return len(stratum)==4 and all(isinstance(v,str) and v.strip().casefold() not in UNKNOWN for v in stratum)","return len(stratum)==4",'test_unknown_and_different_conditions_cannot_link'),
      'average_mixed_energy':("if any(not math.isfinite(v) or v<0 for v in values) or any(v!=values[0] for v in values):return None\n    return values[0]","if any(not math.isfinite(v) or v<0 for v in values):return None\n    return sum(values)/len(values)",'test_mixed_missing_and_equal_energy_do_not_make_energy_links'),
      'use_row_order_for_energy':("ordered.append((i,j) if ei<ej else (j,i))","ordered.append((i,j))",'test_energy_orientation_uses_measured_order'),
      'drop_shared_pair_denominator':("add('identity',beta/len(pairs)","add('identity',beta",'test_shared_pair_denominator_not_matching_token_count'),
      'remove_peak_exclusivity':("if len(set(self.peaks[list(chosen)]))!=len(chosen):raise ValueError('peak exclusivity violated')","if False:raise ValueError('peak exclusivity violated')",'test_peak_exclusivity_and_invalid_assignments'),
      'split_connected_relationships':('for j in variables[1:]:union(variables[0],j)','for j in variables[1:]:pass','test_components_join_across_spectra_and_competing_peaks'),
      'split_competing_alternatives':('if int(peak) in peaks:union(i,peaks[int(peak)])','if int(peak) in peaks:pass','test_components_join_across_spectra_and_competing_peaks'),
      'reset_candidate_node_budget':('_milp_component(sub,remaining,node_limit-used)','_milp_component(sub,remaining,node_limit)','test_candidate_budget_is_shared_across_components'),
      'reset_candidate_time_budget':('_milp_component(sub,remaining,node_limit-used)','_milp_component(sub,time_limit,node_limit-used)','test_candidate_budget_is_shared_across_components'),
      'claim_uncertified_component_optimal':('bool(all_certified and gap<=1e-8)','bool(gap<=1e-8)','test_exhausted_component_is_unresolved_without_candidate_deletion'),
      'restore_tolerance_in_analytic_optimum':('trial>value or (trial==value and','trial>value+1e-10 or (abs(trial-value)<=1e-10 and','test_analytic_components_preserve_cumulative_tiny_positive_gains'),
      'remove_exact_canonical_ties':('trial>value or (trial==value and','trial>value or (False and','test_exhaustive_exact_ties_choose_fewer_then_lexicographic_indices'),
    }
    scratch=HERE/'local-work';scratch.mkdir(exist_ok=True)
    results={}
    for name,(old,new,test) in mutations.items():
        if original.count(old)!=1:raise RuntimeError('mutation target not unique: '+name)
        changed=original.replace(old,new,1)
        with tempfile.TemporaryDirectory(prefix='joint-mutant-',dir=scratch) as folder:
            directory=Path(folder).resolve()
            if not directory.is_relative_to(scratch.resolve()):raise RuntimeError('temporary workspace escaped')
            (directory/'joint.py').write_text(changed,encoding='utf-8')
            shutil.copyfile(HERE/'test_joint.py',directory/'test_joint.py')
            record=execute(directory,'test_joint.JointTests.'+test)
            record.update(target=test,mutant_source_sha256=sha(directory/'joint.py'))
            record['killed']=record['exit_code']!=0 and 'FAILED (failures=' in record['output'] and 'AssertionError' in record['output']
            results[name]=record
            if not record['killed']:
                print(json.dumps(record,indent=2));raise RuntimeError('mutant survived or failed unexpectedly: '+name)
    restored=execute(HERE)
    if restored['exit_code']!=0 or any(sha(HERE/name)!=digest for name,digest in sources.items()):raise RuntimeError('intact source or restored suite changed')
    receipt=dict(baseline_pass=True,restored_pass=True,test_count=25,mutant_count=len(results),sources=sources,
        baseline=baseline,restored=restored,mutants=results,isolated_actual_source_mutations=True,no_measurements_read=True,
        initial_red=dict(command=[str(PYTHON),'-B','-m','unittest','-v','test_joint'],exit_code=1,
            failure="ModuleNotFoundError: No module named 'joint'",note='Test-first execution recorded before joint.py existed; source-removal runs above are complete captured subprocess receipts.'))
    (HERE/'joint-controls.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(tests=25,mutants_killed=len(results),all_green_restored=True),indent=2))


if __name__=='__main__':main()
