"""Independent read-only audit of completed frozen F3 ranking outputs.

No fitting occurs. Saved coefficients are replayed on their designated rows;
scales and stationarity are independently reconstructed from training rows.
This auxiliary audit is deliberately outside the pre-fit feature freeze.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
os.environ['OMP_NUM_THREADS'] = '2'
os.environ['OPENBLAS_NUM_THREADS'] = '2'
from pathlib import Path
import time
import numpy as np

from run_ranking import (HERE, WORK, RESERVATION, KAPPA, PENALTIES, METHODS,
                         load_inputs, read, sha, offsets, validate_partition,
                         score_digest, choose, paired_report, write)
from casmi.rank_certified import RankProblem


def reconstruct_centering(data, matrix, available):
    centered = np.array(matrix, dtype=float, copy=True, order='K')
    for qi, (start, stop) in enumerate(zip(data.starts[:-1], data.starts[1:])):
        if stop > start:
            centered[start:stop] -= np.mean(centered[start:stop], axis=0)
        if not available[qi]:
            centered[start:stop] = 0.
    return centered


def reconstruct_scale(data, centered, training, available):
    usable = [qi for qi in training if available[qi] and data.lengths[qi] > 0]
    if not usable:
        return np.ones(centered.shape[1])
    per_molecule = [np.mean(centered[data.starts[qi]:data.starts[qi + 1]] ** 2, axis=0) for qi in usable]
    return np.maximum(np.sqrt(np.mean(per_molecule, axis=0)), 1e-6)


def audit_model(data, matrix, offset, training, external, available, model):
    target = data.rows(external)
    if model['zero']:
        scores = offset.copy()
        certificate = None
    else:
        assert model['kappa'] == KAPPA and model['penalty'] in PENALTIES
        assert model['external_ids'] == external
        assert model['feature_dimension'] == matrix.shape[1]
        centered = reconstruct_centering(data, matrix, available)
        scale = reconstruct_scale(data, centered, training, available)
        np.testing.assert_array_equal(scale, np.asarray(model['scale']))
        theta = np.asarray(model['coefficients'], dtype=float)
        assert theta.shape == scale.shape and np.isfinite(theta).all()
        scaled = centered / scale
        scores = offset.copy()
        scores[target] += scaled[target] @ theta
        # This equality must arise from zero correction, not a post-hoc rescue.
        for qi in external:
            if not available[qi]:
                a, b = data.starts[qi:qi + 2]
                np.testing.assert_array_equal(scores[a:b], offset[a:b])
                scores[a:b] = offset[a:b]  # Preserve signed-zero baseline bytes too.
        eligible = [qi for qi in training if available[qi] and data.lengths[qi] > 1
                    and data.groups[qi]['key'] in data.groups[qi]['candidates']]
        assert eligible == model['training_ids']
        certificate = None
        if eligible:
            rows = data.rows(eligible)
            starts = np.r_[0, np.cumsum(data.lengths[eligible])[:-1]]
            truth = np.asarray([start + data.groups[qi]['candidates'].index(data.groups[qi]['key'])
                                for start, qi in zip(starts, eligible)])
            problem = RankProblem(scaled[rows], offset[rows], starts, truth, model['penalty'])
            objective, gradient = problem.evaluate(theta, tuple(range(matrix.shape[1])), hessian=False)
            gap = float(gradient @ gradient / (2 * model['penalty']))
            saved = model['certificate']
            assert np.isfinite(objective) and np.isfinite(gap)
            assert saved['strong_convexity'] == model['penalty']
            assert saved['tolerance'] == 1e-10 and gap <= saved['tolerance']
            np.testing.assert_allclose(gap, saved['gap_bound'], rtol=1e-10, atol=1e-18)
            np.testing.assert_allclose(float(np.linalg.norm(gradient)), saved['gradient_norm'], rtol=1e-10, atol=1e-15)
            certificate = dict(objective=objective, recomputed_gap_bound=gap,
                               stored_gap_bound=saved['gap_bound'], training_molecules=len(eligible))
        else:
            np.testing.assert_array_equal(theta, np.zeros_like(theta))
            assert model['certificate'] is None
    assert score_digest(scores[target]) == model['candidate_scores_sha256'], 'candidate score bytes changed'
    rr = data.scores(scores, external)
    assert rr == model['rr'], 'reciprocal ranks changed'
    if 'mrr' in model:
        assert float(np.mean(list(rr.values()))) == model['mrr']
    return certificate


def audit(bank, output):
    began = time.perf_counter()
    data, base, matrices, available, fresh, inputs = load_inputs(bank)
    frozen = read(output / 'ranking-freeze.json')
    assert frozen['inputs'] == inputs
    for name, digest in frozen['sources'].items():
        assert sha(HERE / name) == digest, ('ranking source changed', name)
    correction = frozen['numerical_replay_correction']
    assert correction['source_copy_order'] == 'K'
    assert correction['model_and_hyperparameters_unchanged'] is True
    for name, digest in correction['correction_sources'].items():
        assert sha(HERE / name) == digest, ('replay correction source changed', name)
    assert correction['replay_control_sha256'] == sha(HERE / 'replay-controls.json')
    assert correction['diagnosis_sha256'] == sha(HERE / 'replay-layout-diagnosis.json')
    assert correction['original_partial_freeze_sha256'] == sha(bank / 'evidence/ranking-freeze.json')
    assert sha(output / 'base-protocol/ranking-freeze.json') == correction['original_partial_freeze_sha256']
    partial = read(output / 'partial-parity.json')
    assert partial['unchanged_models'] == 13
    for name, digest in correction['original_partial_outputs_sha256'].items():
        assert sha(bank / 'evidence' / name) == digest == partial['original_files_sha256'][name]
        assert sha(output / name) == partial['corrected_files_sha256'][name]
    assert frozen['config']['kappa'] == KAPPA
    assert frozen['config']['penalties'] == list(PENALTIES)
    ranking_hash = sha(output / 'ranking-freeze.json')
    index = {group['key']: qi for qi, group in enumerate(data.groups)}
    all_scores = {name: {} for name in ('baseline',) + tuple(matrices)}
    certificates = []
    replays = 0
    choice_checks = 0
    zero_choices = 0
    zero_counts = {name: 0 for name in matrices}
    for fold in range(5):
        prior = read(WORK / f'evidence/ranking-development-v2/fold-{fold}.json')
        validate_partition(prior['train'], prior['test'], prior['inner_validation'], fresh)
        training = [index[key] for key in prior['train']]
        external = [index[key] for key in prior['test']]
        hold = [index[key] for key in prior['inner_validation']]
        fit = [qi for qi in training if qi not in set(hold)]
        inner = offsets(data, base, prior['inner_stage'], fit, hold)
        outer = offsets(data, base, prior['outer_stage'], training, external)
        inner_rr = data.scores(inner, hold)
        outer_rr = data.scores(outer, external)
        result = read(output / f'fold-{fold}.json')
        assert result['ranking_freeze_sha256'] == ranking_hash
        assert result['training'] == training and result['external'] == external
        assert result['inner_validation'] == hold
        assert result['scores']['baseline'] == outer_rr
        assert set(result['outer_models']) == set(result['inner_options']) == set(matrices)
        for name, matrix in matrices.items():
            options = result['inner_options'][name]
            assert len(options) == 1 + len(PENALTIES)
            assert options[0] == dict(zero=True, mrr=float(np.mean(list(inner_rr.values()))), rr=inner_rr)
            assert [option['penalty'] for option in options[1:]] == list(PENALTIES)
            for option in options[1:]:
                certificate = audit_model(data, matrix, inner, fit, hold, available, option)
                if certificate: certificates.append(dict(fold=fold, method=name, stage='inner', penalty=option['penalty'], **certificate))
                replays += 1
            selected = choose(options)
            expected_choice = {key: value for key, value in selected.items() if key in ('zero', 'penalty', 'kappa', 'mrr')}
            assert result['choices'][name] == expected_choice
            model = result['outer_models'][name]
            assert model['zero'] == selected['zero']
            if not selected['zero']:
                assert model['penalty'] == selected['penalty'] and model['kappa'] == selected['kappa']
            else:
                zero_choices += 1
                zero_counts[name] += 1
            certificate = audit_model(data, matrix, outer, training, external, available, model)
            if certificate: certificates.append(dict(fold=fold, method=name, stage='outer', penalty=model['penalty'], **certificate))
            replays += 1
            choice_checks += 1
            assert result['scores'][name] == model['rr']
        for name in all_scores:
            assert not all_scores[name].keys() & result['scores'][name].keys()
            all_scores[name].update(result['scores'][name])
    assert all(len(scores) == 1280 for scores in all_scores.values())
    summary = read(output / 'results.json')
    assert summary['ranking_freeze_sha256'] == ranking_hash
    assert summary['molecules'] == 1280
    assert summary['available_queries'] == int(available.sum())
    assert summary['baseline_fallback_queries'] == int((~available).sum())
    assert summary['zero_selections'] == zero_counts
    for name, scores in all_scores.items():
        assert summary['mrr'][name] == float(np.mean(list(scores.values())))
        assert summary['top1'][name] == sum(value == 1 for value in scores.values())
    for key, saved in summary['comparisons'].items():
        first, second = key.split('_minus_')
        assert saved == paired_report(all_scores[first], all_scores[second]), ('paired comparison changed', key)
    assert sha(WORK / 'evidence/bit-holdout/reservation.csv') == RESERVATION
    report = dict(pass_all=True, scope='independent replay and training-only stationarity; no refitting',
                  score_vectors_replayed=replays, inner_choices_verified=choice_checks,
                  zero_outer_choices=zero_choices, nonzero_certificates_recomputed=len(certificates),
                  max_recomputed_gap=max((c['recomputed_gap_bound'] for c in certificates), default=0.),
                  molecules=1280, candidate_entries=int(data.starts[-1]),
                  available=int(available.sum()), fallback=int((~available).sum()),
                  pair_intervals_recomputed=len(summary['comparisons']), holdout_sealed=True,
                  reservation_sha256=RESERVATION, source_sha256=sha(Path(__file__)),
                  ranking_freeze_sha256=ranking_hash, results_sha256=sha(output / 'results.json'),
                  replay_control_sha256=sha(HERE / 'replay-controls.json'),
                  partial_parity_sha256=sha(output / 'partial-parity.json'),
                  original_completed_models_unchanged=partial['unchanged_models'],
                  fold_sha256={str(fold): sha(output / f'fold-{fold}.json') for fold in range(5)},
                  certificates=certificates, seconds=time.perf_counter() - began)
    write(output / 'audit.json', report)
    print(json.dumps({key: value for key, value in report.items() if key != 'certificates'}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--bank', type=Path, default=HERE / 'energy-v2')
    parser.add_argument('--output', type=Path, default=HERE / 'energy-v2/evidence-replay-v2')
    args = parser.parse_args()
    audit(args.bank.resolve(), args.output.resolve())
