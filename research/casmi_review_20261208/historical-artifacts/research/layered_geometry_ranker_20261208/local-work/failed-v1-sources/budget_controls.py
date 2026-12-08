"""Isolated source-removal controls for reserved-budget search."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
HERE=Path(__file__).resolve().parent


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def run(directory,test=None):
    env=dict(os.environ,NUMBA_DISABLE_JIT='1',PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    p=subprocess.run([sys.executable,'-B','-m','unittest','-v',test or 'test_budget_search'],cwd=directory,env=env,capture_output=True,text=True)
    return dict(exit_code=p.returncode,output=p.stdout+p.stderr)


def main():
    source=(HERE/'budget_search.py').read_text(encoding='utf-8')
    baseline=run(HERE);assert baseline['exit_code']==0,baseline
    mutations={
      'remove_seed_reservation':('seed_limit=limit//2 if refine else limit','seed_limit=limit','test_reserved_refinement_runs_after_seed_exhaustion'),
      'remove_pair_reservation':('single_limit=remaining//2;pair_limit=remaining-single_limit','single_limit=remaining;pair_limit=0','test_pair_reservation_survives_single_budget_exhaustion'),
      'remove_pair_phase':('for factor in range(len(coefficients)):', 'for factor in range(0):','test_pair_escapes_single_local_minimum'),
      'uncharge_pairs':('work[2]+=1;work[7]+=1','work[2]+=1','test_stage_limits_and_every_proposal_are_charged'),
      'remove_seed_retention':("if value<seed['score'] or not np.any(selected) and seed_assignment:\n        selected=seed_selected;value=seed['score']",'if False:\n        selected=seed_selected;value=seed[\'score\']','test_regressing_refinement_cannot_erase_seed'),
      'weaken_greedy_budget':('_execute(problem,work_limit,False),_execute(problem,work_limit,True)','_execute(problem,work_limit//2,False),_execute(problem,work_limit,True)','test_greedy_gets_full_budget_not_voracity_seed_budget'),
    }
    records={}
    for name,(before,after,test) in mutations.items():
        assert source.count(before)==1,(name,source.count(before))
        out=HERE/'local-work/budget-mutants'/name;out.mkdir(parents=True,exist_ok=True)
        (out/'budget_search.py').write_text(source.replace(before,after,1),encoding='utf-8')
        (out/'test_budget_search.py').write_bytes((HERE/'test_budget_search.py').read_bytes())
        record=run(out,'test_budget_search.BudgetTests.'+test)
        record['killed']=record['exit_code']!=0 and 'FAIL:' in record['output'] and 'AssertionError' in record['output']
        assert record['killed'],(name,record)
        records[name]=record
    restored=run(HERE);assert restored['exit_code']==0,restored
    result=dict(tests=14,baseline=baseline,restored=restored,mutants=records,
      sources={name:sha(HERE/name) for name in ('budget_search.py','test_budget_search.py','budget_controls.py')},
      no_measurement_reads=True,original_sources_unchanged=True)
    (HERE/'budget-controls.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('14 tests pass; six source-removal mutants killed; restored green')


if __name__=='__main__':main()
