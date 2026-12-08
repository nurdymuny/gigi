"""Run targeted assertions against isolated broken ranking implementations."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
MUTANTS = {
    'erase_fingerprint': (
        'return np.ascontiguousarray(np.column_stack((rich, fingerprint)))',
        'return np.ascontiguousarray(np.column_stack((rich, np.zeros_like(fingerprint))))',
        'test_fingerprint_reaches_fitted_ranking'),
    'leak_fingerprint_into_baseline': (
        "return np.array(rich, copy=True, order='C')",
        "return np.array(np.column_stack((rich, fingerprint)), copy=True, order='C')",
        'test_rich_baseline_excludes_fingerprint'),
    'scale_on_external_queries': (
        'ids = [i for i in training if available[i] and data.lengths[i] > 0]',
        'ids = [i for i in range(len(data.groups)) if available[i] and data.lengths[i] > 0]',
        'test_scale_uses_training_queries_only'),
    'ignore_unavailable_state': (
        'available = np.asarray(available, dtype=bool)',
        'available = np.ones(len(available), dtype=bool)',
        'test_unavailable_query_keeps_exact_baseline'),
    'prefer_nonzero_on_tie': (
        "return max(options, key=lambda o: (o['mrr'], o['zero'], o.get('penalty', 0)))",
        "return max(options, key=lambda o: (o['mrr'], not o['zero'], o.get('penalty', 0)))",
        'test_zero_correction_wins_exact_selection_tie'),
    'remove_fresh_partition_guard': (
        'assert_partition(set(training), set(external), set(inner), set(fresh))',
        'pass', 'test_partition_refuses_fresh_identity'),
    'remove_fit_overlap_guard': (
        "require(not set(training) & set(external), 'ranking training/external overlap')",
        "require(True, 'ranking training/external overlap')",
        'test_fit_refuses_external_training_overlap'),
    'allow_candidate_layout_loss': (
        "require(all(len(g['candidates']) == int(n) for g, n in zip(data.groups, data.lengths)), 'full candidate layout differs')",
        "require(True, 'full candidate layout differs')",
        'test_candidate_layout_cannot_drop_a_decoy'),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(directory, test=None):
    target = 'test_ranking' if test is None else 'test_ranking.RankingTests.' + test
    result = subprocess.run([sys.executable, '-B', '-m', 'unittest', '-v', target],
                            cwd=directory, capture_output=True, text=True, timeout=120)
    return dict(exit_code=result.returncode, output=result.stdout + result.stderr)


def main():
    source = (HERE / 'ranking.py').read_text(encoding='utf-8')
    baseline = run(HERE)
    if baseline['exit_code']:
        raise RuntimeError('intact ranking suite failed: ' + baseline['output'])
    hashes = {name: sha(HERE / name) for name in ('ranking.py', 'test_ranking.py', 'ranking_controls.py')}
    results = {}
    for name, (before, after, target) in MUTANTS.items():
        # The full candidate-layout guard appears in validation and evaluation;
        # this mutation consistently removes both, rather than testing a dead copy.
        expected = 2 if name == 'allow_candidate_layout_loss' else 1
        if source.count(before) != expected:
            raise RuntimeError('source anchor count changed: ' + name)
        with tempfile.TemporaryDirectory(prefix='fp-ranking-mutant-') as directory:
            path = Path(directory)
            (path / 'ranking.py').write_text(source.replace(before, after), encoding='utf-8')
            (path / 'test_ranking.py').write_bytes((HERE / 'test_ranking.py').read_bytes())
            result = run(path, target)
        result['killed'] = (result['exit_code'] != 0 and 'FAIL: ' + target in result['output']
                            and 'ERROR:' not in result['output'] and 'Ran 1 test' in result['output'])
        result['target'] = target
        results[name] = result
        if not result['killed']:
            raise RuntimeError('mutant survived or failed incorrectly: ' + name + ': ' + result['output'])
        print('KILLED ' + name, flush=True)
    restored = run(HERE)
    if restored['exit_code']:
        raise RuntimeError('restored ranking suite failed')
    if hashes != {name: sha(HERE / name) for name in hashes}:
        raise RuntimeError('intact source changed during controls')
    receipt = dict(sources=hashes, baseline_pass=True, restored_pass=True,
        baseline=baseline, restored=restored, mutants=results, test_count=13,
        tdd_initial_red='Before ranking.py existed, unittest failed with ModuleNotFoundError: ranking (13 planted tests written first).',
        scope='synthetic ranking fixtures only; no opened or fresh measurements loaded')
    (HERE / 'ranking-controls.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(tests=13, mutants=len(results), killed=len(results), intact=True, restored=True)), flush=True)


if __name__ == '__main__':
    main()
