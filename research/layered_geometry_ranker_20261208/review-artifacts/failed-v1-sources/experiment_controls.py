"""Isolated source-removal gates for the nested ranking experiment.

Runs synthetic contract tests only. No real measurements, fitting, GPU work,
holdout inputs or original source mutations occur.
"""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import sys

HERE=Path(__file__).resolve().parent
SOURCE='rank_experiment.py'
TESTS='test_rank_experiment.py'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(directory,test=None):
    directory=Path(directory).resolve()
    module='test_rank_experiment'
    if test:module+='.'+'ExperimentContract.'+test
    # Verify import location, so a stray PYTHONPATH cannot hide the mutant.
    code=("import pathlib,sys,unittest,rank_experiment; "
          "assert pathlib.Path(rank_experiment.__file__).resolve() == pathlib.Path.cwd()/'rank_experiment.py'; "
          f"suite=unittest.defaultTestLoader.loadTestsFromName({module!r}); "
          "result=unittest.TextTestRunner(verbosity=2).run(suite); "
          "sys.exit(not result.wasSuccessful())")
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
    result=subprocess.run([sys.executable,'-B','-c',code],cwd=directory,env=env,
                          capture_output=True,text=True,timeout=120)
    return dict(exit_code=result.returncode,output=result.stdout+result.stderr)


def main():
    pinned={name:sha(HERE/name) for name in (SOURCE,TESTS,'experiment_controls.py')}
    source=(HERE/SOURCE).read_text(encoding='utf-8')
    tests=(HERE/TESTS).read_bytes()
    baseline=execute(HERE)
    (HERE/'experiment-baseline.log').write_text(baseline['output'],encoding='utf-8')
    assert baseline['exit_code']==0,baseline
    test_count=int(re.search(r'Ran (\d+) tests?',baseline['output']).group(1))
    changes={
        'remove_exact_zero_fallback':(
            'if epoch==0:result[indices]=reference[indices]',
            'if epoch==0:result[indices]=candidate[indices]',
            'test_zero_uses_exact_reference_scores'),
        'allow_inner_outer_contamination':(
            "require(set(stages['inner']['training_ids'])|set(stages['inner']['external_ids'])==set(stages['outer']['training_ids']),",
            'require(True,',
            'test_nested_roles_are_exact'),
        'allow_training_external_overlap':(
            "require(not set(training)&set(external),'training and external overlap')",
            "require(True,'training and external overlap')",
            'test_nested_roles_are_exact'),
        'remove_partition_coverage':(
            "require(len(values)==count and set(values)==set(range(count)),'external folds must cover each query exactly once')",
            "require(True,'external folds must cover each query exactly once')",
            'test_external_partition_must_cover_each_query_once'),
        'remove_provenance_hash_binding':(
            "require(sha(path)==digest,f'Frozen source/input changed: {path}')",
            "require(True,f'Frozen source/input changed: {path}')",
            'test_binding_refuses_a_changed_input'),
        'trust_mutable_query_receipt_instead_of_frozen_census':(
            "expected=records[qi];path=directory/'queries'/f'{qi:04d}.npz'",
            "expected=records[qi];path=directory/'queries'/f'{qi:04d}.npz';expected=read(path.with_suffix('.json'))",
            'test_joint_tensor_and_receipt_replacement_cannot_escape_census'),
        'allow_changed_resume_roles':(
            "require(saved['training_ids']==roles['training_ids'] and saved['validation_ids']==roles['external_ids'],'resumed inner roles changed')",
            "require(True,'resumed inner roles changed')",
            'test_resume_cannot_change_roles_or_selected_epoch'),
        'allow_unjustified_resume_checkpoint':(
            "require(saved['selected_epoch']==choose_epoch(values),'resumed epoch does not follow frozen selection rule')",
            "require(True,'resumed epoch does not follow frozen selection rule')",
            'test_resume_cannot_change_roles_or_selected_epoch'),
        'allow_resume_method_relabelling':(
            "require(record['fold']==fold and record['method']==method,'checkpoint fold or method was relabelled')",
            "require(record['fold']==fold,'checkpoint fold or method was relabelled')",
            'test_method_and_fold_cannot_be_relabelled_on_resume'),
        'allow_resume_fold_relabelling':(
            "require(record['fold']==fold and record['method']==method,'checkpoint fold or method was relabelled')",
            "require(record['method']==method,'checkpoint fold or method was relabelled')",
            'test_method_and_fold_cannot_be_relabelled_on_resume'),
        'drop_missing_answers_from_denominator':(
            "result['rr'].append(1/rank if rank is not None and rank<=25 else 0.)",
            "if rank is not None:result['rr'].append(1/rank if rank<=25 else 0.)",
            'test_missing_answer_and_empty_query_remain_in_denominator'),
        'prefer_later_checkpoint_on_ties':(
            "return max(values,key=lambda epoch:(values[epoch],-epoch))",
            "return max(values,key=lambda epoch:(values[epoch],epoch))",
            'test_zero_wins_exact_validation_tie'),
        'equate_score_motion_and_order_motion':(
            "changed_full_orders=sum(a!=b for a,b in zip(left['orders'],right['orders']))",
            'changed_full_orders=int(changed)',
            'test_score_and_true_rank_motion_are_distinct'),
        'erase_true_rank_motion':(
            "changed_true_ranks=sum(a!=b for a,b in zip(left['ranks'],right['ranks']))",
            'changed_true_ranks=0',
            'test_score_and_true_rank_motion_are_distinct'),
        'erase_score_motion':(
            'changed_score_queries=int(changed)',
            'changed_score_queries=0',
            'test_score_and_true_rank_motion_are_distinct'),
    }
    mutants={}
    for name,(before,after,test) in changes.items():
        assert source.count(before)==1,(name,source.count(before))
        directory=HERE/'local-work/experiment-mutants'/name
        directory.mkdir(parents=True,exist_ok=True)
        mutated=source.replace(before,after,1)
        # A malformed mutation is not a killed mechanism.
        compile(mutated,str(directory/SOURCE),'exec')
        (directory/SOURCE).write_text(mutated,encoding='utf-8')
        (directory/TESTS).write_bytes(tests)
        result=execute(directory,test)
        result.update(test=test,removed=before,replacement=after,
                      mutant_sha256=sha(directory/SOURCE),mutant_directory=str(directory))
        result['killed']=(result['exit_code']!=0 and 'FAIL: '+test in result['output']
                          and 'AssertionError' in result['output'] and 'ERROR:' not in result['output'])
        (HERE/f'experiment-mutant-{name}.log').write_text(result['output'],encoding='utf-8')
        assert result['killed'],(name,result)
        mutants[name]=result
    restored=execute(HERE)
    (HERE/'experiment-restored.log').write_text(restored['output'],encoding='utf-8')
    assert restored['exit_code']==0,restored
    assert pinned=={name:sha(HERE/name) for name in pinned},'Source changed during control execution'
    result=dict(schema=1,baseline_pass=True,restored_pass=True,baseline=baseline,restored=restored,
                mutants=mutants,sources=pinned,tests=test_count,source_removals=len(mutants),
                no_real_measurements_read=True,no_fitting=True,fresh_holdout_sealed=True,
                original_sources_unchanged=True,
                limits='Synthetic orchestrator contract gates; not a full real-data training replay.')
    target=HERE/'experiment-controls.json';temporary=target.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');os.replace(temporary,target)
    print(json.dumps(dict(baseline_pass=True,restored_pass=True,tests=test_count,
                         mutants_killed=len(mutants),sources=pinned,receipt_sha256=sha(target)),indent=2))


if __name__=='__main__':main()
