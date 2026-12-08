"""Kill isolated source mutants with specific planted assertions, then rerun intact.

No real measurements are read and the original implementation is never edited.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
MUTANTS = [
    ('remove_charge_multiplier', 'mz * z - delta', 'mz - delta',
     'NeutralHypothesisTests.test_positive_charge_multiplier'),
    ('remove_molecular_multiplicity', '(mz * z - delta) / n', '(mz * z - delta) / 1',
     'NeutralHypothesisTests.test_molecular_multiplicity_is_not_charge'),
    ('remove_original_retention', 'hypotheses = [original]', 'hypotheses = []',
     'NeutralHypothesisTests.test_original_retained_without_requesting_alternative'),
    ('remove_polarity_check', 'if sign != mode_sign:', 'if False:',
     'NeutralHypothesisTests.test_polarity_mismatch_is_explicit'),
    ('remove_allowed_alternative_types', 'target = ALLOWED_DOUBLE.get(adduct)',
     "target = '[M+2H]2+' if mode_sign == 1 else '[M-2H]2-'",
     'NeutralHypothesisTests.test_other_positive_species_does_not_get_double_hypothesis'),
    ('remove_exact_duplicate_guard', 'if key in seen:', 'if False:',
     'ConsistencyTests.test_duplicates_do_not_create_distinct_corroboration'),
    ('replace_intersection_with_naive_spread', 'no_common_mass = low > high',
     'no_common_mass = spread > tolerance',
     'ConsistencyTests.test_seventeen_ppm_separation_has_common_ten_ppm_interval'),
    ('remove_interval_intersection', 'no_common_mass = low > high', 'no_common_mass = False',
     'ConsistencyTests.test_twenty_five_ppm_separation_has_no_common_interval'),
    ('remove_high_mz_predicate', 'removed = [value > cutoff for value in masses]',
     'removed = [False for value in masses]',
     'PeakLedgerTests.test_all_above_boundary_is_fully_removed'),
    ('make_high_mz_boundary_inclusive', 'removed = [value > cutoff for value in masses]',
     'removed = [value >= cutoff for value in masses]',
     'PeakLedgerTests.test_at_boundary_is_retained'),
    ('remove_measured_column_boundary',
     'if not isinstance(row, Mapping) or set(row) != MEASURED_FIELDS:',
     'if not isinstance(row, Mapping):', 'ConsistencyTests.test_extra_columns_rejected'),
    ('invent_zero_intensity_fraction', 'removed_total / total if total > 0 else None',
     'removed_total / total if total > 0 else 0.',
     'PeakLedgerTests.test_zero_intensity_is_unavailable_fraction'),
    ('promote_annotation_to_confirmed', "origin=origin, status='unconfirmed'",
     "origin=origin, status='confirmed'",
     'NeutralHypothesisTests.test_original_retained_without_requesting_alternative'),
]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def run_tests(folder, target='test_consistency'):
    result = subprocess.run([sys.executable, '-B', '-m', 'unittest', '-v', target],
        cwd=folder, capture_output=True, text=True, timeout=45,
        env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
    return dict(exit_code=result.returncode, output=result.stdout + result.stderr)


def main():
    source = (HERE / 'consistency.py').read_bytes()
    tests = (HERE / 'test_consistency.py').read_bytes()
    original = run_tests(HERE)
    if original['exit_code'] or 'Ran 32 tests' not in original['output']:
        raise AssertionError('intact suite must run all 32 tests before mutations')
    receipts = []
    temporary = tempfile.TemporaryDirectory(prefix='precursor-controls-', dir=HERE)
    temporary_path = Path(temporary.name).resolve()
    if not temporary_path.is_relative_to(HERE.resolve()):
        raise AssertionError('temporary mutation directory escaped the research folder')
    try:
        text = source.decode('utf-8')
        for name, before, after, test in MUTANTS:
            if text.count(before) != 1:
                raise AssertionError('mutation must identify exactly one source location: ' + name)
            folder = temporary_path / name
            folder.mkdir()
            mutant = text.replace(before, after)
            (folder / 'consistency.py').write_text(mutant, encoding='utf-8')
            (folder / 'test_consistency.py').write_bytes(tests)
            target = 'test_consistency.' + test
            result = run_tests(folder, target)
            if (result['exit_code'] == 0 or 'FAIL: ' + test.split('.')[-1] not in result['output']
                    or 'Ran 1 test' not in result['output'] or 'ERROR:' in result['output']):
                raise AssertionError('mutation did not trigger its planted assertion: ' + name + '\n' + result['output'])
            receipts.append(dict(name=name, target=target, removed=before, replacement=after,
                mutant_sha256=digest(mutant.encode('utf-8')), killed=True, **result))
    finally:
        # Validate the resolved recursive-cleanup target, then let TemporaryDirectory clean its own child.
        if not temporary_path.is_relative_to(HERE.resolve()) or temporary_path == HERE.resolve():
            raise AssertionError('unsafe temporary cleanup target')
        temporary.cleanup()
    if (HERE / 'consistency.py').read_bytes() != source or (HERE / 'test_consistency.py').read_bytes() != tests:
        raise AssertionError('intact source changed during isolated controls')
    restored = run_tests(HERE)
    if restored['exit_code'] or 'Ran 32 tests' not in restored['output']:
        raise AssertionError('intact suite must run all 32 tests after mutations')
    receipt = dict(pass_all=True, synthetic_only=True, real_measurements_read=False,
        isolated_source_mutations=True, source_sha256=digest(source), tests_sha256=digest(tests),
        control_source_sha256=digest(Path(__file__).read_bytes()), controls=len(receipts),
        intact_before=original, mutations=receipts, intact_after=restored)
    (HERE / 'controls.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(pass_all=True, tests=32, killed=len(receipts), source_sha256=digest(source))))


if __name__ == '__main__':
    main()
