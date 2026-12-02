"""Verify exported results and replay the pictured principal axes by eigensolve."""
from collections import Counter
import hashlib
import json
import subprocess
import sys

import matplotlib
import numpy as np
from PIL import Image
import scipy

from audit import ROOT, segment, video


def verify():
    runs = json.loads((ROOT/'results.json').read_text(encoding='utf-8'))
    candidates = [c for r in runs for c in r['candidates']]
    passed = [c for c in candidates if c['status'] == 'passed']
    assert [r['frames'] for r in runs] == [345, 362, 309, 595, 813]
    assert [r['valid'] for r in runs] == [345, 362, 309, 595, 808]
    assert sum(r['unresolved_axis_frames'] for r in runs) == 0
    assert len(candidates) == 75 and len(passed) == 74
    assert all(c['winding'] == c['ray_winding'] == -1 and c['reverses'] for c in passed)
    assert all(c['reversed_time']['winding'] == 1 and c['strides']['2']['winding'] == -1 for c in passed)
    assert all(c['strides']['4']['status'] == 'large phase step' for c in passed)
    assert all(c['clearance'] > .02 for c in passed)
    assert runs[0]['first_double']['winding'] == -2 and not runs[0]['first_double']['reverses']
    for r in runs:
        data = np.genfromtxt(ROOT/f"measured-{r['run']}.csv", names=True, delimiter=',')
        assert np.array_equal(data['frame'], np.arange(r['frames']))
        for c in r['candidates']:
            if c['status'] == 'passed':
                take = (data['frame'] >= np.floor(c['start_frame'])) & (data['frame'] <= np.ceil(c['end_frame']))
                assert np.isfinite(data['w_real'][take]).all()
    cameras, _ = video(1)
    data = np.genfromtxt(ROOT/'measured-1.csv', names=True, delimiter=',')
    max_axis_error = 0.
    for k in range(21, 81):
        row, col = np.where(segment(cameras[k], 100))
        cov = np.cov(col, -row, bias=True)
        values, vectors = np.linalg.eigh(cov)
        assert np.isclose(np.diff(values)[0]/sum(values), np.hypot(data['w_real'][k], data['w_imag'][k]), atol=1e-12)
        a = np.deg2rad(data['axis_deg_lift'][k])
        v = vectors[:,1]
        error = abs(v[0]*np.sin(a)-v[1]*np.cos(a))
        max_axis_error = max(max_axis_error, error)
    assert max_axis_error < 1e-12
    with Image.open(ROOT/'two-returns.gif') as movie:
        assert movie.n_frames >= 60
        movie.seek(movie.n_frames-1)
        assert movie.size[0] >= 700
    names = ['SPEC.md', 'MODEL_BRIDGE.md', 'README.md', 'audit.py', 'test_audit.py', 'figures.py',
             'verify_receipt.py', 'results.json', 'shape-loop.png', 'motion-and-curvature.png', 'two-returns.gif']
    names += [f'measured-{run}.csv' for run in range(1,6)]
    receipt = dict(status='passed', candidate_statuses=dict(Counter(c['status'] for c in candidates)),
                   axis_vectors_replayed=60, max_direct_eigensolve_sine_error=max_axis_error,
                   sources={r['run']: r['source'] for r in runs},
                   runtime=dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__,
                                matplotlib=matplotlib.__version__, ffmpeg=subprocess.check_output(
                                    ['ffmpeg','-version'], text=True).splitlines()[0]),
                   sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'verification.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    print(f"PASS: {len(passed)}/{len(candidates)} loop receipts; 60 direct principal axes; max sine error {max_axis_error:.3g}")


if __name__ == '__main__':
    verify()
