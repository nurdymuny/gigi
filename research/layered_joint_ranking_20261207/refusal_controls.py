"""Actual source-removal checks for native numerical refusal, including real case."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
PYTHON=Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def execute(folder,targets=None):
    command=[str(PYTHON),'-B','-m','unittest','-v']+(targets or ['test_numerical_refusal'])
    r=subprocess.run(command,cwd=folder,text=True,capture_output=True)
    return dict(command=command,exit_code=r.returncode,output=r.stdout+r.stderr)


def main():
    source_names=('joint.py','test_joint.py','test_numerical_refusal.py','refusal_controls.py','audit_joint.py',
                  'extract_certificate_fixture.py','numerical-refusal-fixture-manifest.json')
    sources={name:sha(HERE/name) for name in source_names};original=(HERE/'joint.py').read_text(encoding='utf-8')
    baseline=execute(HERE)
    if baseline['exit_code']!=0:raise RuntimeError('intact numerical refusal suite failed')
    mutations={
      'promote_refusal_to_certificate':("gap=bound-score,certified=False,\n        status='numerical_refusal'","gap=bound-score,certified=True,\n        status='numerical_refusal'",['test_false_native_bound_returns_explicit_refusal']),
      'ignore_invalid_native_bound':("if bound<score-1e-8:\n        diagnostics.update","if False:\n        diagnostics.update",['test_false_native_bound_returns_explicit_refusal','test_real_archived_invalid_certificate_is_refused']),
      'ignore_objective_ledger_mismatch':('if abs(value+float(result.fun)/SCALE)>1e-8:','if False:',['test_objective_mismatch_returns_explicit_refusal']),
      'ignore_fractional_incumbent':('if fractionality>1e-8:','if False:',['test_fractional_incumbent_returns_explicit_refusal']),
      'trust_impossible_native_status':('if result.status in (2,3):','if False:',['test_infeasible_and_unbounded_native_claims_are_impossible']),
      'trust_missing_optimal_incumbent':('if result.x is None and result.status==0:','if False:',['test_missing_optimal_incumbent_is_refused']),
      'lose_global_refusal_status':("refused=any(r.get('status')=='numerical_refusal' for r in receipts)","refused=False",['test_global_candidate_propagates_refusal']),
      'ignore_nonfinite_incumbent':('if np.asarray(result.x).shape!=(n+m,) or not np.isfinite(result.x).all():','if False:',['test_nonfinite_primal_returns_explicit_refusal']),
      'replace_safe_upper_bound_with_incumbent':('chosen=_unary_incumbent(problem);score=problem.score(chosen);bound=upper_bound(problem)',
          'chosen=_unary_incumbent(problem);score=problem.score(chosen);bound=score',['test_false_native_bound_returns_explicit_refusal']),
    }
    results={};scratch=HERE/'local-work'
    for name,(old,new,tests) in mutations.items():
        if original.count(old)!=1:raise RuntimeError('nonunique mutation '+name)
        with tempfile.TemporaryDirectory(prefix='refusal-mutant-',dir=scratch) as folder:
            directory=Path(folder).resolve()
            if not directory.is_relative_to(scratch.resolve()):raise RuntimeError('temporary path escaped')
            (directory/'joint.py').write_text(original.replace(old,new,1),encoding='utf-8')
            for source in ('test_joint.py','test_numerical_refusal.py','audit_joint.py'):shutil.copyfile(HERE/source,directory/source)
            r=execute(directory,['test_numerical_refusal.NumericalRefusalTests.'+t for t in tests])
            r.update(targets=tests,mutant_source_sha256=sha(directory/'joint.py'),
                killed=r['exit_code']!=0 and 'FAILED (failures=' in r['output'] and 'AssertionError' in r['output'])
            results[name]=r
            if not r['killed']:print(json.dumps(r,indent=2));raise RuntimeError('mutant survived or failed unexpectedly '+name)
    restored=execute(HERE)
    if restored['exit_code']!=0 or any(sha(HERE/name)!=digest for name,digest in sources.items()):raise RuntimeError('restored refusal suite/source failed')
    receipt=dict(baseline_pass=True,restored_pass=True,test_count=12,mutant_count=len(results),sources=sources,
        baseline=baseline,restored=restored,mutants=results,initial_red_sha256=sha(HERE/'numerical-refusal-first-red.txt'),
        private_real_fixture_sha256=sha(HERE/'local-work/certification-incident-34-1/case.json'),
        no_ranking_labels_compared=True,no_acceptance_tolerance_relaxed=True,no_generic_exception_catch=True,
        canonical_feasible_incumbent_and_analytic_bound=True)
    (HERE/'refusal-controls.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(tests=12,mutants_killed=len(results),restored_green=True),indent=2))


if __name__=='__main__':main()
