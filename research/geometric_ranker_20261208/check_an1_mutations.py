"""Require assertion failures when each AN1 amendment mechanism is removed."""
import hashlib
import io
import json
from pathlib import Path
import types
import unittest
import an1_core
import test_an1_corrected as tests

HERE = Path(__file__).resolve().parent


def run(module, names=None):
    tests.C = module
    suite = (unittest.defaultTestLoader.loadTestsFromTestCase(tests.CorrectedTests) if names is None else
             unittest.TestSuite(tests.CorrectedTests(n) for n in names))
    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    return result


def main():
    source = (HERE/'an1_core.py').read_text()
    clean = run(an1_core)
    assert clean.wasSuccessful()
    mutations = {
        'remove_merged_views': (
            'start = group.start + group.singles\n    stop = start + group.merges',
            'start = group.start\n    stop = start + group.singles', ['test_merged_parent_order']),
        'remove_polarity_rejection': ('if polarity != sign:', 'if False:', ['test_polarity_rejected_and_counted']),
        'remove_unknown_polarity_rejection': ('if polarity == 0:', 'if False:', ['test_unknown_and_charge_multiplicity']),
        'reuse_capped_arm': (
            'right = channel.generate_for_group(group, z, arm_ii_ids)',
            "right = ([p for p in left[0] if p['identity'] not in arm_ii_ids], left[1])",
            ['test_independent_arm_cap']),
    }
    receipts = {}
    for name,(old,new,names) in mutations.items():
        assert source.count(old) == 1, name
        mutated = types.ModuleType(name)
        exec(compile(source.replace(old,new), '<AN1 mutation>', 'exec'), mutated.__dict__)
        result = run(mutated,names)
        assert result.failures and not result.errors, f'{name}: must fail by assertion, not error'
        receipts[name] = dict(tests=result.testsRun, assertion_failures=len(result.failures), errors=len(result.errors))
    tests.C = an1_core
    out = dict(clean_tests=clean.testsRun, clean_pass=True, mutations=receipts,
               source_sha256=hashlib.sha256((HERE/'an1_core.py').read_bytes()).hexdigest(),
               real_data_read=False)
    path = Path(__import__('sys').argv[1])
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(out,f,indent=2)
        f.write('\n')
    print(json.dumps(out,indent=2))


if __name__ == '__main__':
    main()
