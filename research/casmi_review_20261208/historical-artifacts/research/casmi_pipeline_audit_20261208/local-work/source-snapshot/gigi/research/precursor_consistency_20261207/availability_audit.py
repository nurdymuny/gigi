"""Reconstruct availability from opened metadata and immutable prior receipts.

This does not read peak arrays, original training measurements, excluded rows,
fresh holdout measurements, or Kaggle inference inputs. It changes no policy.
"""
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
GIGI = HERE.parents[1]
WORK = GIGI.parent / 'voracity-casmi26'
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
F3 = GIGI / 'research/fragment_f3_20261207'
BASE = GIGI / 'research/casmi_submission_readiness_20261207/baseline-v1'


def sha(path):
    result = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(block)
    return result.hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def all_candidates_consistent(masses, observed):
    return bool(np.isfinite(observed) and observed > 0 and
                np.all(np.abs(np.asarray(masses) - observed) / observed * 1e6 <= 10))


def main():
    paths = dict(
        groups=CACHE / 'pilot-v1/groups.json',
        alignment=CACHE / 'bits-v1/development/view-alignment.json',
        cohort=WORK / 'evidence/fold-holdout/cohort.csv',
        cohort_audit=WORK / 'evidence/fold-holdout/audit.json',
        overlap=WORK / 'evidence/fold-holdout/peak-overlap-audit.json',
        feature_build=WORK / 'evidence/fold-holdout/feature-build.json',
        f2_freeze=WORK / 'evidence/fragment-f2/feature-freeze.json',
        f2_census=WORK / 'evidence/fragment-f2/common-spectrum-census.json',
        f2_diagnostics=WORK / 'evidence/fragment-f2/diagnostics.json',
        f3_census=F3 / 'energy-v2/full-census.json',
        energy_audit=F3 / 'energy-v2/energy-audit.json',
        ranking_audit=F3 / 'energy-v2/evidence-replay-v2/audit.json',
        adapter_audit=BASE / 'development-parity/audit.json',
        reservation=WORK / 'evidence/bit-holdout/reservation.csv',
        chemistry=CACHE / 'baseline/assets/casmi26-v3-models/code/casmi/chem.py',
        extract_source=WORK / 'scripts/build_rank_features.py',
        f2_source=WORK / 'scripts/build_fragment_f2.py',
        f2_graph_source=WORK / 'casmi/f2_fragment_graph.py',
        row_rule_source=WORK / 'casmi/fragment_graph.py',
        peak_digest_source=WORK / 'casmi/peaks.py',
        f3_source=F3 / 'build_bank.py')
    hashes = {name: sha(path) for name, path in paths.items()}
    read = lambda name: json.loads(paths[name].read_text(encoding='utf-8'))
    groups, alignment, overlap = read('groups'), read('alignment'), read('overlap')
    frozen, f2, f3 = read('f2_freeze'), read('f2_census'), read('f3_census')
    energy, ranking, adapter = read('energy_audit'), read('ranking_audit'), read('adapter_audit')
    require(hashes['groups'] == '26323348786ad683c088da000fb18f8cfc08bc6526a382092d7b87d4fb274022', 'group manifest changed')
    require(hashes['f2_census'] == '5b3f5eae5758a3937f85390bb4f5fbaa4922fe161e1de56cd62834dbf418624a', 'F2 census changed')
    require(hashes['f3_census'] == energy['census_sha256'], 'corrected F3 census changed')
    require(hashes['reservation'] == frozen['reservation'] == ranking['reservation_sha256'], 'reservation changed')
    require(hashes['chemistry'] == '99474f23d8a67040b0c0f8c70e73592a6f7f656f50103e350ca473451e2169f1', 'chemistry helper changed')
    require(hashes['f2_source'] == frozen['sources']['scripts\\build_fragment_f2.py'], 'F2 code changed')
    require(hashes['f2_graph_source'] == frozen['sources']['casmi\\f2_fragment_graph.py'], 'F2 mass gate changed')
    require(hashes['row_rule_source'] == frozen['sources']['casmi\\fragment_graph.py'], 'retained row rule changed')
    cohort = pd.read_csv(paths['cohort'])
    reserved = pd.read_csv(paths['reservation'])
    keys = [group['key'] for group in groups]
    require(len(keys) == len(set(keys)) == 1280 and set(keys) == set(cohort.official_key), 'cohort mismatch')
    require(not set(keys).intersection(set(reserved.official_key)), 'fresh reservation overlap')
    structure_path = CACHE / 'baseline/assets/casmi26-v2-pool/train_structs.parquet'
    structure_columns = ['sid', 'inchikey14', 'n_spec', 'n_tims']
    structure_meta = pd.read_parquet(structure_path, columns=structure_columns,
        filters=[('sid', 'in', cohort.sid.tolist())])
    joined = cohort.merge(structure_meta, on=['sid', 'inchikey14'], validate='one_to_one')
    require(len(joined) == len(cohort), 'public structure metadata did not match every cohort member')
    expected_counts = joined.groupby('official_key').n_spec.sum()
    structure_hash = hashlib.sha256(structure_meta.sort_values('sid').to_json(orient='split').encode()).hexdigest()
    columns = ['official_key', 'row_id', 'precursor_mz', 'adduct', 'ionization_mode']
    spectrum_path = CACHE / 'pilot-v1/spectra.parquet'
    meta = pd.read_parquet(spectrum_path, columns=columns)
    require(len(meta) == overlap['usable_rows'] == 10678 and set(meta.official_key).issubset(keys), 'surviving metadata mismatch')
    require(int(expected_counts.sum()) == overlap['selected_rows'], 'catalog spectrum totals do not reconcile with selected rows')
    metadata_hash = hashlib.sha256(meta.to_json(orient='split', double_precision=15).encode()).hexdigest()
    pool_path = CACHE / 'baseline/assets/casmi26-v2-pool/pool_meta.parquet'
    pool = pd.read_parquet(pool_path, columns=['mass'])
    spec = importlib.util.spec_from_file_location('availability_chem', paths['chemistry'])
    chem = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chem)
    # A witness distinguishes ALL-candidate consistency from ANY-candidate coverage.
    require(all_candidates_consistent([500, 500.002], 500), 'in-window positive failed')
    require(not all_candidates_consistent([500, 500.010], 500), 'all-candidate rule absent')
    require(np.any(np.abs(np.array([500, 500.010]) - 500) / 500 * 1e6 <= 10), 'planted union witness invalid')
    by_key = {key: frame for key, frame in meta.groupby('official_key', sort=False)}
    reasons, fallback_classes, adducts = Counter(), Counter(), Counter()
    precursor_any = Counter()
    records, zero_rows, graph_refusals = [], [], []
    total_retained = metadata_pass = 0
    for i, (group, old, new, view) in enumerate(zip(groups, f2['records'], f3['records'], alignment)):
        require(old['index'] == new['index'] == i and old['key'] == new['key'] == view['key'] == group['key'], 'record alignment changed')
        frame = by_key.get(group['key'], meta.iloc[:0])
        rows = frame.sort_values('row_id').groupby('ionization_mode', sort=True).head(8)
        require(len(rows) == old['source_spectra'] == group['spectra'], 'source row selection changed')
        require(old['common_indices'] == new['common_indices'] and old['common_spectra'] == new['common_spectra'], 'F3 altered eligibility')
        require(old['candidates'] == len(group['pids']), 'candidate set changed')
        masses = pool.mass.to_numpy()[group['pids']]
        observed_reasons = old['reasons']
        metadata_ok = []
        for si, row in enumerate(rows.itertuples()):
            reason = None
            if row.adduct not in ('[M+H]+', '[M-H]-'):
                reason = 'unsupported_relation_adduct'
                adducts[row.adduct] += 1
            elif not len(masses):
                reason = 'no_candidates'
            else:
                observed = float(chem.neutral_mass([row.precursor_mz], [row.adduct])[0])
                if not np.isfinite(observed) or observed <= 0:
                    reason = 'invalid_precursor'
                elif not all_candidates_consistent(masses, observed):
                    reason = 'candidate_precursor_inconsistent'
                    matches = np.abs(masses - observed) / observed * 1e6 <= 10
                    precursor_any['some_candidates_match' if np.any(matches) else 'no_candidates_match'] += 1
            if reason:
                require(observed_reasons.get(str(si)) == reason, 'metadata first-reason mismatch')
            else:
                metadata_ok.append(si)
                # Peak validity is not rerun; only its existing recorded outcome is read.
                if observed_reasons.get(str(si)) == 'invalid_peak_data':
                    metadata_ok.pop()
        require(len(metadata_ok) == old['metadata_common'], 'saved metadata/peak stage mismatch')
        require(set(map(int, observed_reasons)) == set(range(len(rows))) - set(old['common_indices']), 'reason coverage mismatch')
        graph_removed = set(metadata_ok) - set(old['common_indices'])
        for si in sorted(graph_removed):
            graph_refusals.append(dict(opaque_id=f'dev-{i:04d}', source_index=si, reason=observed_reasons[str(si)]))
        reasons.update(observed_reasons.values())
        total_retained += len(rows)
        metadata_pass += len(metadata_ok)
        reason_set = sorted(set(observed_reasons.values()))
        fallback_class = None
        if not old['common_spectra']:
            if not len(rows):
                fallback_class = 'zero_surviving_rows'
            elif not len(masses):
                fallback_class = 'measured_but_no_candidates'
            else:
                fallback_class = ' + '.join(reason_set)
            fallback_classes[fallback_class] += 1
        rec = dict(opaque_id=f'dev-{i:04d}', surviving_cached_rows=len(frame), retained_rows=len(rows),
                   catalog_n_spec=int(expected_counts[group['key']]),
                   catalog_minus_surviving_rows=int(expected_counts[group['key']])-len(frame),
                   candidates=len(masses), metadata_common=len(metadata_ok), common_spectra=old['common_spectra'],
                   reason_counts=dict(Counter(observed_reasons.values())), fallback_class=fallback_class)
        records.append(rec)
        if not len(frame):
            require(view['singles'] == view['merges'] == 0 and not len(masses), 'zero-row cache disagrees with encoder ledger')
            zero_rows.append(dict(**rec, cohort_structure_member_rows=int(cohort.official_key.eq(group['key']).sum()),
                legacy_role=group['role'], views=0, kept_in_evaluation_denominator=True,
                direct_pre_overlap_count_receipt=None, direct_removed_row_witnesses=None,
                inferred_removed_rows=int(expected_counts[group['key']]),
                cause='Catalog spectrum counts reconcile exactly to aggregate selected counts; all catalog-reported rows are absent after overlap filtering. This supports complete overlap exclusion, conditional on catalog n_spec matching the extraction source. Per-row conflicts were not saved, so their conflicting identities remain unknown.'))
    require(len(records) == 1280 and sum(fallback_classes.values()) == 340, 'fallback counts changed')
    require(sum(r['common_spectra'] for r in records) == 3951 and metadata_pass == 3956, 'common spectra changed')
    require(dict(reasons) == read('f2_diagnostics')['first_failure_reason_counts'], 'saved diagnostic reason counts differ')
    require([r['opaque_id'] for r in zero_rows] == adapter['archived_zero_view_ids'], 'zero-view identity mismatch')
    require(all(r['catalog_minus_surviving_rows'] >= 0 for r in records), 'catalog count below surviving count')
    require(sum(r['catalog_minus_surviving_rows'] for r in records) == overlap['removed_rows'], 'catalog deficits do not reconcile to exclusions')
    require(ranking['pass_all'] and ranking['available'] == 940 and ranking['fallback'] == 340, 'fallback audit missing')
    structure_schema = str(pq.ParquetFile(structure_path).schema_arrow)
    output = dict(pass_all=True, scope='metadata and existing receipts only; additive diagnosis, no model or policy change',
        source_sha256=sha(__file__), input_sha256=hashes,
        paths={name: str(path) for name, path in paths.items()},
        measured_columns_read=columns, surviving_metadata_sha256=metadata_hash,
        surviving_spectrum_sha256_from_existing_receipt=overlap['spectra_sha256'],
        full_spectrum_bytes_rehashed=False, public_pool_columns_read=['mass'],
        public_structure_schema=structure_schema, public_structure_columns_read=structure_columns,
        public_structure_rows_read=len(structure_meta), public_structure_metadata_sha256=structure_hash,
        catalog_n_spec_sum=int(expected_counts.sum()), catalog_deficits_sum=sum(r['catalog_minus_surviving_rows'] for r in records),
        queries_with_catalog_deficits=sum(r['catalog_minus_surviving_rows'] > 0 for r in records),
        catalog_count_reconciliation_is_metadata_inference_not_removed_row_replay=True,
        no_peak_arrays_read=True, no_original_training_measurements_read=True,
        no_excluded_measurements_restored=True, no_kaggle_inference_data_read=True,
        fresh_holdout_measurements_sealed=True, no_inference_fit_or_new_ranking=True,
        reservation_only_checked_for_hash_and_identity_overlap=True,
        opened_queries=1280, measured_queries=1278, surviving_cached_rows=len(meta),
        retained_rows=total_retained, rows_omitted_by_first_eight_per_mode=len(meta)-total_retained,
        shared_metadata_and_peak_valid_rows=metadata_pass, graph_stage_removed_rows=len(graph_refusals),
        common_rows=3951, relation_available_queries=940, baseline_fallback_queries=340,
        spectrum_first_failure_counts=dict(reasons), unsupported_adduct_counts=dict(adducts),
        inconsistent_precursor_row_categories=dict(precursor_any),
        fallback_query_exclusive_categories=dict(fallback_classes), graph_refusals=graph_refusals,
        zero_row_cases=zero_rows, all_query_availability=records,
        f3_common_indices_identical=True, prior_ranking_audit_confirms_baseline_fallback=True,
        energy_availability={key: energy[key] for key in ('energy_known_spectra','energy_slope_used_spectra',
            'energy_slope_eligible_queries','unknown_stratum_slope_samples','energy_status_counts')},
        overlap_audit=overlap,
        overlap_rule_uses_identity=True, common_spectrum_rule_uses_true_candidate_label=False,
        zero_row_attribution='Public n_spec counts are 5 and 6; all cohort catalog counts reconcile to selected rows and all deficits to the 50 removals. Complete exclusion is supported by this metadata inference, not an independent replay of the missing per-row conflict ledger.',
        next_action='Preserve frozen benchmark. Add per-query pre/post-exclusion counts and opaque removed-row witnesses to future cohort preparation; separately design supported-adduct and shared-evidence extensions before evaluating them. Do not restore excluded peaks into this benchmark.')
    (HERE / 'availability-audit.json').write_text(json.dumps(output, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps({key: output[key] for key in ('pass_all','surviving_cached_rows','retained_rows',
        'rows_omitted_by_first_eight_per_mode','spectrum_first_failure_counts','unsupported_adduct_counts',
        'inconsistent_precursor_row_categories','fallback_query_exclusive_categories','graph_refusals','zero_row_cases')}, indent=2))


if __name__ == '__main__':
    main()
