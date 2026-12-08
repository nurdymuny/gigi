"""Independent metadata-only replay of the serialized compatibility census.

Does not import compatibility.py, execute graphs, read peak arrays or open
fresh holdout measurements. Assertions fail with a nonzero process exit.
The default checks the canonical receipt but does not overwrite it.
"""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def require(value, message):
    if not value:
        raise AssertionError(message)


def audit(bank):
    prior = HERE.parent / 'precursor_consistency_20261207'
    manifest_path, array_path = bank / 'manifest.json', bank / 'compatibility.npz'
    summary_path = HERE / 'census-results.json'
    manifest, summary = read(manifest_path), read(summary_path)
    require(sha(manifest_path) == summary['manifest_sha256'], 'manifest hash changed')
    require(sha(array_path) == manifest['arrays_sha256'] == summary['arrays_sha256'], 'array hash changed')
    require(sha(HERE / 'compatibility.py') == manifest['core_sha256'] == summary['core_sha256'], 'core source changed')
    require(sha(HERE / 'run_census.py') == manifest['census_source_sha256'], 'census source changed')
    paths = dict(groups=CACHE / 'pilot-v1/groups.json',
        decisions=prior / 'local-work/census-v2/measured-decisions.json',
        f2_census=WORK / 'evidence/fragment-f2/common-spectrum-census.json',
        pool=CACHE / 'baseline/assets/casmi26-v2-pool/pool_meta.parquet',
        chemistry=CACHE / 'baseline/assets/casmi26-v3-models/code/casmi/chem.py')
    for name, path in paths.items():
        require(sha(path) == manifest['input_sha256'][name], 'input hash changed: ' + name)
    groups, decisions, old_records = read(paths['groups']), read(paths['decisions']), read(paths['f2_census'])['records']
    mass = pd.read_parquet(paths['pool'], columns=['mass']).mass.to_numpy()
    spec = importlib.util.spec_from_file_location('independent_metadata_chem', paths['chemistry'])
    chem = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chem)
    counts, annotation_counts, capability_counts = Counter(), Counter(), Counter()
    polarity, empty, new_ids = [], [], []
    require(len(manifest['records']) == len(groups) == len(decisions) == len(old_records) == 1280, 'query counts')
    with np.load(array_path, allow_pickle=False) as arrays:
        require(len(arrays.files) == 2560, 'array count')
        seen = set()
        for index, (record, group, decision, old) in enumerate(zip(manifest['records'], groups, decisions, old_records)):
            require(record['index'] == index and record['opaque_id'] == decision['opaque_id'] == f'dev-{index:04d}', 'query order')
            require(old['key'] == group['key'], 'original group alignment')
            require(record['pids'] == group['pids'] and len(set(record['pids'])) == len(record['pids']), 'candidate order/uniqueness')
            rows = decision['measurements']
            ns, nc = len(rows), len(record['pids'])
            require(record['spectrum_ids'] == [str(row['row_id']) for row in rows], 'spectrum order')
            require(ns == group['spectra'] == old['source_spectra'] and len(set(record['spectrum_ids'])) == ns, 'spectrum count/uniqueness')
            require(record['matrix_shape'] == [nc, ns], 'manifest shape')
            for si, row in enumerate(rows):
                expected = dict(row_id=str(row['row_id']), precursor_mz=row['precursor_mz'],
                                adduct=row['adduct'], ionization_mode=row['mode'])
                require(record['spectra'][si] == expected, 'serialized metadata changed')
            ekey, mkey = record['eligibility_array'], record['mass_state_array']
            seen.update([ekey, mkey])
            eligible, state = arrays[ekey], arrays[mkey]
            require(eligible.shape == state.shape == (nc, ns), 'array shape')
            require(eligible.dtype == bool and state.dtype == np.uint8, 'array dtype')
            direct = np.zeros((nc, ns), bool)
            expected_state = np.zeros((nc, ns), np.uint8)
            old_all, old_any = np.zeros(ns, bool), np.zeros(ns, bool)
            for si, row in enumerate(rows):
                adduct, mode, mz = row['adduct'], row['mode'], float(row['precursor_mz'])
                require(adduct in chem.ADDUCTS and np.isfinite(mz) and mz > 0, 'unexpected annotation requiring a new audit rule')
                n, z, delta, sign = chem.ADDUCTS[adduct]
                observed = (mz * z - delta) / n
                mask = np.abs(mass[record['pids']] - observed) / observed * 1e6 <= 10
                polarity_ok = {'positive': 1, 'negative': -1}.get(mode) == sign
                status = 'ok' if polarity_ok else 'polarity_mismatch'
                capability = ('supported_annotation' if adduct in ('[M+H]+', '[M-H]-') else 'unsupported_adduct') if polarity_ok else 'invalid_annotation'
                require(status == record['annotation_status'][si] and capability == record['row_capability'][si], 'annotation/capability status')
                annotation_counts[status] += 1
                capability_counts[capability] += 1
                if polarity_ok:
                    require(abs(record['annotated_neutral_mass'][si] - observed) < 1e-12, 'neutral mass arithmetic')
                    expected_state[:, si] = np.where(mask, 1, 2)
                    if capability == 'supported_annotation':
                        direct[:, si] = mask
                else:
                    require(record['annotated_neutral_mass'][si] is None, 'invalid annotation created a mass')
                    polarity.append(dict(opaque_id=record['opaque_id'], spectrum_id=record['spectrum_ids'][si],
                        adduct=adduct, mode=mode,
                        old_partial=bool(nc and adduct in ('[M+H]+', '[M-H]-') and mask.any() and not mask.all())))
                # Explicit nc guard prevents vacuous all() on a zero-candidate query.
                if nc and adduct in ('[M+H]+', '[M-H]-'):
                    old_all[si], old_any[si] = mask.all(), mask.any()
                if old['reasons'].get(str(si)) == 'invalid_peak_data':
                    old_all[si] = False
            require(np.array_equal(direct, eligible), 'independent eligibility disagrees')
            require(np.array_equal(expected_state, state), 'independent mass state disagrees')
            require(np.flatnonzero(old_all).tolist() == record['old_common_metadata_indices'], 'old metadata common indices')
            require(int(old_all.sum()) == old['metadata_common'], 'old metadata count')
            require(record['old_scored_common_indices'] == old['common_indices'], 'old scored indices')
            new_any = eligible.any(axis=0) if nc else np.zeros(ns, bool)
            new_all = eligible.all(axis=0) if nc else np.zeros(ns, bool)
            if not nc:
                require(not record['metadata_has_any_attempt'] and not record['metadata_any_indices']
                        and not record['partial_spectrum_indices'], 'zero-candidate query admitted')
                require(not old_all.any() and not new_all.any(), 'vacuous all admission')
                empty.append(dict(opaque_id=record['opaque_id'], spectra=ns, candidates=nc))
            prior_matrix = np.broadcast_to(old_all, (nc, ns))
            require(not np.any(prior_matrix & ~eligible), 'lost old metadata cell')
            if old['common_indices']:
                require(nc > 0 and eligible[:, old['common_indices']].all(), 'lost old scored cell')
            require(record['scores'] == 'all unknown; no graph execution', 'unexpected graph score state')
            require(np.flatnonzero(new_any).tolist() == record['metadata_any_indices'], 'new any indices')
            require(np.flatnonzero(new_any & ~new_all).tolist() == record['partial_spectrum_indices'], 'partial indices')
            added = int(np.sum(eligible & ~prior_matrix))
            require(added == record['added_eligible_cells'], 'added cell count')
            require(int(eligible.sum()) == record['eligible_cells'], 'eligible cell count')
            require(record['lost_eligible_cells_due_to_polarity'] == 0, 'lost polarity cell count')
            if new_any.any() and not old_all.any():
                new_ids.append(record['opaque_id'])
            counts.update(dict(candidates=nc, spectra=ns, rectangular_cells=nc * ns,
                eligible_cells=int(eligible.sum()), old_common_cells=int(prior_matrix.sum()),
                old_scored_cells=nc * len(old['common_indices']), added_eligible_cells=added,
                metadata_any_spectra=int(new_any.sum()), partial_spectra=int((new_any & ~new_all).sum()),
                old_partial_some_candidates=int((old_any & ~old_all).sum()),
                metadata_any_queries=int(new_any.any()), newly_potential_queries=int(new_any.any() and not old_all.any()),
                candidate_rows_without_attempt=int(np.sum(~eligible.any(axis=1))) if nc else 0))
        require(seen == set(arrays.files), 'extra/missing arrays')
    for key, value in counts.items():
        if key != 'old_scored_cells':
            require(summary[key] == value, 'summary differs: ' + key)
    require(dict(annotation_counts) == summary['annotation_status_counts'], 'annotation totals')
    require(dict(capability_counts) == summary['row_capability_counts'], 'capability totals')
    require(new_ids == summary['newly_potential_queries_ids'], 'new query IDs')
    require(counts['added_eligible_cells'] == 220896 and counts['old_scored_cells'] == 451872, 'reference cell totals')
    require(len(polarity) == 8 and sum(row['old_partial'] for row in polarity) == 4, 'polarity difference')
    require(counts['old_partial_some_candidates'] - counts['partial_spectra'] == 4, 'partial-spectrum reconciliation')
    require(summary['graph_scores_known'] == summary['new_graphs_executed'] == 0 and summary['new_ranking_score'] is None, 'unexpected graph/ranking execution')
    require(manifest['graph_scores_computed'] is False, 'graph execution declared')
    require(len(empty) == 5 and sum(row['spectra'] == 0 for row in empty) == 2, 'empty query cases')
    return dict(pass_all=True,
        scope='Independent saved-array replay with vectorized metadata arithmetic; core build_ledger not rerun',
        input_sha256=dict(manifest=sha(manifest_path), arrays=sha(array_path), summary=sha(summary_path),
            groups=sha(paths['groups']), decisions=sha(paths['decisions']),
            f2_census=sha(paths['f2_census']), chemistry=sha(paths['chemistry'])),
        core_sha256=manifest['core_sha256'], queries=1280, array_count=2560, counts=dict(counts),
        polarity_mismatches=polarity, empty_candidate_cases=empty,
        zero_candidate_all_reduction_explicitly_disabled=True,
        original_candidate_and_spectrum_order_exact=True, all_original_scored_cells_preserved=True,
        original_metadata_common_cells=counts['old_common_cells'], original_scored_common_cells=counts['old_scored_cells'],
        metadata_eligible_but_previously_graph_refused_cells=counts['old_common_cells'] - counts['old_scored_cells'],
        additional_cells_relative_to_metadata_rule=counts['added_eligible_cells'],
        all_scores_declared_unknown=True, no_graph_score_arrays_present=True, no_new_graph_execution=True,
        no_core_reexecution=True, no_peak_arrays_read=True, no_holdout_measurements_read=True, no_kaggle_data_read=True,
        limitation='Metadata eligibility does not establish graph construction success. The 220,896 added cells are relative to 451,974 old metadata-eligible cells, not 451,872 old scored cells; 102 previously graph-refused cells remain eligible only for an attempt.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bank', type=Path, default=HERE / 'local-work/census-v1')
    parser.add_argument('--reference', type=Path, default=HERE / 'census-independent-audit.json',
                        help='Prior receipt whose evidence fields must reproduce exactly.')
    parser.add_argument('--output', type=Path, help='Optional new receipt path; existing files are never overwritten.')
    args = parser.parse_args()
    if args.output is not None:
        require(not args.output.exists(), 'output exists; preserve prior receipts')
    result = audit(args.bank.resolve())
    reference = read(args.reference)
    # The only revision to the original receipt is readable limitation prose.
    require({k: v for k, v in result.items() if k != 'limitation'} ==
            {k: v for k, v in reference.items() if k != 'limitation'}, 'canonical receipt evidence did not reproduce')
    result['audit_source_sha256'] = sha(__file__)
    result['canonical_reference_sha256'] = sha(args.reference)
    result['canonical_evidence_reproduced'] = True
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps(dict(pass_all=True, queries=result['queries'], arrays=result['array_count'],
        added_eligible_cells=result['additional_cells_relative_to_metadata_rule'],
        canonical_evidence_reproduced=True, output=str(args.output) if args.output else None), indent=2))


if __name__ == '__main__':
    main()
