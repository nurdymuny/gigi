"""Exercise live GIGI on pre-existing planted controls, with decision-path ablations."""
import json
import os
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from casmi.native import NativeEngine
CACHE = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric/gigi-voracity-runtime'
cases = json.loads((CACHE / 'source/tests/fixtures/voracity/reference.json').read_text())['cases']
lookup = {c['name']: c for c in cases}
out = ROOT / 'evidence/native-ranking-controls'
controls = [('backward', 'weak_difference_1009', 'forward_swap'),
            ('swaps', 'coherent_0', 'hybrid'),
            ('forward_retention', 'coherent_1', 'backward')]
results = []
with NativeEngine(CACHE / 'target/release/gigi-stream.exe', out) as engine:
    for mechanism, name, ablation in controls:
        c = lookup[name]
        frame = engine.prepare(np.array(c['dictionary']), np.array(c['observation']))
        expected = c['expected']['v2']
        def gate(method):
            actual = engine.query(frame, budget=c['budget'], method=method)
            assert actual['support'] == expected['support'], (method, actual['support'], expected['support'])
            np.testing.assert_allclose(actual['loss'], expected['loss'], rtol=1e-8, atol=1e-10)
            return actual
        intact = gate('v2')
        failed = False
        try:
            gate(ablation)
        except AssertionError:
            failed = True
        assert failed, f'{mechanism} gate failed to detect disabled decision path'
        gate('v2')
        results.append(dict(mechanism=mechanism, fixture=name, intact_loss=intact['loss'],
                            disabled_method=ablation, assertion_failed=failed, restored_pass=True))
(out / 'summary.json').write_text(json.dumps(dict(controls=results,
    scope='Live endpoint decision-path ablations; no Rust source edits. Existing source-mutation suite is separate.'), indent=2) + '\n')
print(json.dumps(results, indent=2))
