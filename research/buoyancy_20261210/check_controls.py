import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
MUTANTS = [
    ('remove_prior', '    a = s[:, None] + phi[:, None]*beta', '    a = s[:, None] + np.zeros_like(phi[:, None]*beta)', 'test_prior'),
    ('remove_relationships_attraction', '    return k', '    return np.eye(len(k))', 'test_attraction'),
    ('remove_relationships_repulsion', '    return k', '    return np.eye(len(k))', 'test_repulsion'),
    ('remove_equilibrium', '    if not np.any(lam != 0):', '    if True:', 'test_attraction'),
    ('remove_exclusion', "    require(not set(calibration) & set(evaluation), 'calibration/evaluation overlap')", '    pass', 'test_selection_exclusion'),
    ('remove_alignment', "    require(list(expected_ids) == list(actual_ids) and list(expected_pids) == list(actual_pids), 'candidate order mismatch')", '    pass', 'test_identity_order'),
]


def main():
    code = (HERE/'buoyancy.py').read_text()
    base = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', '.', '-v'], cwd=HERE, capture_output=True, text=True)
    if base.returncode:
        raise RuntimeError(base.stdout+base.stderr)
    mutants = []
    for name, old, new, test in MUTANTS:
        if code.count(old) != 1:
            raise RuntimeError('mutation target differs: '+name)
        with tempfile.TemporaryDirectory(prefix='buoyancy-control-') as directory:
            d = Path(directory)
            (d/'buoyancy.py').write_text(code.replace(old, new))
            (d/'test_buoyancy.py').write_bytes((HERE/'test_buoyancy.py').read_bytes())
            p = subprocess.run([sys.executable, '-m', 'unittest', f'test_buoyancy.BuoyancyTests.{test}', '-v'],
                               cwd=d, capture_output=True, text=True)
            output = p.stdout+p.stderr
            killed = p.returncode != 0 and 'AssertionError' in output and 'FAILED (failures=1)' in output
            mutants.append(dict(name=name, test=test, killed=killed, output=output))
            if not killed:
                raise RuntimeError('mutant not killed by assertion: '+name+'\n'+output)
    with tempfile.TemporaryDirectory(prefix='buoyancy-empty-control-') as directory:
        d = Path(directory)
        runner = (HERE/'run_buoyancy.py').read_text()
        if runner.count('    if not pids:') != 1:
            raise RuntimeError('empty-list mutant target differs')
        (d/'run_buoyancy.py').write_text(runner.replace('    if not pids:', '    if False:'))
        for name in ('buoyancy.py', 'test_runner.py'):
            (d/name).write_bytes((HERE/name).read_bytes())
        env = dict(os.environ); env['PYTHONPATH'] = str(HERE.parent/'geometric_ranker_20261208')
        p = subprocess.run([sys.executable, '-m', 'unittest', 'test_runner.RunnerTests.test_empty_candidate_list', '-v'],
                           cwd=d, env=env, capture_output=True, text=True)
        output = p.stdout+p.stderr
        killed = p.returncode != 0 and 'AssertionError' in output and 'FAILED (failures=1)' in output
        if not killed:
            raise RuntimeError('empty-list mutant not killed by assertion: '+output)
        mutants.append(dict(name='remove_empty_list_path', test='test_empty_candidate_list', killed=killed, output=output))
    receipt = dict(pass_all=True, initial_red='ModuleNotFoundError: buoyancy; tests written first',
                   regression_red='Empty candidate list test reproduced ValueError as an assertion failure before the fix',
                   runner_sha256=hashlib.sha256((HERE/'run_buoyancy.py').read_bytes()).hexdigest(),
                   tests=base.stderr, mutants=mutants, source_sha256=hashlib.sha256((HERE/'buoyancy.py').read_bytes()).hexdigest())
    Path(sys.argv[1]).write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(dict(pass_all=True, mutants_killed=len(mutants))))


if __name__ == '__main__':
    main()
