"""Admit only the audited energy-v2 bank to the unchanged frozen ranker."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require_equal(actual, expected, message):
    if actual != expected:
        raise ValueError(message)


def preflight(bank):
    """Verify completed audits before importing the fitter or opened arrays."""
    bank = Path(bank)
    frozen_path = bank / 'full-feature-freeze.json'
    frozen = read(frozen_path)
    require_equal(frozen.get('schema'), 2, 'ranking requires corrected energy-v2 schema; original bank is rejected')
    require_equal(frozen.get('mode'), 'full', 'ranking requires the full audited cohort')
    require_equal(frozen.get('no_ranking_outcomes_used'), True, 'energy correction must precede ranking outcomes')
    census_path = bank / 'full-census.json'
    census = read(census_path)
    energy_path = bank / 'energy-audit.json'
    energy = read(energy_path)
    require_equal(energy['mode'], 'full', 'smoke audit cannot admit the full cohort')
    require_equal(energy['freeze_sha256'], sha(frozen_path), 'energy audit freeze hash mismatch')
    require_equal(energy['census_sha256'], sha(census_path), 'energy audit census hash mismatch')
    require_equal(energy['source_script_sha256'], sha(HERE / 'audit_energy_bank.py'), 'energy audit source changed')
    require_equal(census['feature_freeze_sha256'], sha(frozen_path), 'v2 census freeze mismatch')
    for name, expected in {'queries': 1280, 'raw_energy_vector_roundtrips': 3951,
                           'energy_known_spectra': 2542, 'energy_slope_used_spectra': 2458,
                           'energy_slope_eligible_queries': 734, 'unknown_stratum_slope_samples': 0,
                           'unchanged_per_spectrum_arrays': 5120}.items():
        require_equal(energy[name], expected, 'approved energy audit count changed: ' + name)
    require_equal(energy['energy_status_counts'], dict(single_energy=2542, mixed_energy=961, missing=448),
                  'approved raw energy status counts changed')
    require_equal(energy['holdout_sealed'], True, 'energy audit lacks holdout seal')
    require_equal(energy['no_ranking_fit'], True, 'energy audit did not precede ranking')
    if not 0 <= energy['max_independent_reconstruction_error'] <= 1e-10:
        raise ValueError('independent energy reconstruction exceeds tolerance')

    solver_path = HERE / 'bank-audit.json'
    solver = read(solver_path)
    require_equal(solver['feature_freeze_sha256'], frozen['original_solver_freeze_sha256'], 'solver audit freeze mismatch')
    require_equal(solver['census_sha256'], frozen['original_solver_census_sha256'], 'solver audit census mismatch')
    require_equal(solver['source_script_sha256'], sha(HERE / 'audit_bank.py'), 'solver audit source changed')
    for name, expected in {'queries': 1280, 'common_queries': 940, 'baseline_fallbacks': 340,
                           'common_spectra': 3951, 'graphs_scored': 451872, 'oracle_certified': 451872,
                           'all_files_rehashed': True, 'holdout_sealed': True}.items():
        require_equal(solver[name], expected, 'solver bank audit count/status changed: ' + name)

    controls_path = HERE / 'ranking-controls.json'
    controls = read(controls_path)
    require_equal(controls['baseline_pass'], True, 'intact ranking controls failed')
    require_equal(controls['restored_pass'], True, 'restored ranking controls failed')
    require_equal(len(controls['mutants']), 4, 'ranking controls are incomplete')
    for name, result in controls['mutants'].items():
        require_equal(result['killed'], True, 'ranking source-removal control survived: ' + name)
    for name, digest in controls['sources'].items():
        require_equal(sha(HERE / name), digest, 'ranking control source changed: ' + name)

    feature_receipts = {}
    for filename, expected_count in (('feature-controls.json', 7), ('feature-controls-v2.json', 5)):
        receipt_path = HERE / filename
        receipt = read(receipt_path)
        require_equal(receipt['baseline_pass'], True, 'intact feature controls failed: ' + filename)
        require_equal(receipt['restored_pass'], True, 'restored feature controls failed: ' + filename)
        require_equal(len(receipt['mutants']), expected_count, 'feature controls are incomplete: ' + filename)
        for name, result in receipt['mutants'].items():
            require_equal(result['killed'], True, 'feature source-removal control survived: ' + name)
        for name, digest in receipt['sources'].items():
            require_equal(sha(HERE / name), digest, 'feature control source changed: ' + name)
        feature_receipts[filename] = sha(receipt_path)
    require_equal(feature_receipts['feature-controls-v2.json'], frozen['energy_control_sha256'],
                  'energy correction freeze does not match the verified controls')

    pipeline_path = HERE / 'pipeline-controls.json'
    pipeline = read(pipeline_path)
    require_equal(pipeline['baseline_pass'], True, 'intact relationship-to-ranker controls failed')
    require_equal(pipeline['restored_pass'], True, 'restored relationship-to-ranker controls failed')
    require_equal(len(pipeline['mutants']), 4, 'relationship-to-ranker controls are incomplete')
    for name, result in pipeline['mutants'].items():
        require_equal(result['killed'], True, 'relationship-to-ranker source control survived: ' + name)
    for name, digest in pipeline['sources'].items():
        require_equal(sha(HERE / name), digest, 'relationship-to-ranker control source changed: ' + name)
    return dict(schema=2, original_energy_aggregates_rejected=True, approved_v2_bank=str(bank.resolve()),
                energy_audit_sha256=sha(energy_path), solver_audit_sha256=sha(solver_path),
                ranking_controls_sha256=sha(controls_path), pipeline_controls_sha256=sha(pipeline_path),
                feature_control_receipts_sha256=feature_receipts,
                feature_freeze_sha256=sha(frozen_path),
                census_sha256=sha(census_path), preflight_source_sha256=sha(Path(__file__)))


def main(bank, output, freeze_only=False):
    record = preflight(bank)
    from run_ranking import run, write
    output = Path(output)
    write(output / 'v2-admission.json', record)
    run(Path(bank), output, freeze_only)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--bank', type=Path, default=HERE / 'energy-v2')
    parser.add_argument('--output', type=Path, default=HERE / 'energy-v2/evidence')
    parser.add_argument('--freeze-only', action='store_true')
    args = parser.parse_args()
    main(args.bank.resolve(), args.output.resolve(), args.freeze_only)
