"""Real-case regression: re-enabling bad presolve must invalidate the bound."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
PYTHON=Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def execute(folder):
    command=[str(PYTHON),'-B','-m','unittest','-v','test_certificate_regression']
    result=subprocess.run(command,cwd=folder,text=True,capture_output=True)
    return dict(command=command,exit_code=result.returncode,output=result.stdout+result.stderr)


def main():
    sources={name:sha(HERE/name) for name in ('joint.py','test_certificate_regression.py','certificate_controls.py','audit_joint.py',
        'extract_certificate_fixture.py','certificate-fixture-manifest.json')}
    baseline=execute(HERE)
    if baseline['exit_code']!=0:raise RuntimeError('repaired certificate regression failed')
    original=(HERE/'joint.py').read_text(encoding='utf-8')
    if original.count('PRESOLVE=False')!=1:raise RuntimeError('repair target changed')
    scratch=HERE/'local-work'
    with tempfile.TemporaryDirectory(prefix='certificate-mutant-',dir=scratch) as folder:
        directory=Path(folder).resolve()
        if not directory.is_relative_to(scratch.resolve()):raise RuntimeError('temporary workspace escaped')
        (directory/'joint.py').write_text(original.replace('PRESOLVE=False','PRESOLVE=True',1),encoding='utf-8')
        for name in ('test_certificate_regression.py','audit_joint.py','certificate-fixture-manifest.json'):shutil.copyfile(HERE/name,directory/name)
        mutant=execute(directory)
        mutant.update(mutant_source_sha256=sha(directory/'joint.py'),
            killed=mutant['exit_code']!=0 and 'FAILED (failures=1)' in mutant['output'] and 'not greater than or equal to' in mutant['output'])
    if not mutant['killed']:raise RuntimeError('bad presolve survived or failed unexpectedly: '+json.dumps(mutant))
    restored=execute(HERE)
    if restored['exit_code']!=0 or any(sha(HERE/name)!=digest for name,digest in sources.items()):raise RuntimeError('restored regression or intact sources changed')
    incident=HERE/'local-work/certification-incident'
    report=dict(baseline_pass=True,restored_pass=True,test_count=1,mutant_count=1,sources=sources,baseline=baseline,restored=restored,
        mutants={'reenable_invalidating_presolve':mutant},
        fixture_sha256=sha(incident/'case.json'),v1_reproduction_sha256=sha(incident/'v1-reproduction.json'),
        solver_variants_sha256=sha(incident/'solver-variants.json'),initial_red_sha256=sha(HERE/'certificate-regression-first-red.txt'),
        objective_and_budget_unchanged=True,no_ranking_labels_or_metrics_used=True,private_fixture_not_embedded=True,
        scope='known feasible assignment cannot exceed claimed bound; stored development incident, no new cohort')
    (HERE/'certificate-controls.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(test_count=1,mutants_killed=1,restored_green=True),indent=2))


if __name__=='__main__':main()
