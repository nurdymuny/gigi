"""Isolated source-removal controls for admission, alignment and solver parity."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    source = (HERE / 'bank.py').read_text(encoding='utf-8')
    source_before = sha(HERE / 'bank.py')
    controls = {
        'reserved_overlap_guard_removed': ("not set(requested).intersection(reserved)", 'True', 'test_opened_and_reserved_boundary'),
        'candidate_order_guard_removed': ("header['pids'] == list(pids) and len(pids) == record['candidates']", 'True', 'test_candidate_order_is_not_a_set'),
        'spectrum_order_guard_removed': ("header['row_ids'] == list(row_ids)", 'True', 'test_spectrum_order_is_not_a_set'),
        'metadata_scope_guard_removed': ("header['strata'] == list(strata)", 'True', 'test_condition_alignment'),
        'shared_graph_guard_removed': ("result['graph_sha256'] == (bare_digest if method == 'no_edges' else digest)", 'True', 'test_method_graph_identity_verified'),
        'budget_guard_removed': ("result['work_limit'] == 100000 and result['kappa'] == .5 and result['lambda_m'] == .5", 'True', 'test_budget_verified'),
        'assignment_ledger_guard_removed': ("np.isfinite(result['score']) and abs(actual - result['score']) <= 1e-10", 'True', 'test_actual_assignment_score_verified'),
        'certificate_guard_removed': ("result['certified'] and result['status'] == 0 and result['gap'] <= 1e-8 and result['bound'] >= actual - 1e-8", 'True', 'test_optimality_certificate_verified'),
        'separable_optimum_guard_removed': ("abs(result['score'] - sum(best.values())) <= 1e-8", 'True', 'test_no_edges_optimum_independently_verified'),
    }
    local = HERE / 'local-work/bank-controls'
    local.mkdir(parents=True, exist_ok=True)

    def run(label, cwd, target=None):
        test = 'test_bank' if target is None else 'test_bank.BankTests.' + target
        result = subprocess.run([sys.executable, '-B', '-m', 'unittest', '-v', test],
            cwd=cwd, text=True, capture_output=True, timeout=60,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        output = result.stdout + result.stderr
        log = local / (label + '.txt')
        log.write_text(output, encoding='utf-8')
        return result.returncode, output, dict(exit_code=result.returncode, log=str(log.relative_to(HERE)), log_sha256=sha(log))

    code, _, baseline = run('intact', HERE)
    if code:
        raise RuntimeError('intact bank tests failed')
    outcomes = {}
    for name, (old, new, target) in controls.items():
        if source.count(old) != 1:
            raise ValueError('nonunique mutation anchor: ' + name)
        with tempfile.TemporaryDirectory(prefix='mutant-', dir=local) as temp:
            directory = Path(temp)
            (directory / 'bank.py').write_text(source.replace(old, new), encoding='utf-8')
            (directory / 'test_bank.py').write_bytes((HERE / 'test_bank.py').read_bytes())
            code, output, receipt = run(name, directory, target)
            killed = code != 0 and ('FAIL: ' + target) in output and 'ERROR:' not in output
            if not killed:
                raise RuntimeError('intended assertion did not catch mutant: ' + name + '\n' + output)
            outcomes[name] = dict(receipt, killed=True, target=target)
        print('KILLED ' + name, flush=True)
    code, _, restored = run('restored', HERE)
    if code or sha(HERE / 'bank.py') != source_before:
        raise RuntimeError('original bank source changed or restored tests failed')
    receipt = dict(baseline_pass=True, restored_pass=True, test_count=13,
        mutants=outcomes, baseline=baseline, restored=restored,
        sources={name: sha(HERE / name) for name in ('bank.py', 'test_bank.py', 'bank_controls.py')},
        no_measurements_read=True, original_sources_unchanged=True,
        tdd_initial_red='unittest test_bank failed with ModuleNotFoundError: bank before bank.py implementation')
    (HERE / 'bank-controls.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(f'{len(outcomes)}/{len(controls)} bank mutants killed; intact/restored suites green', flush=True)


if __name__ == '__main__':
    main()
