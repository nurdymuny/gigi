"""Live native geometric ablations after compressing more than 4096 pair rows."""
import hashlib
import json
import os
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from casmi.bit_experiment import compress_pairs
from casmi.native import NativeEngine
CACHE = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric/gigi-voracity-runtime'
OUT = ROOT / 'evidence/bit-native-controls'


def main():
    fixtures = json.loads((CACHE / 'source/tests/fixtures/voracity/reference.json').read_text())['cases']
    lookup = {case['name']: case for case in fixtures}
    controls = [('backward', 'weak_difference_1009', 'forward_swap'),
                ('swaps', 'coherent_0', 'hybrid'), ('forward_retention', 'coherent_1', 'backward')]
    reports = []
    with NativeEngine(CACHE / 'target/release/gigi-stream.exe', OUT) as engine:
        for mechanism, name, disabled in controls:
            case = lookup[name]
            original_d, original_y = np.array(case['dictionary']), np.array(case['observation'])
            copies = 4096 // len(original_y) + 1
            d = np.vstack([np.tile(original_d, (copies, 1)) / np.sqrt(copies), np.zeros((1, original_d.shape[1]))])
            y = np.r_[np.tile(original_y, copies) / np.sqrt(copies), .25]
            a, b = compress_pairs((d[i:i+1024], y[i:i+1024]) for i in range(0, len(y), 1024))
            assert len(y) > 4096 and len(b) <= d.shape[1] + 1
            frame = engine.prepare(a, b)
            expected = case['expected']['v2']
            def gate(method):
                answer = engine.query(frame, budget=case['budget'], method=method)
                assert answer['support'] == expected['support'], (method, answer, expected)
                np.testing.assert_allclose(answer['loss'], expected['loss'] + .25**2, rtol=1e-8, atol=1e-9)
                coefficients = np.linalg.lstsq(d[:, answer['support']], y, rcond=1e-12)[0]
                np.testing.assert_allclose(np.linalg.norm(y - d[:, answer['support']] @ coefficients)**2,
                                           answer['loss'], rtol=1e-8, atol=1e-9)
                return answer
            intact = gate('v2')
            try:
                gate(disabled)
            except AssertionError as error:
                failure = str(error)
            else:
                raise AssertionError('geometric ablation did not trigger: ' + mechanism)
            gate('v2')
            reports.append(dict(mechanism=mechanism, original_rows=len(y), compact_rows=len(b),
                                disabled_method=disabled, assertion_failure=failure, restored_pass=True,
                                intact=intact))
    (OUT / 'summary.json').write_text(json.dumps(dict(controls=reports), indent=2) + '\n')
    print(json.dumps([dict(mechanism=r['mechanism'], original_rows=r['original_rows'], restored_pass=True) for r in reports], indent=2))


if __name__ == '__main__':
    main()
