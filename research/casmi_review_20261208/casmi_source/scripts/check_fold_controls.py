"""Remove production folding mechanisms in disposable copies; demand assertions."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'evidence/fold-controls'
MUTATIONS = [
 ('remove_fold', "return Fold(scale, rotation, pairs, 'folded', columns)", "return Fold(scale, np.eye(width), pairs, 'folded', columns)", 'test_fold_exposes_weak_contrast_to_one_atom_search'),
 ('erase_contrast', 'return sparse.csr_matrix((value / self.scale) @ self.rotation)', "result = (value / self.scale) @ self.rotation; result[:, [p['contrast'] for p in self.pairs]] = 0.; return sparse.csr_matrix(result)", 'test_fold_exposes_weak_contrast_to_one_atom_search'),
 ('erase_contrast_reconstruction', 'return sparse.csr_matrix((value / self.scale) @ self.rotation)', "result = (value / self.scale) @ self.rotation; result[:, [p['contrast'] for p in self.pairs]] = 0.; return sparse.csr_matrix(result)", 'test_reconstruction_and_feature_order_are_binding'),
 ('ignore_split_stability', 'stable = np.all(np.abs(values) >= .5) and np.all(np.sign(values) == np.sign(values[0]))', 'stable = abs(values[0]) >= .5', 'test_sign_instability_refuses_pair_even_when_pooled_correlation_is_high'),
 ('read_heldout', 'ids = sorted(set(int(i) for i in ids))', 'ids = list(range(len(data.groups)))', 'test_training_geometry_ignores_heldout_and_labels'),
 ('always_accept_fold', "return 'folded' if folded_mrr > raw_mrr else 'raw'", "return 'folded'", 'test_validation_acceptance_and_ties_keep_raw'),
 ('remove_feature_binding', 'if columns is not None and tuple(columns) != self.columns:', 'if False:', 'test_reconstruction_and_feature_order_are_binding'),
 ('remove_minimum_evidence', 'if len(ids) < 16:', 'if False:', 'test_insufficient_evidence_keeps_raw_coordinates'),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    source = (ROOT / 'casmi/folding.py').read_text()
    records = []
    with tempfile.TemporaryDirectory(prefix='fold-removals-') as folder:
        temp = Path(folder)
        for name in ['casmi', 'tests']:
            shutil.copytree(ROOT/name, temp/name, ignore=shutil.ignore_patterns('__pycache__'))
        def run(name, gate=None):
            command = [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_folding.py', '-v']
            if gate:
                command += ['-k', gate]
            result = subprocess.run(command, cwd=temp, capture_output=True, text=True,
                                    env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
            log = result.stdout + result.stderr
            (OUT / (name+'.txt')).write_text(log)
            if gate:
                assert result.returncode != 0 and 'AssertionError' in log and 'FAIL:' in log, log
            else:
                assert result.returncode == 0, log
            records.append(dict(name=name, exit_code=result.returncode, assertion_failed='AssertionError' in log))
        run('intact')
        for name, old, new, gate in MUTATIONS:
            assert source.count(old) == 1
            (temp/'casmi/folding.py').write_text(source.replace(old,new))
            run(name,gate)
        (temp/'casmi/folding.py').write_text(source)
        run('restored')
    assert (ROOT/'casmi/folding.py').read_text() == source
    (OUT/'summary.json').write_text(json.dumps(dict(records=records),indent=2)+'\n')
    print(json.dumps(records,indent=2))


if __name__ == '__main__':
    main()
