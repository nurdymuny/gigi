"""Run synthetic mechanism checks and store public receipts. No challenge data."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import checks as C

HERE = Path(__file__).resolve().parent
MUTANTS = [
    ('erase_barrier_heterogeneity', '    rates = np.exp(-np.array([*hard_barriers, 1., 1.])/theta)',
     '    rates = np.exp(-np.ones(4)/theta)', 'test_depth_counterexample'),
    ('allow_true_query_answers', "    require(set(query) == allowed, 'forbidden or missing query fields: no true structure, formula or fingerprint')",
     '    pass', 'test_blind_input_guard'),
    ('ignore_predicted_fingerprint', '    return f @ z', '    return np.zeros(len(f))', 'test_blind_input_guard'),
    ('ignore_mass_transformations', '            target = mass-shift', '            target = mass', 'test_shifted_mass_pool'),
]


def main():
    original = (HERE/'checks.py').read_text()
    base = subprocess.run([sys.executable, '-m', 'unittest', 'test_checks', '-v'], cwd=HERE, capture_output=True, text=True)
    if base.returncode:
        raise RuntimeError(base.stdout+base.stderr)
    mutants = []
    for name, old, new, test in MUTANTS:
        if original.count(old) != 1:
            raise RuntimeError('mutation target changed')
        with tempfile.TemporaryDirectory(prefix='hypothesis-check-') as directory:
            d = Path(directory)
            (d/'checks.py').write_text(original.replace(old, new))
            (d/'test_checks.py').write_bytes((HERE/'test_checks.py').read_bytes())
            p = subprocess.run([sys.executable, '-m', 'unittest', f'test_checks.HypothesisTests.{test}', '-v'],
                               cwd=d, capture_output=True, text=True)
            output = p.stdout+p.stderr
            killed = p.returncode != 0 and 'AssertionError' in output and 'FAILED (failures=1)' in output
            if not killed:
                raise RuntimeError('mutant not killed by assertion: '+name+'\n'+output)
            mutants.append(dict(name=name, killed=True, output=output))
    result = dict(pass_all=True, tests=base.stderr, mutants=mutants,
                  counterexample=C.depth_counterexample(), equal_barriers=C.depth_counterexample((1., 1.)),
                  parent_detection_counterexample=C.unobserved_parent(),
                  initial_red='ModuleNotFoundError: checks; tests written first',
                  source_sha256=hashlib.sha256((HERE/'checks.py').read_bytes()).hexdigest(),
                  challenge_data_read=False)
    (HERE/'checks.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(tests_pass=True, mutants_killed=len(mutants),
                         onset=result['counterexample']['onset'], tau=result['counterexample']['kendall_tau'],
                         equal_barriers_tau=result['equal_barriers']['kendall_tau'],
                         parent=result['parent_detection_counterexample']), indent=2))


if __name__ == '__main__':
    main()
