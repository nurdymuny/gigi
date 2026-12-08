"""Audited replay-only amendment around the unchanged F3 ranking experiment."""
from __future__ import annotations

import argparse
from pathlib import Path
import time
from run_energy_ranking import HERE, preflight, read, sha, require_equal

CORRECTION_FILES = ('replay_layout.py', 'test_replay_layout.py', 'check_replay_controls.py',
                    'run_replay_ranking.py', 'audit_ranking.py', 'REPLAY_AMENDMENT.md',
                    'diagnose_replay_layout.py')


def correction_receipt():
    control_path = HERE / 'replay-controls.json'
    control = read(control_path)
    require_equal(control['baseline_pass'], True, 'intact replay regression failed')
    require_equal(control['restored_pass'], True, 'restored replay regression failed')
    require_equal(set(control['mutants']), {'restore_c_order_copy'}, 'replay source-removal control missing')
    require_equal(control['mutants']['restore_c_order_copy']['killed'], True, 'C-order replay mutant survived')
    for name, digest in control['sources'].items():
        require_equal(sha(HERE / name), digest, 'replay control source changed: ' + name)
    diagnosis_path = HERE / 'replay-layout-diagnosis.json'
    diagnosis = read(diagnosis_path)
    require_equal(diagnosis['keep_order_bit_exact'], True, 'real failed-fit diagnosis did not recover exact replay')
    require_equal(diagnosis['original_score_sha256'], diagnosis['keep_order_replay_sha256'], 'diagnosed replay hash mismatch')
    require_equal(diagnosis['reciprocal_ranks_unchanged'], True, 'diagnosed arithmetic change affected ranks')
    require_equal(diagnosis['source_sha256'], sha(HERE / 'diagnose_replay_layout.py'), 'diagnosis source changed')
    return dict(replay_control_sha256=sha(control_path), diagnosis_sha256=sha(diagnosis_path),
                correction_sources={name: sha(HERE / name) for name in CORRECTION_FILES},
                change='replay copying only: retain frozen fitter input memory order',
                source_copy_order='K', model_and_hyperparameters_unchanged=True,
                amendment_timing='after thirteen fold-0 pipelines, before complete F3 results')


def verify_partial_outputs(output, original, write):
    checks = []
    for old_path in sorted(original.glob('fold-*.json')):
        old = read(old_path)
        new_path = output / old_path.name
        new = read(new_path)
        require_equal(new['training'], old['training'], 'partial training split changed')
        require_equal(new['external'], old['external'], 'partial external split changed')
        require_equal(new['inner_validation'], old['inner_validation'], 'partial inner split changed')
        require_equal(new['scores']['baseline'], old['scores']['baseline'], 'partial baseline changed')
        for name, model in old['outer_models'].items():
            require_equal(new['outer_models'][name], model, 'previously completed model changed: ' + name)
            require_equal(new['choices'][name], old['choices'][name], 'previously completed choice changed: ' + name)
            require_equal(new['inner_options'][name], old['inner_options'][name], 'previously completed inner fits changed: ' + name)
            require_equal(new['scores'][name], old['scores'][name], 'previously completed ranks changed: ' + name)
            checks.append(dict(fold=old['fold'], pipeline=name))
    require_equal(len(checks), 13, 'unexpected original partial-run count')
    report = dict(unchanged_models=len(checks), checks=checks,
                  original_files_sha256={p.name: sha(p) for p in sorted(original.glob('fold-*.json'))},
                  corrected_files_sha256={p.name: sha(output / p.name) for p in sorted(original.glob('fold-*.json'))})
    write(output / 'partial-parity.json', report)
    return report


def main(bank, output, freeze_only=False):
    started = time.perf_counter()
    admission = preflight(bank)
    correction = correction_receipt()
    import run_ranking as runner
    from replay_layout import predict_preserving_order
    original_freeze = runner.freeze
    original = Path(bank) / 'evidence'
    original_freeze_path = original / 'ranking-freeze.json'
    correction['original_partial_freeze_sha256'] = sha(original_freeze_path)
    correction['original_partial_outputs_sha256'] = {p.name: sha(p) for p in sorted(original.glob('fold-*.json'))}
    correction['original_failed_log_sha256'] = sha(HERE / 'ranking-run.log')

    def amended_freeze(destination, inputs, matrices):
        destination = Path(destination)
        base_dir = destination / 'base-protocol'
        base_hash = original_freeze(base_dir, inputs, matrices)
        require_equal(base_hash, sha(original_freeze_path), 'base protocol differs from rejected original run')
        record = read(base_dir / 'ranking-freeze.json')
        record['sources'].update(correction['correction_sources'])
        record['numerical_replay_correction'] = correction
        target = destination / 'ranking-freeze.json'
        if target.exists():
            require_equal(read(target), record, 'amended ranking freeze changed')
        else:
            runner.write(target, record)
        return sha(target)

    runner.freeze = amended_freeze
    runner.predict_saved = predict_preserving_order
    runner.write(Path(output) / 'v2-admission.json', dict(admission, replay_correction=correction))
    runner.run(Path(bank), Path(output), freeze_only)
    if not freeze_only:
        partial = verify_partial_outputs(Path(output), original, runner.write)
        runner.write(Path(output) / 'run-timing.json', dict(wall_seconds=time.perf_counter() - started,
                     includes='admission, opened-bank loading, all fits, exact replays, paired intervals, partial parity',
                     excludes='initial interrupted run, energy bank construction and independent final audit',
                     original_completed_models_unchanged=partial['unchanged_models']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--bank', type=Path, default=HERE / 'energy-v2')
    parser.add_argument('--output', type=Path, default=HERE / 'energy-v2/evidence-replay-v2')
    parser.add_argument('--freeze-only', action='store_true')
    args = parser.parse_args()
    main(args.bank.resolve(), args.output.resolve(), args.freeze_only)
