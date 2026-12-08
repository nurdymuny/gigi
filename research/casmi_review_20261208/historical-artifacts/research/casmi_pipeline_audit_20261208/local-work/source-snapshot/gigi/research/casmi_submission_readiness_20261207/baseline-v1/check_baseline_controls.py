"""Run intact tests and isolated source mutations; never alter production source."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import hashlib

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'baseline_head.py'
MUTANTS = (
    ('remove_offset', 'beta * offset + matrix @', '0. * offset + matrix @', 'test_exact_offset_and_training_scale'),
    ('remove_training_scale', '(coefficient / scale)', '(coefficient)', 'test_exact_offset_and_training_scale'),
    ('collapse_ensemble', 'result = scores.mean(axis=0)', 'result = scores[0]', 'test_ensemble_uses_all_five_heads_equal_weight'),
    ('ignore_feature_order', "if tuple(package.get('feature_names', ())) != FEATURE_NAMES:", 'if False:', 'test_feature_order_is_enforced'),
    ('remove_finiteness_checks', 'if not np.isfinite(', 'if False and not np.isfinite(', 'test_nonfinite_measurement_refused'),
    ('remove_identity_tie_break', 'key=lambda i: (-values[i], identities[i])', 'key=lambda i: (-values[i], i)', 'test_identity_tie_break_is_input_order_independent'),
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(source, method=None):
    env = dict(os.environ, BASELINE_HEAD_SOURCE=str(source), PYTHONDONTWRITEBYTECODE='1')
    name = 'test_baseline_head' if method is None else 'test_baseline_head.BaselineHeadTests.' + method
    return subprocess.run([sys.executable, '-B', '-m', 'unittest', name, '-v'], cwd=HERE,
                          env=env, text=True, capture_output=True)


def main():
    intact = run(SOURCE)
    if intact.returncode:
        raise RuntimeError(intact.stdout + intact.stderr)
    original = SOURCE.read_text(encoding='utf-8')
    records = {}
    with tempfile.TemporaryDirectory(prefix='baseline-controls-') as tmp:
        for name, before, after, method in MUTANTS:
            if before not in original:
                raise ValueError('mutation target absent: ' + name)
            changed = original.replace(before, after)
            compile(changed, name, 'exec')
            path = Path(tmp) / (name + '.py')
            path.write_text(changed, encoding='utf-8')
            result = run(path, method)
            output = result.stdout + result.stderr
            killed = result.returncode != 0 and 'FAIL:' in output and 'AssertionError' in output
            if not killed:
                raise AssertionError(name + ' survived or failed for the wrong reason:\n' + output)
            records[name] = dict(killed=True, test=method, output=output)
    restored = run(SOURCE)
    if restored.returncode:
        raise RuntimeError(restored.stdout + restored.stderr)
    payload = dict(baseline_pass=True, restored_pass=True, tests=9, mutants=records,
                   sources={name: sha(HERE / name) for name in
                            ('baseline_head.py', 'test_baseline_head.py', 'check_baseline_controls.py')})
    target = HERE / 'head-controls.json'
    target.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(tests=9, killed=len(records), baseline_pass=True, restored_pass=True)))


if __name__ == '__main__':
    main()
