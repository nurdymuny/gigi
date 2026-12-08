"""Preserve-order regression: replacing K with C must fail the planted gate."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(directory, target='test_replay_layout'):
    result = subprocess.run([sys.executable, '-B', '-m', 'unittest', target, '-v'], cwd=directory,
                            capture_output=True, text=True, timeout=90)
    return dict(returncode=result.returncode, output=result.stdout + result.stderr)


def main():
    baseline = run(HERE)
    assert baseline['returncode'] == 0, baseline
    original = (HERE / 'replay_layout.py').read_text(encoding='utf-8')
    assert original.count("order='K'") == 2  # one explanatory comment and one operation
    before = "x = np.array(matrix, copy=True, dtype=float, order='K')"
    after = "x = np.array(matrix, copy=True, dtype=float, order='C')"
    assert original.count(before) == 1
    with tempfile.TemporaryDirectory(prefix='f3-replay-layout-') as directory:
        target = Path(directory)
        (target / 'replay_layout.py').write_text(original.replace(before, after), encoding='utf-8')
        (target / 'test_replay_layout.py').write_bytes((HERE / 'test_replay_layout.py').read_bytes())
        mutant = run(target, 'test_replay_layout.ReplayLayoutTests.test_fortran_centering_replays_exact_fitter_semantics')
    killed = mutant['returncode'] != 0 and 'FAIL:' in mutant['output'] and 'FAILED (failures=' in mutant['output']
    assert killed, mutant
    restored = run(HERE)
    assert restored['returncode'] == 0, restored
    report = dict(sources={name: sha(HERE / name) for name in ('replay_layout.py', 'test_replay_layout.py', 'check_replay_controls.py')},
                  baseline_pass=True, restored_pass=True, baseline=baseline, restored=restored,
                  mutants={'restore_c_order_copy': dict(killed=killed, **mutant)},
                  scope='synthetic replay arithmetic only; no model or hyperparameter change')
    (HERE / 'replay-controls.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(baseline_pass=True, mutants=1, killed=1, restored_pass=True)))


if __name__ == '__main__':
    main()
