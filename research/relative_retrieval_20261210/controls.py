"""Real source-removal tests; never mutate the working implementation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import core as C

HERE = Path(__file__).resolve().parent
MUTANTS = [
    ('answers_allowed', 'core.py', "    require(set(query) == {'opaque_id', 'neutral_masses', 'fingerprint_logits'}, 'query boundary: measured predictions only')", '    pass', 'test_no_answer_fields'),
    ('predictions_ignored', 'core.py', '    return f @ z', '    return np.zeros(len(f))', 'test_fingerprint_effect'),
    ('NP_exclusion_removed', 'core.py', "    return np.flatnonzero((np.asarray(src) == 1) & ~np.isin(keys, list(excluded)))", '    return np.flatnonzero(np.asarray(src) == 1)', 'test_library_exclusion'),
    ('mass_shifts_removed', 'core.py', '            target = m-shift', '            target = m', 'test_mass_shifts'),
    ('charge_multiplicity_removed', 'core.py', "        mass = (float(r['precursor_mz'])*charge-delta)/n", "        mass = float(r['precursor_mz'])-delta", 'test_charge_and_availability'),
    ('view_binding_removed', 'core.py', "        require(owners[cursor:cursor+count] == [g['opaque_id']]*count, 'view binding: query owners differ')", '        pass', 'test_view_binding'),
    ('hash_check_removed', 'core.py', "    require(sha(path) == expected, 'hash mismatch: '+str(path))", '    pass', 'test_hash_and_freeze'),
    ('budget_removed', 'core.py', "    require(len(ranking) == min(budget, len(pool)) and len(set(ranking)) == len(ranking)\n            and set(ranking) <= set(pool), 'pool/budget mismatch')", '    pass', 'test_common_pool_budget'),
    ('freeze_checks_removed', 'core.py', '        verify(path, digest)', '        pass', 'test_freeze_tampering'),
    ('label_file_guard_removed', 'run.py', "        forbidden |= name == 'np_lists.json' and not allow_tier0_labels", '        pass', 'test_actual_file_boundary'),
    ('holdout_guard_removed', 'run.py', "        forbidden = name == 'train.parquet' or any(x in name for x in ('holdout', 'reservation', 'sealed'))", '        forbidden = False', 'test_holdout_file_boundary'),
]


def main():
    base = subprocess.run([sys.executable, '-m', 'unittest', 'test_core', '-v'], cwd=HERE, capture_output=True, text=True)
    C.require(base.returncode == 0, base.stdout+base.stderr)
    receipts = []
    for name, source, old, new, test in MUTANTS:
        with tempfile.TemporaryDirectory(prefix='relative-control-') as d:
            d = Path(d)
            for filename in ('core.py', 'run.py', 'test_core.py'):
                text = (HERE/filename).read_text()
                if filename == source:
                    C.require(text.count(old) == 1, 'mutation target differs: '+name)
                    text = text.replace(old, new)
                (d/filename).write_text(text)
            p = subprocess.run([sys.executable, '-m', 'unittest', 'test_core.Controls.'+test, '-v'], cwd=d, capture_output=True, text=True)
            output = p.stdout+p.stderr
            killed = p.returncode != 0 and 'AssertionError' in output and 'FAILED (failures=1)' in output
            C.require(killed, 'mutation did not fail by assertion: '+name+'\n'+output)
            receipts.append(dict(name=name, killed=killed, output=output))
    receipt = dict(tests=base.stderr, mutants=receipts, mutants_killed=len(receipts),
                   source_sha256={n: C.sha(HERE/n) for n in ('core.py', 'run.py', 'test_core.py')},
                   initial_red='ModuleNotFoundError: core (tests written before implementation)', challenge_data_read=False)
    C.write_json(HERE/'controls.json', receipt)
    print(json.dumps(dict(tests_pass=True, mutants_killed=len(receipts))))


if __name__ == '__main__':
    main()
