"""Run removal controls against the actual nested-calibration safeguards."""
import io
import json
from pathlib import Path
import types
import unittest
from unittest.mock import patch

import gn_nested as N
import test_gn_nested as tests


def main():
    path = Path(__file__).with_name('gn_nested.py')
    source = path.read_text(encoding='utf-8')
    mutations = {
        'allow_role_overlap': (
            '    require(not (roles[0] & roles[1] or roles[0] & roles[2] or roles[1] & roles[2]),\n            \'training/calibration/evaluation overlap\')\n',
            '', 'test_roles_refuse_overlap'),
        'accept_wrong_cache': (
            "    require(sha(path) == expected, 'hash mismatch: ' + str(path))\n",
            '    pass\n', 'test_hash_guard_precedes_loading'),
        'substitute_first_head': (
            '    return B.score_ensemble(package, matrix, baseline)\n',
            "    return B.score_head(package['heads'][0], matrix, baseline)\n", 'test_actual_five_head_mean_reverses_first_head'),
        'calibrate_on_evaluation_labels': (
            '    ids = [i for i in calibration if truths[i] is not None and scores[i] is not None]\n',
            '    ids = [i for i in evaluation if truths[i] is not None and scores[i] is not None]\n',
            'test_calibration_never_uses_evaluation_labels'),
        'expose_external_labels_to_trainer': (
            '    return Dataset([data.groups[i] for i in ids], data.lengths[ids], data.baseline[rows]), matrix[rows].tocsr()\n',
            '    return data, matrix\n', 'test_training_subset_has_no_external_labels'),
        'ignore_geometry_model_index': (
            "and manifest['fold_sha256'] == folds_sha and manifest['model_for_query'] == model_for,",
            "and manifest['fold_sha256'] == folds_sha,", 'test_geometry_wrong_model_refused'),
    }
    receipt = dict(source_sha256=N.sha(path), controls={})
    for name, (old, new, test) in mutations.items():
        assert source.count(old) == 1, 'mutation no longer applies: '+name
        module = types.ModuleType('gn_nested_mutant')
        exec(compile(source.replace(old, new), str(path), 'exec'), module.__dict__)
        with patch.object(tests, 'N', module):
            result = unittest.TextTestRunner(stream=io.StringIO()).run(unittest.TestSuite([tests.NestedTests(test)]))
        killed = bool(result.failures) and not result.errors
        receipt['controls'][name] = dict(test=test, killed=killed, assertion_failures=len(result.failures), execution_errors=len(result.errors))
        assert killed, 'removal not caught by assertion: '+name
    receipt['pass'] = True
    Path(__file__).with_name('gn-nested-controls.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
