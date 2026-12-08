"""Leak test features into normalization deliberately; the pipeline test must catch it."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'evidence/holdout-control'
OUT.mkdir(parents=True, exist_ok=True)
source = (ROOT / 'scripts/run_ranking_pilot.py').read_text()
old = 'scale = fit_scaler(pairx[:, active])'
new = "scale = fit_scaler(np.vstack([pairx[:, active]] + [x[i][:, active] for i in indices['test']]))"
assert source.count(old) == 1
# Keep the native frame unit-normalized so its input refusal does not mask the
# separate holdout-isolation assertion. The recorded/inference transform alone
# is contaminated in this controlled mutant.
frame_old = 'd = pairx[:, active] / scale'
frame_new = 'd = pairx[:, active] / fit_scaler(pairx[:, active])'
assert source.count(frame_old) == 1
mutant = source.replace(old, new).replace(frame_old, frame_new)
records = []
with tempfile.TemporaryDirectory(prefix='casmi-holdout-control-') as directory:
    temp = Path(directory)
    for name in ['casmi', 'scripts', 'tests', 'docs']:
        shutil.copytree(ROOT / name, temp / name, ignore=shutil.ignore_patterns('__pycache__'))
    for name, content in [('intact', source), ('test_leak', mutant), ('restored', source)]:
        (temp / 'scripts/run_ranking_pilot.py').write_text(content)
        r = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_pipeline.py', '-v'],
                           cwd=temp, text=True, capture_output=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        log = r.stdout + r.stderr
        (OUT / (name + '.txt')).write_text(log)
        if name == 'test_leak':
            assert r.returncode != 0 and 'AssertionError' in log and 'test features changed training normalization' in log, log
        else:
            assert r.returncode == 0 and 'skipped' not in log, log
        records.append(dict(name=name, exit_code=r.returncode, assertion_failed='AssertionError' in log))
assert (ROOT / 'scripts/run_ranking_pilot.py').read_text() == source
(OUT / 'summary.json').write_text(json.dumps(records, indent=2) + '\n')
print(json.dumps(records, indent=2))
