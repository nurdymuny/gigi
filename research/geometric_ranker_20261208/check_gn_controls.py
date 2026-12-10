"""Execute tests with specific endpoint/refusal mechanisms removed in memory."""
import hashlib
import io
import json
from pathlib import Path
import types
import unittest
from unittest.mock import patch

import test_gn_fusion as tests


def main():
    path = Path(__file__).with_name('gn_fusion.py')
    source = path.read_text(encoding='utf-8')
    mutants = {
        'remove_M5_endpoint': (
            '    if w_G == 1:\n        from m5_submission import rank\n        return rank(D[:, None], s_N, column=0, identities=ids)[0], True\n',
            '', 'test_w1_recovers_m5_near_ties_at_every_temperature'),
        'remove_N_endpoint': (
            '    if w_G == 0:\n        return np.lexsort((ids, -s_N)), True\n',
            '', 'test_endpoints_do_not_evaluate_mixture'),
        'remove_parameter_validation': (
            '    validate_parameters(T_G, T_N, w_G)\n', '', 'test_invalid_parameters_refused'),
        'remove_geometry_from_mixture': (
            '    return np.logaddexp(a, b)\n', '    return lN\n',
            'test_interior_matches_independent_probability_mixture'),
    }
    receipt = dict(source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), controls={})
    for name, (old, new, test_name) in mutants.items():
        assert old in source, f'mutation no longer applies: {name}'
        module = types.ModuleType('gn_fusion_mutant')
        exec(compile(source.replace(old, new), str(path), 'exec'), module.__dict__)
        with patch.object(tests, 'GF', module):
            result = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.TestSuite([tests.T(test_name)]))
        killed = bool(result.failures) and not result.errors
        receipt['controls'][name] = dict(test=test_name, assertion_failures=len(result.failures),
                                        execution_errors=len(result.errors), killed=killed)
        assert killed, f'mechanism removal not detected by an assertion: {name}'
    receipt['pass'] = True
    Path(__file__).with_name('gn-controls.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
