"""Actual isolated source mutations; each must fail its named assertion."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
MUTANTS = (
    ('discard_selected_edges', 'parents = {tokens[parent] for parent in node.parents if parent in selected}',
     'parents = set()', 'test_parent_relationship_cannot_be_replaced_by_token_overlap'),
    ('discard_hypothesis_edges', 'hypothesis_edges.add((tokens[parent], child))',
     'pass', 'test_real_energy_controls_direction_not_row_order'),
    ('replace_identity_overlap_with_total_coverage',
     'return math.fsum(min(value, right.get(token, 0.)) for token, value in left.items())',
     'return min(math.fsum(left.values()), math.fsum(right.values()))',
     'test_cross_spectrum_identity_is_not_coverage'),
    ('omit_cross_view_identity_ablation', 'if identity_removed:', 'if False:',
     'test_identity_removal_preserves_within_spectrum_but_erases_correspondence'),
    ('destroy_all_cross_view_correspondence', 'if identity_removed:', 'if True:',
     'test_api_and_identical_positive_control'),
    ('pool_distinct_strata', 'and tuple(strata[i]) == tuple(strata[j])', '',
     'test_distinct_strata_never_pooled'),
    ('treat_unknown_metadata_as_matching',
     "return all(value is not None and str(value).strip().casefold() not in UNKNOWN for value in key)",
     'return True', 'test_unknown_metadata_does_not_match_unknown'),
    ('use_row_order_instead_of_energy',
     'energy_pairs = [(i,j) if energies[i] < energies[j] else (j,i)',
     'energy_pairs = [(i,j)', 'test_real_energy_controls_direction_not_row_order'),
    ('average_mixed_energy', 'return float(unique[0]) if len(unique) == 1 else None',
     'return float(values.mean())', 'test_mixed_missing_equal_energy_not_ordered'),
    ('drop_missing_pairs_from_denominator', 'energy_pairs = [(i,j) if energies[i] < energies[j] else (j,i)',
     'pairs = [(i,j) for i,j in pairs if descriptors[i] is not None and descriptors[j] is not None]\n    energy_pairs = [(i,j) if energies[i] < energies[j] else (j,i)',
     'test_missing_descriptor_keeps_scope_and_disables_block'),
    ('duplicate_child_mass_per_parent', 'edge_weights[parent, child] += weight / len(parents)',
     'edge_weights[parent, child] += weight', 'test_parent_mass_is_distributed_not_duplicated'),
    ('include_peak_index_in_fragment_identity', 'return fragment, shift',
     'return peak, fragment, shift', 'test_parse_token_ignores_peak_position'),
    ('admit_nonfinite_metadata',
     'if any(isinstance(value, (float, np.floating)) and not math.isfinite(float(value)) for value in key):',
     'if False:', 'test_nonfinite_metadata_is_unknown'),
)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(module_dir, test=None):
    name = 'test_fingerprint' + ('.FingerprintTests.' + test if test else '')
    command = [sys.executable, '-B', '-m', 'unittest', '-v', name]
    result = subprocess.run(command, cwd=module_dir, text=True, capture_output=True, timeout=60,
                            env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
    return dict(command=command, exit_code=result.returncode, output=result.stdout + result.stderr)


def main():
    source_path, test_path = HERE/'fingerprint.py', HERE/'test_fingerprint.py'
    source, tests = source_path.read_bytes(), test_path.read_bytes()
    baseline = run(HERE)
    if baseline['exit_code']:
        raise RuntimeError('intact suite failed: '+baseline['output'])
    local = HERE/'local-work'
    local.mkdir(exist_ok=True)
    receipts = {}
    for name, old, new, target in MUTANTS:
        text = source.decode('utf-8')
        if text.count(old) != 1:
            raise ValueError('mutation anchor not unique: '+name)
        with tempfile.TemporaryDirectory(prefix='fingerprint-mutant-',dir=local) as directory:
            path = Path(directory)
            (path/'fingerprint.py').write_text(text.replace(old,new),encoding='utf-8')
            (path/'test_fingerprint.py').write_bytes(tests)
            result = run(path,target)
            killed = result['exit_code'] != 0 and ('FAIL: '+target) in result['output'] and 'ERROR:' not in result['output']
            if not killed:
                raise RuntimeError('mutation survived or failed for wrong reason '+name+': '+result['output'])
            receipts[name] = dict(result,killed=True,target=target,mutant_source_sha256=sha(path/'fingerprint.py'))
        if source_path.read_bytes() != source or test_path.read_bytes() != tests:
            raise RuntimeError('intact source changed during controls')
        print('KILLED '+name,flush=True)
    restored = run(HERE)
    if restored['exit_code']:
        raise RuntimeError('restored tests failed')
    receipt = dict(baseline_pass=True,restored_pass=True,test_count=19,mutants=receipts,
        baseline=baseline,restored=restored,sources={p.name:sha(p) for p in (source_path,test_path,Path(__file__))},
        isolated_source_mutations=True,intact_sources_unchanged=True,no_measurements_read=True,
        initial_red=dict(exit_code=1,tool_chunk='7934a0',
                         failure='ModuleNotFoundError: No module named fingerprint',
                         timing='tests written and executed before fingerprint.py existed'))
    (HERE/'fingerprint-controls.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(f'{len(receipts)}/{len(MUTANTS)} source mutations killed; intact suites green before and after')


if __name__=='__main__':
    main()
