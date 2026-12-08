"""Actual source mutations: intact/restored pass; each missing mechanism must assert."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'evidence/bit-controls'
MUTATIONS = [
    ('fresh_overlap', 'bit_experiment.py', 'fresh = set(eligible) - set(opened)', 'fresh = set(eligible)', 'test_reservation_excludes_every_opened_identity'),
    ('discard_perpendicular_energy', 'bit_experiment.py', 'return compact[:, :-1], compact[:, -1]', 'return compact[:-1, :-1], compact[:-1, -1]', 'test_qr_preserves_unexplained_energy_and_every_subset'),
    ('bit_order', 'bit_experiment.py', "bitorder='big'", "bitorder='little'", 'test_bits_reconstruct_dot_and_respect_bit_order'),
    ('row_not_molecule_loss', 'bit_experiment.py', 'loss = np.mean(maxima + np.log(sums) - scores[truth])', 'loss = np.sum(maxima + np.log(sums) - scores[truth]) / len(scores)', 'test_listwise_gradient_and_equal_molecule_weight'),
    ('heldout_scaling', 'bit_fit.py', 'scale = np.maximum(scale, 1e-6)', 'scale = np.maximum(np.sqrt(np.asarray(matrix.power(2).mean(axis=0)).ravel()), 1e-6)', 'test_training_independent_of_heldout_measurements'),
    ('zero_correction', 'bit_fit.py', 'coefficients=result.x,', 'coefficients=np.zeros_like(result.x),', 'test_correction_fits_planted_bit_and_zero_retains_baseline'),
    ('screen_reads_heldout', 'bit_geometry.py', 'rows = data.rows(ids)', 'ids = list(range(len(data.groups))); lengths = data.lengths[ids]; rows = data.rows(ids)', 'test_screen_is_training_only_and_answer_blind'),
    ('ignore_existing_baseline', 'bit_geometry.py', '1. - beta * (baseline[positive] - baseline[negatives])', '1. - 0. * (baseline[positive] - baseline[negatives])', 'test_residual_target_removes_existing_baseline_margin'),
    ('compressed_regularization', '../scripts/run_bit_working_sets.py', 'factor = np.sqrt(len(b) / problem[\'pairs\'])', 'factor = 1.', 'test_elastic_regularization_uses_original_row_count'),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    with tempfile.TemporaryDirectory(prefix='bits-controls-') as directory:
        temp = Path(directory)
        for name in ['casmi', 'tests', 'scripts']:
            shutil.copytree(ROOT / name, temp / name, ignore=shutil.ignore_patterns('__pycache__'))
        def run(name, gate=None):
            command = [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_bit*.py', '-v']
            if gate:
                command += ['-k', gate]
            process = subprocess.run(command, cwd=temp, capture_output=True, text=True,
                                     env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
            log = process.stdout + process.stderr
            (OUT / (name + '.txt')).write_text(log)
            if gate:
                assert process.returncode != 0 and 'AssertionError' in log and 'FAIL:' in log, log
            else:
                assert process.returncode == 0, log
            records.append(dict(name=name, exit_code=process.returncode, assertion_failed='AssertionError' in log))
        run('intact')
        for name, module, before, after, gate in MUTATIONS:
            source = (ROOT / 'casmi' / module).read_text()
            assert source.count(before) == 1
            target = temp / 'casmi' / module
            target.write_text(source.replace(before, after))
            run(name, gate)
            target.write_text(source)
        run('restored')
    (OUT / 'summary.json').write_text(json.dumps(dict(records=records), indent=2) + '\n')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
