"""Execute real isolated source removals; assertion failures, never import errors.

Only temporary copies inside this research directory are mutated. The original
source is checked byte-for-byte after every control and the complete intact
suite is run before and after. A mutant passing or failing for an error aborts.
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'compatibility.py'
TESTS = HERE / 'test_compatibility.py'


CONTROLS = [
    ('all_candidate_gate', 'LedgerTests.test_partial_compatibility_is_per_cell_not_all_candidates', [
        ('    return dict(candidate_ids=candidate_ids,',
         "    metadata_eligible = [[all(column) for column in zip(*metadata_eligible)] for _ in candidate_ids]\n    return dict(candidate_ids=candidate_ids,")]),
    ('mass_window_removed', 'LedgerTests.test_outside_mass_is_flag_not_false_molecule_or_zero_score', [
        ('in_window = abs(candidate_mass - observed_mass) / observed_mass * 1e6 <= tolerance', 'in_window = True')]),
    ('polarity_check_bypassed', 'LedgerTests.test_polarity_conflict_is_not_eligible', [
        ("row['ionization_mode'], adduct_table, include_double=False)",
         "('positive' if row['adduct'].endswith('+') else 'negative'), adduct_table, include_double=False)")]),
    ('unsupported_charge_admitted', 'LedgerTests.test_double_charge_known_mass_remains_unsupported', [
        ("SUPPORTED_ADDUCTS = frozenset(('[M+H]+', '[M-H]-'))",
         "SUPPORTED_ADDUCTS = frozenset(('[M+H]+', '[M-H]-', '[M+2H]2+', '[M-2H]2-', '[M+Na]+'))")]),
    ('rectangular_columns_dropped', 'LedgerTests.test_rectangular_scope_preserves_all_original_ids', [
        ('mass_state.append(cells)', 'mass_state.append(cells[:1])')]),
    ('known_only_denominator', 'BoundTests.test_missingness_keeps_whole_query_denominator', [
        ('normalized = _weights(weights, len(scores))',
         'normalized = _weights([1. if value is not None else 0. for value in values], len(scores))')]),
    ('unknown_imputed_perfect', 'BoundTests.test_unknown_does_not_create_certified_win', [
        ('value = None if score is None else _number(score)', 'value = 1. if score is None else _number(score)')]),
    ('unknown_imputed_zero', 'BoundTests.test_unknown_does_not_create_certified_win', [
        ('value = None if score is None else _number(score)', 'value = 0. if score is None else _number(score)')]),
    ('lower_only_preference', 'BoundTests.test_lower_only_comparison_is_not_preference', [
        ('if left_lower > right_upper + DOMINANCE_TOLERANCE:', 'if left_lower > right_lower + DOMINANCE_TOLERANCE:'),
        ('if right_lower > left_upper + DOMINANCE_TOLERANCE:', 'if right_lower > left_lower + DOMINANCE_TOLERANCE:')]),
    ('midpoint_preference', 'BoundTests.test_overlapping_or_equal_bounds_unresolved', [
        ('if left_lower > right_upper + DOMINANCE_TOLERANCE:', 'if left_lower + left_upper > right_lower + right_upper + DOMINANCE_TOLERANCE:'),
        ('if right_lower > left_upper + DOMINANCE_TOLERANCE:', 'if right_lower + right_upper > left_lower + left_upper + DOMINANCE_TOLERANCE:')]),
    ('label_boundary_removed', 'LedgerTests.test_label_and_structure_fields_are_refused', [
        ('set(row) != SPECTRUM_FIELDS', 'not SPECTRUM_FIELDS.issubset(row)')]),
    ('different_scopes_compared', 'BoundTests.test_fingerprint_binds_order_and_ids', [
        ('if left_scope != right_scope:', 'if False:')]),
    ('fingerprint_scope_not_verified', 'BoundTests.test_mutated_fingerprint_payload_refused', [
        ("if bounds['comparison_fingerprint'] != fingerprint:", 'if False:'),
        ('return lower, upper, fingerprint', "return lower, upper, bounds['comparison_fingerprint']")]),
    ('objective_not_bound', 'BoundTests.test_fingerprint_binds_weights_and_objective', [
        ("normalized_weights=normalized_weights, objective_id=objective_id)",
         "normalized_weights=normalized_weights, objective_id='unbound')")]),
    ('outside_or_uncomputed_score_zero', 'LedgerTests.test_outside_mass_is_flag_not_false_molecule_or_zero_score', [
        ('scores=[[None for _ in spectrum_ids] for _ in candidate_ids],',
         'scores=[[0. for _ in spectrum_ids] for _ in candidate_ids],')]),
    ('always_unresolved', 'BoundTests.test_fully_measured_win_and_masked_version', [
        ("        return 'left'", "        return 'unresolved'"),
        ("        return 'right'", "        return 'unresolved'")]),
    ('numeric_guard_removed', 'BoundTests.test_numerical_boundary_tolerance_fixed', [
        ('DOMINANCE_TOLERANCE = 1e-12', 'DOMINANCE_TOLERANCE = 0.')]),
    ('known_zero_made_unknown', 'BoundTests.test_known_zero_distinct_from_unknown', [
        ('value = None if score is None else _number(score)', 'value = None if score is None or score == 0 else _number(score)'),
        ('if score is not None and (value is None or not 0 <= value <= 1):',
         'if score is not None and score != 0 and (value is None or not 0 <= value <= 1):')]),
]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def run(directory, test='test_compatibility'):
    command = [sys.executable, '-B', '-m', 'unittest', '-v', test]
    completed = subprocess.run(command, cwd=directory, capture_output=True, text=True, timeout=60)
    return dict(command=command, exit_code=completed.returncode,
                output=completed.stdout + completed.stderr)


def main():
    original = SOURCE.read_bytes()
    tests = TESTS.read_bytes()
    source = original.decode('utf-8')
    before = run(HERE)
    if before['exit_code'] != 0:
        raise RuntimeError('intact suite is not green before controls: ' + before['output'])
    receipts = []
    for name, target, replacements in CONTROLS:
        mutated = source
        for old, new in replacements:
            if mutated.count(old) != 1:
                raise RuntimeError(name + ': mutation anchor must occur exactly once')
            mutated = mutated.replace(old, new, 1)
        directory = Path(tempfile.mkdtemp(prefix='control-', dir=HERE)).resolve()
        if directory.parent != HERE:
            raise RuntimeError('temporary control directory escaped research workspace')
        try:
            (directory / 'compatibility.py').write_text(mutated, encoding='utf-8')
            (directory / 'test_compatibility.py').write_bytes(tests)
            result = run(directory, 'test_compatibility.' + target)
            method = target.split('.')[-1]
            assertion_failed = ('FAIL: ' + method) in result['output']
            if (result['exit_code'] == 0 or not assertion_failed or
                'ERROR:' in result['output'] or 'Ran 1 test' not in result['output']):
                raise RuntimeError(name + ': intended assertion did not kill mutant: ' + result['output'])
            receipts.append(dict(name=name, target=target, killed=True,
                original_source_sha256=digest(original),
                mutant_source_sha256=digest((directory / 'compatibility.py').read_bytes()),
                replacements=[dict(old=old, new=new) for old, new in replacements], **result))
            print('KILLED ' + name, flush=True)
        finally:
            checked = directory.resolve()
            if checked.parent != HERE or not checked.name.startswith('control-'):
                raise RuntimeError('refusing cleanup outside verified temporary control directory')
            shutil.rmtree(checked)
        if SOURCE.read_bytes() != original or TESTS.read_bytes() != tests:
            raise RuntimeError('original source or tests changed during controls')
    after = run(HERE)
    if after['exit_code'] != 0 or SOURCE.read_bytes() != original:
        raise RuntimeError('restored intact suite is not green or original source changed')
    payload = dict(schema='source_removal_controls_v1', python=sys.version,
        source_sha256=digest(original), test_sha256=digest(tests),
        control_script_sha256=digest(Path(__file__).read_bytes()),
        intact_before=before, controls=receipts, intact_after=after,
        killed=len(receipts), original_source_unchanged=True)
    (HERE / 'controls.json').write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')
    print(f'{len(receipts)}/{len(CONTROLS)} mutants killed; intact suite green before and after', flush=True)


if __name__ == '__main__':
    main()
