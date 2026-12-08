"""Opened-development diagnostic: freeze measured decisions before label joins."""
from __future__ import annotations

import argparse
import csv
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'casmi_submission_readiness_20261207/baseline-v1'
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
sys.path.insert(0, str(WORK))
from casmi.ranking import canonical_identity, mass_candidates
from consistency import neutral_hypotheses, consistency_summary, peak_cutoff_ledger

RANKING_SHA = '0849c987ee79b340356525cc22b9cf429e7562e3b397be56fb01279d346a8d0e'
CORE_SHA = 'e39c60cbc95a7048795e63580f2e042446deea4fd4e6f7ff61f5f0ecfaa36cb8'
PROTOCOL_SHA = '1fa5310506e8b1cac99abd9aa8b44911048d7ea565ead337f2fc24869ed10c98'
MEASURED = ['official_key', 'row_id', 'precursor_mz', 'adduct', 'ionization_mode',
            'ms2_mzs', 'ms2_normalized_intensities']


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def require(value, message):
    if not value:
        raise AssertionError(message)


def quantiles(values):
    a = np.asarray(values, float)
    return dict(zip(['min', 'median', 'p90', 'max'], map(float, np.quantile(a, [0, .5, .9, 1])))) if len(a) else None


def input_paths():
    return dict(groups=CACHE / 'pilot-v1/groups.json', spectra=CACHE / 'pilot-v1/spectra.parquet',
        identities=CACHE / 'baseline/official-train-identities.parquet',
        pool=CACHE / 'baseline/assets/casmi26-v2-pool/pool_meta.parquet',
        chemistry=CACHE / 'baseline/assets/casmi26-v3-models/code/casmi/chem.py',
        reservation=WORK / 'evidence/bit-holdout/reservation.csv',
        cohort=WORK / 'evidence/fold-holdout/cohort.csv')


def measure_queries(routing_keys, meta, masses, adduct_table, expected_counts):
    """Measured orchestration; refuses label columns and accepts no truth masks."""
    if set(meta.columns) != set(MEASURED):
        raise ValueError('only declared measured columns and routing identifiers are allowed')
    require(len(routing_keys) == len(expected_counts), 'query/count lengths differ')
    frame_by_key = {key: frame.sort_values('row_id') for key, frame in meta.groupby('official_key', sort=False)}
    decisions = []
    for i, key in enumerate(routing_keys):
        frame = frame_by_key.get(key, meta.iloc[:0])
        retained = frame.groupby('ionization_mode', sort=True).head(8)
        require(len(retained) == expected_counts[i], 'baseline retained view selection changed')
        simple = retained[['precursor_mz', 'adduct', 'ionization_mode']].to_dict('records')
        summary = consistency_summary(simple, adduct_table)
        mode_groups = []
        for mode, mode_frame in retained.groupby('ionization_mode', sort=True):
            by_mode = consistency_summary(mode_frame[['precursor_mz', 'adduct', 'ionization_mode']].to_dict('records'), adduct_table)
            mode_groups.append(dict(mode=mode, **by_mode))
        rows = []
        alternate_masses = []
        for row in retained.to_dict('records'):
            h = neutral_hypotheses(row['precursor_mz'], row['adduct'], row['ionization_mode'],
                                  adduct_table, include_double=True)
            alternate_masses += [x['neutral_mass'] for x in h['hypotheses'] if x['origin'] == 'charge_alternative']
            ledger = peak_cutoff_ledger(row['ms2_mzs'], row['ms2_normalized_intensities'], row['precursor_mz'])
            rows.append(dict(row_id=int(row['row_id']), precursor_mz=float(row['precursor_mz']),
                adduct=row['adduct'], mode=row['ionization_mode'], hypotheses=h, cutoff=ledger))
        added_raw = list(map(int, mass_candidates(masses, alternate_masses, ppm=10.)))
        # Independent interval arithmetic, no answer or candidate identities.
        direct = np.zeros(len(masses), bool)
        for m in alternate_masses:
            direct |= (masses >= m * (1 - 1e-5)) & (masses <= m * (1 + 1e-5))
        require(added_raw == list(map(int, np.flatnonzero(direct))), 'branch retrieval mismatch')
        decisions.append(dict(opaque_id=f'dev-{i:04d}', opened_rows=len(frame), retained_rows=len(retained),
            excluded_by_view_cap=len(frame)-len(retained), consistency=summary,
            mode_merge_groups=mode_groups, measurements=rows,
            alternative_raw_pids=added_raw, automatic_charge_correction=False))
    return decisions


