"""Execute actual source-removal mutants in disposable directories."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
MUTANTS = [
    ('remove_wrap', '    median = difference[order[min(ix, len(order)-1)]]', '    median = 0.', 'test_seam'),
    ('remove_geometry', '    return np.remainder(np.asarray(masses, float) / PERIOD, 1.)',
     '    return np.zeros_like(np.asarray(masses, float))', 'test_geometry_discriminates'),
    ('scramble_geometry', '    return np.remainder(np.asarray(masses, float) / PERIOD, 1.)',
     "    return scramble(masses, 'removed', 20261210)", 'test_geometry_discriminates'),
    ('remove_geometry_end_to_end', '    return np.remainder(np.asarray(masses, float) / PERIOD, 1.)',
     '    return np.zeros_like(np.asarray(masses, float))', 'test_scorer_transmits_geometry'),
    ('remove_weights', '    weights = weights / weights.sum()',
     '    weights = np.ones_like(weights) / len(weights)', 'test_weights'),
    ('remove_absolute_mass', '    return .5 * (line / 1000.) + circular',
     '    return circular', 'test_absolute_mass_retained'),
    ('remove_sqrt', '    w = np.sqrt(a)', '    w = a', 'test_sqrt_and_spectrum_average'),
    ('remove_holdout_guard', "    require(not set(keys) & set(sealed), 'sealed reservation overlap')",
     '    pass', 'test_holdout_guard'),
    ('remove_order_guard', "    require(group['key'] == header['key'] and group['pids'] == header['pids'], 'candidate alignment differs')",
     '    pass', 'test_candidate_order_guard'),
]


def main():
    code = (HERE/'circle.py').read_text()
    base = subprocess.run([sys.executable, '-m', 'unittest', 'test_circle', '-v'], cwd=HERE,
                          capture_output=True, text=True)
    if base.returncode:
        raise RuntimeError(base.stdout + base.stderr)
    outcomes = []
    for name, old, new, test in MUTANTS:
        if code.count(old) != 1:
            raise RuntimeError('mutant target is not unique: '+name)
        with tempfile.TemporaryDirectory(prefix='circle-control-') as directory:
            d = Path(directory)
            (d/'circle.py').write_text(code.replace(old, new), encoding='utf-8')
            (d/'test_circle.py').write_bytes((HERE/'test_circle.py').read_bytes())
            (d/'run_circle.py').write_bytes((HERE/'run_circle.py').read_bytes())
            p = subprocess.run([sys.executable, '-m', 'unittest', f'test_circle.CircleTests.{test}', '-v'],
                               cwd=d, capture_output=True, text=True)
            output = p.stdout + p.stderr
            killed = p.returncode != 0 and 'AssertionError' in output and 'FAILED (failures=1)' in output
            outcomes.append(dict(mutant=name, test=test, killed=killed, output=output))
            if not killed:
                raise RuntimeError('mutant survived or failed for the wrong reason: '+name+'\n'+output)
    receipt = dict(pass_all=True, tests=base.stderr, initial_red='ModuleNotFoundError: circle (tests written first)',
                   source_sha256=hashlib.sha256((HERE/'circle.py').read_bytes()).hexdigest(), mutants=outcomes)
    destination = Path(sys.argv[1])
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(dict(tests_pass=True, killed=len(outcomes), total=len(MUTANTS))))


if __name__ == '__main__':
    main()
