"""Assert ranking gates fail when their mechanism is removed in isolated copies."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MUTANTS = {
    'erase_retained_rich_pattern': (
        "elif view == 'rich':\n        matrix = matrix.copy()",
        "elif view == 'rich':\n        matrix = matrix.copy()\n        matrix[:, 8:] = 0.",
        'test_retained_relation_pattern_reaches_fitted_ranker'),
    'disable_energy_ablation': (
        'matrix[:, 24:38] = 0.',
        'matrix[:, 24:38] = matrix[:, 24:38]',
        'test_energy_ablation_really_removes_energy_signal'),
    'remove_partition_guard': (
        'assert_partition(set(training), set(external), set(inner), set(fresh))',
        'pass',
        'test_split_guard_rejects_fresh_identity'),
    'leak_relationships_into_unary_baseline': (
        'return matrix[:, B1_INDICES] if unary else matrix',
        'return matrix[:, tuple(range(14))] if unary else matrix',
        'test_unary_control_excludes_relationship_columns'),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(directory, test=None):
    target = 'test_ranking' if test is None else f'test_ranking.RankingTests.{test}'
    result = subprocess.run([sys.executable, '-B', '-m', 'unittest', target, '-v'],
                            cwd=directory, capture_output=True, text=True, timeout=90)
    return dict(returncode=result.returncode, output=result.stdout + result.stderr)


def main():
    baseline = run(ROOT)
    if baseline['returncode'] != 0:
        raise AssertionError('intact ranking tests failed: ' + baseline['output'])
    source = (ROOT / 'run_ranking.py').read_text(encoding='utf-8')
    results = {}
    for name, (before, after, test) in MUTANTS.items():
        assert source.count(before) == 1, ('control target drift', name)
        with tempfile.TemporaryDirectory(prefix='f3-ranking-control-') as directory:
            target = Path(directory)
            (target / 'run_ranking.py').write_text(source.replace(before, after), encoding='utf-8')
            (target / 'test_ranking.py').write_bytes((ROOT / 'test_ranking.py').read_bytes())
            result = run(target, test)
        result['killed'] = result['returncode'] != 0 and 'FAIL:' in result['output'] and 'FAILED (failures=' in result['output']
        result['test'] = test
        results[name] = result
        if not result['killed']:
            raise AssertionError(f'control survived or failed for unintended reason: {name}: {result}')
    restored = run(ROOT)
    if restored['returncode'] != 0:
        raise AssertionError('restored ranking tests failed: ' + restored['output'])
    report = dict(sources={name: sha(ROOT / name) for name in ('run_ranking.py', 'test_ranking.py', 'check_ranking_controls.py')},
                  baseline_pass=True, restored_pass=True, baseline=baseline, mutants=results, restored=restored,
                  scope='synthetic ranking data only; no opened or fresh measurements loaded')
    (ROOT / 'ranking-controls.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(baseline_pass=True, killed=len(results), mutants=len(MUTANTS), restored_pass=True)))


if __name__ == '__main__':
    main()