def run(output):
    require(not output.exists(), 'output exists: keep the previous receipt, choose a new directory')
    output.mkdir(parents=True)
    require(sha(HERE / 'PROTOCOL.md') == PROTOCOL_SHA, 'declared protocol changed')
    require(sha(WORK / 'casmi/ranking.py') == RANKING_SHA, 'ranking helper changed')
    require(sha(HERE / 'consistency.py') == CORE_SHA, 'diagnostic core changed')
    paths = input_paths()
    hashes = {name: sha(path) for name, path in paths.items()}
    require(hashes == read(BASE / 'coverage-diagnosis.json')['inputs'], 'opened input hashes changed')
    groups = read(paths['groups'])
    with paths['reservation'].open(newline='', encoding='utf-8') as stream:
        reservation_rows = list(csv.DictReader(stream))
        reserved = {r['official_key'] for r in reservation_rows}
        reservation_roles = dict(Counter(r['role'] for r in reservation_rows))
    with paths['cohort'].open(newline='', encoding='utf-8') as stream:
        cohort = {r['official_key'] for r in csv.DictReader(stream)}
    routing_keys = [g['key'] for g in groups]
    require(len(groups) == len(set(routing_keys)) == 1280 and set(routing_keys) == cohort,
            'opened cohort changed')
    require(not cohort.intersection(reserved) and len(reserved) == len(reservation_rows) == 53501,
            'reserved-pool boundary differs')
    require(reservation_roles == {'train_pool': 47357, 'validation': 2048, 'test': 4096},
            'reservation roles differ')
    membership = pd.read_parquet(paths['spectra'], columns=['official_key'])
    require(set(membership.official_key).issubset(cohort), 'measurement outside opened cohort')
    freeze = dict(started_utc=datetime.now(timezone.utc).isoformat(), protocol_sha256=PROTOCOL_SHA,
        source_sha256=sha(__file__), core_sha256=CORE_SHA, ranking_helper_sha256=RANKING_SHA, input_sha256=hashes,
        measured_columns=MEASURED, fresh_holdout_sealed=True, reservation_roles=reservation_roles,
        ms1_envelope_available=False,
        baseline_adapter_sha256=sha(BASE / 'inference_adapter.py'),
        baseline_notebook_sha256=sha(BASE / 'notebook/voracity-casmi-spectrum-relationships.ipynb'),
        disclosure='Known case motivated charge-two probe; all results are retrospective development evidence.')
    write(output / 'freeze.json', freeze)
    meta = pd.read_parquet(paths['spectra'], columns=MEASURED)
    masses = pd.read_parquet(paths['pool'], columns=['mass']).mass.to_numpy(float)
    require(np.isfinite(masses).all() and np.all(np.diff(masses) >= 0), 'invalid catalog mass index')
    spec = importlib.util.spec_from_file_location('pinned_chemistry', paths['chemistry'])
    chem = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chem)
    decisions = measure_queries(routing_keys, meta, masses, chem.ADDUCTS, [g['spectra'] for g in groups])
    # The measurement-only decision artifact is persisted before truth comparison.
    decision_path = output / 'measured-decisions.json'
    write(decision_path, decisions)
    decision_sha = sha(decision_path)
    write(output / 'decision-freeze.json', dict(decisions_sha256=decision_sha,
        created_utc=datetime.now(timezone.utc).isoformat(), answer_comparison_started=False))

    pool = pd.read_parquet(paths['pool'], columns=['smiles'])
    identity = pd.read_parquet(paths['identities'], columns=['smiles', 'official_key'])
    key_by_smiles = dict(zip(identity.smiles, identity.official_key))
    identity_by_pid = {}

    def identify(pid):
        if pid not in identity_by_pid:
            smiles = str(pool.iloc[pid].smiles)
            identity_by_pid[pid] = key_by_smiles.get(smiles) or canonical_identity(smiles)
        return identity_by_pid[pid]

    scored = []
    for i, (group, decision) in enumerate(zip(groups, decisions)):
        original = list(group['candidates'])
        keys = set(original)
        added = []
        new_raw = sorted(set(decision['alternative_raw_pids']) - set(map(int, group['pids'])))
        for pid in new_raw:
            candidate = identify(pid)
            if candidate and candidate not in keys:
                keys.add(candidate)
                added.append(candidate)
        require(set(original).issubset(keys), 'original candidate was removed')
        covered_before = group['key'] in original
        covered_after = group['key'] in keys
        scored.append(dict(opaque_id=decision['opaque_id'], candidates_before=len(original),
            candidates_after=len(keys), added_candidates=len(added),
            added_distractors=sum(k != group['key'] for k in added),
            raw_additions=len(new_raw), covered_before=covered_before, covered_after=covered_after,
            newly_available=(not covered_before and covered_after)))
    write(output / 'answer-comparison.json', scored)
    require(sha(decision_path) == decision_sha, 'measurement decisions changed during answer comparison')
    require(sha(BASE / 'inference_adapter.py') == freeze['baseline_adapter_sha256'], 'baseline changed')
    require(sha(BASE / 'notebook/voracity-casmi-spectrum-relationships.ipynb') == freeze['baseline_notebook_sha256'], 'notebook changed')
    require(sha(paths['reservation']) == hashes['reservation'], 'reservation changed')
    require(sha(HERE / 'consistency.py') == CORE_SHA, 'diagnostic core changed during run')
    require(sha(WORK / 'casmi/ranking.py') == RANKING_SHA, 'ranking helper changed during run')
    flat = [(d['opaque_id'], r) for d in decisions for r in d['measurements']]
    clipped = [(key, r) for key, r in flat if r['cutoff']['removed_positive_peak_count'] > 0]
    total_i = sum(r['cutoff']['total_positive_intensity'] for _, r in flat)
    removed_i = sum(r['cutoff']['removed_positive_intensity'] for _, r in flat)
    merge_groups = [(d['opaque_id'], g) for d in decisions for g in d['mode_merge_groups']]
    # Ledger is explicit below; do not infer charge from any flag.
    summary = dict(kind='retrospective opened-development charge/availability diagnostic',
        protocol_sha256=PROTOCOL_SHA, freeze_sha256=sha(output / 'freeze.json'),
        decisions_sha256=decision_sha, answer_comparison_sha256=sha(output / 'answer-comparison.json'),
        queries=len(groups), opened_rows=len(meta), retained_rows=len(flat),
        rows_not_used_by_view_cap=sum(d['excluded_by_view_cap'] for d in decisions),
        no_measurement_queries=[d['opaque_id'] for d in decisions if not d['retained_rows']],
        query_consistency_status_counts=pd.Series([d['consistency']['status'] for d in decisions]).value_counts().to_dict(),
        no_common_mass_queries=[d['opaque_id'] for d in decisions if d['consistency'].get('no_common_mass')],
        same_polarity_merge_groups=len(merge_groups),
        merge_groups_with_multiple_adducts=sum(g['original_species_count'] > 1 for _, g in merge_groups),
        merge_groups_without_common_mass=sum(g['no_common_mass'] is True for _, g in merge_groups),
        queries_with_incompatible_same_polarity_merges=sorted({k for k, g in merge_groups if g['no_common_mass'] is True}),
        cutoff=dict(rows_with_removed_positive_peaks=len(clipped),
            queries_with_removed_positive_peaks=len({key for key, _ in clipped}),
            positive_peaks_removed=sum(r['cutoff']['removed_positive_peak_count'] for _, r in flat),
            positive_peaks_total=sum(r['cutoff']['positive_peak_count'] for _, r in flat),
            removed_intensity_fraction_pooled=removed_i / total_i if total_i else None,
            pooled_intensity_caveat='Input intensities are normalized per spectrum; this is not an absolute ion-current fraction.',
            per_spectrum_fraction_quantiles=quantiles([r['cutoff']['removed_intensity_fraction'] for _, r in flat if r['cutoff']['removed_intensity_fraction'] is not None]),
            lead_case=[r for key, r in flat if key == 'dev-0283']),
        hypothesis_status_counts=pd.Series([r['hypotheses']['status'] for _, r in flat]).value_counts().to_dict(),
        original_candidates=sum(s['candidates_before'] for s in scored),
        union_candidates=sum(s['candidates_after'] for s in scored),
        added_candidates=sum(s['added_candidates'] for s in scored),
        added_distractors=sum(s['added_distractors'] for s in scored),
        affected_queries=sum(s['added_candidates'] > 0 for s in scored),
        affected_previously_covered_queries=sum(s['added_candidates'] > 0 and s['covered_before'] for s in scored),
        recall_before=sum(s['covered_before'] for s in scored) / len(scored),
        recall_after=sum(s['covered_after'] for s in scored) / len(scored),
        correct_before=sum(s['covered_before'] for s in scored), correct_after=sum(s['covered_after'] for s in scored),
        newly_available=[s['opaque_id'] for s in scored if s['newly_available']],
        lost_answers=[s['opaque_id'] for s in scored if s['covered_before'] and not s['covered_after']],
        empty_before=sum(s['candidates_before'] == 0 for s in scored),
        empty_after=sum(s['candidates_after'] == 0 for s in scored),
        added_candidate_quantiles=quantiles([s['added_candidates'] for s in scored]),
        fresh_holdout_sealed=True, no_model_fit=True, no_ranking_score_computed=True,
        no_baseline_change=True, automatic_charge_corrections=0,
        output_directory=str(output))
    write(output / 'summary.json', summary)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    run(parser.parse_args().output.resolve())
