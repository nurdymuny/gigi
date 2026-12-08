"""Remove one ranking safeguard at a time in isolated copies; require assertion failures."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'evidence/ranking-controls'
OUT.mkdir(parents=True, exist_ok=True)
source = (ROOT / 'casmi/ranking.py').read_text()
mutations = [
    ('remove_rank_increment_guard', 'if rank > len(selected):', 'if True:', 'test_remove_redundancy_but_keep_near_collinearity'),
    ('discard_near_collinearity', 'singular > 1e-12 * singular[0]', 'singular > 1e-6 * singular[0]', 'test_remove_redundancy_but_keep_near_collinearity'),
    ('remove_stereo_normalization', '    Chem.RemoveStereochemistry(mol)', '    pass', 'test_stereo_removed_before_tautomers'),
    ('remove_pretraining_guard', 'if set(queries.values()) & set(pretrained.values()):', 'if False:', 'test_pretraining_alias_refused'),
    ('remove_group_weights', 'weight = 1. / np.sqrt(len(negative))', 'weight = 1.', 'test_group_weight_not_row_weight'),
    ('remove_training_normalization', 'scale = np.linalg.norm(training_rows, axis=0)', 'scale = np.ones(training_rows.shape[1])', 'test_scaler_fits_training_only'),
    ('remove_context_interaction', '[x * c for c in context]', '[np.zeros_like(x) for c in context]', 'test_context_changes_relative_scores'),
    ('ignore_measured_mass', 'for m in observed_neutral_masses:', 'for m in [100.]:', 'test_candidate_window_uses_measurement'),
    ('remove_identity_tiebreak', '(-scores[i], candidate_ids[i])', '(-scores[i], i)', 'test_ties_do_not_look_at_truth'),
]
records = []
with tempfile.TemporaryDirectory(prefix='casmi-ranking-gates-') as directory:
    temp = Path(directory)
    for name in ['casmi', 'tests']:
        shutil.copytree(ROOT / name, temp / name, ignore=shutil.ignore_patterns('__pycache__'))
    def run(name, gate=None):
        cmd = [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_ranking.py', '-v']
        if gate:
            cmd += ['-k', gate]
        r = subprocess.run(cmd, cwd=temp, capture_output=True, text=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        log = r.stdout + r.stderr
        (OUT / (name + '.txt')).write_text(log)
        if gate:
            assert r.returncode != 0 and 'AssertionError' in log and 'FAIL:' in log, name + log
        else:
            assert r.returncode == 0, log
        records.append(dict(name=name, exit_code=r.returncode, assertion_failure='AssertionError' in log))
    run('baseline')
    for name, old, new, gate in mutations:
        assert source.count(old) == 1, name
        (temp / 'casmi/ranking.py').write_text(source.replace(old, new))
        run(name, gate)
    (temp / 'casmi/ranking.py').write_text(source)
    run('restored')
assert (ROOT / 'casmi/ranking.py').read_text() == source
(OUT / 'summary.json').write_text(json.dumps(dict(source_sha256=hashlib.sha256(source.encode()).hexdigest(), records=records), indent=2) + '\n')
print(json.dumps(records, indent=2))
