"""Run actual isolated source mutants against planted joint-search assertions."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def execute(directory,target=None):
    command=[sys.executable,'-B','-m','unittest','-v',target or 'test_search']
    environment=os.environ.copy()
    environment['NUMBA_CACHE_DIR']=str(directory/'numba-cache')
    start=time.perf_counter()
    output=subprocess.run(command,cwd=directory,env=environment,text=True,capture_output=True,timeout=120)
    return dict(command=command,exit_code=output.returncode,output=output.stdout+output.stderr,
                seconds=time.perf_counter()-start)


def main():
    sources={name:sha(HERE/name) for name in ('search.py','test_search.py','search_controls.py','joint.py')}
    original=(HERE/'search.py').read_text(encoding='utf-8')
    # Targeted source edits change the mechanism itself, not the expected answer.
    mutants={
        'remove_pair_proposals':('for factor in range(len(coefficients)):', 'for factor in range(0):',
                                'test_single_swaps_cannot_escape_but_joint_move_does'),
        'remove_pair_rank_reversal':('for factor in range(len(coefficients)):', 'for factor in range(0):',
                                   'test_candidate_ranking_reverses_only_with_joint_relationship'),
        'remove_single_reassignment':('for node in range(n):','for node in range(0):',
                                     'test_single_replacement_is_a_real_search_mechanism'),
        'erase_shared_greedy_charge':('if not work[6]:\n        value=_refine',
                                    'work[0]=0;work[7]=0\n    if not work[6]:\n        value=_refine',
                                    'test_shared_greedy_work_is_charged_to_voracity'),
        'do_not_charge_pairs':('work[2]+=1;work[7]+=1','work[2]+=1',
                              'test_pair_evaluation_costs_the_same_budget_unit'),
        'accept_zero_gain_moves':('EPS = 1e-12','EPS = -1e-12','test_zero_gain_moves_are_not_accepted'),
        'truncate_nodes_at_2048':('inverse[order]=np.arange(n)',
                                'order=order[:2048]\n    inverse[order]=np.arange(len(order))',
                                'test_unrelated_dictionary_size_is_not_limited_to_2048'),
        'remove_canonical_tie_order':('order=np.array(sorted(range(n),key=lambda i:problem.node_ids[i]),dtype=np.int64)',
                                      'order=np.arange(n,dtype=np.int64)',
                                      'test_deterministic_ties_use_canonical_node_identifiers'),
        'free_empty_candidate':('work[0]=1;work[7]=1','work[0]=0;work[7]=0','test_empty_problem'),
    }
    baseline=execute(HERE)
    if baseline['exit_code']!=0:raise AssertionError('intact search tests failed')
    workspace=HERE/'local-work/search-mutants';workspace.mkdir(parents=True,exist_ok=True)
    records={}
    for name,(old,new,test) in mutants.items():
        if old not in original:raise AssertionError('mutant anchor absent: '+name)
        directory=workspace/name
        directory.mkdir(exist_ok=True)
        assert directory.resolve().is_relative_to(workspace.resolve())
        for filename in ('test_search.py','joint.py'):
            (directory/filename).write_bytes((HERE/filename).read_bytes())
        (directory/'search.py').write_text(original.replace(old,new),encoding='utf-8')
        run=execute(directory,'test_search.SearchTests.'+test)
        # Each intended gate must be an assertion failure, not an import/setup error.
        run.update(target=test,mutant_source_sha256=sha(directory/'search.py'),
                   killed=run['exit_code']!=0 and 'FAIL:' in run['output'] and 'AssertionError' in run['output'])
        records[name]=run
        print(name,run['killed'],flush=True)
    restored=execute(HERE)
    if any(sha(HERE/name)!=digest for name,digest in sources.items()):
        raise AssertionError('intact source changed during mutation run')
    record=dict(baseline_pass=baseline['exit_code']==0,restored_pass=restored['exit_code']==0,
        test_count=16,mutant_count=len(records),mutants=records,baseline=baseline,restored=restored,sources=sources,
        isolated_actual_source_mutations=True,compiled_numba_mutations=True,
        intact_sources_unchanged=True,no_measurements_read=True,
        discarded_mutant_attempt='Initial truncation mutation caused a shape-mismatch setup error; revised it to silently omit nodes so the planted late-node assertion, rather than setup, must fail. First receipt retained under local-work.',
        initial_red=dict(exit_code=1,kind='test-first import failure before core implementation',
                         message="ModuleNotFoundError: No module named 'joint'"))
    (HERE/'search-controls.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    if not record['restored_pass'] or not all(x['killed'] for x in records.values()):
        raise AssertionError('one or more actual search mutants survived; receipt preserved')
    print('All search controls killed; intact and restored green.',flush=True)


if __name__=='__main__':main()
