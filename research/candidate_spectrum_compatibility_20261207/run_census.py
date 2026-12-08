"""Build a measured-metadata ledger over the original candidate and spectrum axes."""
import argparse
from collections import Counter
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

from compatibility import build_ledger

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'precursor_consistency_20261207'
BASE = HERE.parent / 'casmi_submission_readiness_20261207/baseline-v1'
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
PROTOCOL_SHA = '3ec85cc52a4f3568ba89bdbfbcebc48f7923cf42b14a61934ca8b20e79488443'
MASS_CODES = {'unknown': 0, 'in_window': 1, 'outside_window': 2}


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


def main(output):
    require(not output.exists(), 'output already exists; preserve the completed ledger')
    require(sha(HERE / 'PROTOCOL.md') == PROTOCOL_SHA, 'protocol changed')
    core_sha = sha(HERE / 'compatibility.py')
    controls = read(HERE / 'controls.json')
    require(controls.get('source_sha256') == core_sha, 'core controls stale')
    require(controls.get('killed') == 18 and controls['intact_before']['exit_code'] == 0
            and controls['intact_after']['exit_code'] == 0 and controls['original_source_unchanged'],
            'core controls incomplete')
    paths = dict(groups=CACHE / 'pilot-v1/groups.json',
        pool=CACHE / 'baseline/assets/casmi26-v2-pool/pool_meta.parquet',
        chemistry=CACHE / 'baseline/assets/casmi26-v3-models/code/casmi/chem.py',
        reservation=WORK / 'evidence/bit-holdout/reservation.csv',
        cohort=WORK / 'evidence/fold-holdout/cohort.csv',
        decisions=PRIOR / 'local-work/census-v2/measured-decisions.json',
        prior_freeze=PRIOR / 'census-freeze.json',
        f2_census=WORK / 'evidence/fragment-f2/common-spectrum-census.json',
        f2_graph_source=WORK / 'casmi/f2_fragment_graph.py',
        f2_freeze=WORK / 'evidence/fragment-f2/feature-freeze.json')
    hashes = {name: sha(path) for name, path in paths.items()}
    prior = read(paths['prior_freeze'])
    for name in ('groups', 'pool', 'chemistry', 'reservation', 'cohort'):
        require(hashes[name] == prior['input_sha256'][name], 'changed prior input: ' + name)
    require(hashes['decisions'] == read(PRIOR / 'census-summary.json')['decisions_sha256'], 'changed measured decisions')
    require(hashes['f2_census'] == '5b3f5eae5758a3937f85390bb4f5fbaa4922fe161e1de56cd62834dbf418624a', 'old census changed')
    require(hashes['f2_graph_source'] == read(paths['f2_freeze'])['sources']['casmi\\f2_fragment_graph.py'], 'old mass gate changed')
    groups, decisions, f2 = read(paths['groups']), read(paths['decisions']), read(paths['f2_census'])
    with paths['reservation'].open(newline='', encoding='utf-8') as stream:
        reserved = {r['official_key'] for r in csv.DictReader(stream)}
    with paths['cohort'].open(newline='', encoding='utf-8') as stream:
        cohort = {r['official_key'] for r in csv.DictReader(stream)}
    require(len(groups) == len(decisions) == len(cohort) == 1280, 'cohort count changed')
    require(set(g['key'] for g in groups) == cohort and not cohort.intersection(reserved), 'opened/reserved boundary failed')
    require(sum(len(g['pids']) for g in groups) == 165444, 'candidate universe changed')
    require(sha(BASE / 'inference_adapter.py') == prior['baseline_adapter_sha256'], 'baseline adapter changed')
    require(sha(BASE / 'notebook/voracity-casmi-spectrum-relationships.ipynb') == prior['baseline_notebook_sha256'], 'baseline notebook changed')
    output.mkdir(parents=True)
    freeze = dict(protocol_sha256=PROTOCOL_SHA, core_sha256=core_sha,
        census_source_sha256=sha(__file__), input_sha256=hashes,
        spectrum_columns_read=False, answer_comparisons=False, fresh_holdout_sealed=True,
        candidate_universe='original B0; no charge expansion', graph_scores_computed=False)
    write(output / 'freeze.json', freeze)
    masses = pd.read_parquet(paths['pool'], columns=['mass']).mass.to_numpy(float)
    spec = importlib.util.spec_from_file_location('ledger_chemistry', paths['chemistry'])
    chem = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chem)
    records, arrays = [], {}
    totals, annotation_counts, capability_counts = Counter(), Counter(), Counter()
    for i, (group, decision, old) in enumerate(zip(groups, decisions, f2['records'])):
        require(decision['opaque_id'] == f'dev-{i:04d}' and old['index'] == i and old['key'] == group['key'], 'query order changed')
        rows = [dict(row_id=str(r['row_id']), precursor_mz=r['precursor_mz'], adduct=r['adduct'],
                     ionization_mode=r['mode']) for r in decision['measurements']]
        pids = list(map(int, group['pids']))
        nc, ns = len(pids), len(rows)
        require(ns == group['spectra'] == old['source_spectra'], 'original observation set differs')
        ledger = build_ledger([str(pid) for pid in pids], masses[pids].tolist(), rows, chem.ADDUCTS)
        require(ledger['candidate_ids'] == list(map(str, pids)) and ledger['spectrum_ids'] == [r['row_id'] for r in rows], 'axis changed')
        require(all(v is None for cell in ledger['scores'] for v in cell), 'metadata created a score')
        require(not ledger['provenance']['graph_executed'], 'metadata claimed graph execution')
        eligible = np.array(ledger['metadata_eligible'], bool).reshape(nc, ns)
        state = np.array([[MASS_CODES[x] for x in cell] for cell in ledger['mass_state']], np.uint8).reshape(nc, ns)
        old_common = np.zeros(ns, bool)
        old_any = np.zeros(ns, bool)
        direct = np.zeros((nc, ns), bool)
        for si, row in enumerate(rows):
            observed = float(chem.neutral_mass([row['precursor_mz']], [row['adduct']])[0])
            if nc and np.isfinite(observed) and observed > 0 and row['adduct'] in ('[M+H]+', '[M-H]-'):
                mask = np.abs(masses[pids] - observed) / observed * 1e6 <= 10.
                old_common[si], old_any[si] = mask.all(), mask.any()
                # Independent polarity check; do not call the new core here.
                expected_sign = chem.ADDUCTS[row['adduct']][3]
                observed_sign = {'positive': 1, 'negative': -1}.get(row['ionization_mode'])
                if observed_sign == expected_sign:
                    direct[:, si] = mask
            if old['reasons'].get(str(si)) == 'invalid_peak_data':
                old_common[si] = False
        require(np.array_equal(eligible, direct), 'independent per-cell eligibility disagrees')
        require(int(old_common.sum()) == old['metadata_common'], 'old admission rule did not reproduce')
        new_any = eligible.any(axis=0) if nc else np.zeros(ns, bool)
        new_all = eligible.all(axis=0) if nc else np.zeros(ns, bool)
        partial = new_any & ~new_all
        legacy_all_matrix = np.tile(old_common, (nc, 1))
        added_cells = eligible & ~legacy_all_matrix
        removed_cells = legacy_all_matrix & ~eligible
        ekey, mkey = f'q{i:04d}_eligible', f'q{i:04d}_mass'
        arrays[ekey], arrays[mkey] = eligible, state
        record = dict(index=i, opaque_id=f'dev-{i:04d}', pids=pids,
            spectrum_ids=ledger['spectrum_ids'], spectra=rows,
            row_capability=ledger['row_capability'], annotation_status=ledger['annotation_status'],
            annotated_neutral_mass=ledger['annotated_neutral_mass'],
            eligibility_array=ekey, mass_state_array=mkey, matrix_shape=[nc, ns],
            scores='all unknown; no graph execution',
            old_common_metadata_indices=np.flatnonzero(old_common).tolist(),
            old_scored_common_indices=old['common_indices'],
            metadata_any_indices=np.flatnonzero(new_any).tolist(),
            partial_spectrum_indices=np.flatnonzero(partial).tolist(),
            eligible_cells=int(eligible.sum()), added_eligible_cells=int(added_cells.sum()),
            lost_eligible_cells_due_to_polarity=int(removed_cells.sum()),
            original_metadata_available=bool(old_common.any()),
            metadata_has_any_attempt=bool(new_any.any()),
            candidates_with_no_eligible_spectrum=int((~eligible.any(axis=1)).sum()) if nc else 0)
        records.append(record)
        totals.update(dict(candidates=nc, spectra=ns, rectangular_cells=nc * ns,
            eligible_cells=int(eligible.sum()), old_common_cells=int(legacy_all_matrix.sum()),
            added_eligible_cells=int(added_cells.sum()), lost_cells_due_to_polarity=int(removed_cells.sum()),
            old_metadata_common_spectra=int(old_common.sum()), old_scored_common_spectra=old['common_spectra'],
            metadata_any_spectra=int(new_any.sum()), partial_spectra=int(partial.sum()),
            old_partial_some_candidates=int((old_any & ~old_common).sum()),
            old_metadata_available_queries=int(old_common.any()),
            old_scored_available_queries=int(old['common_spectra'] > 0),
            metadata_any_queries=int(new_any.any()),
            newly_potential_queries=int(new_any.any() and not old_common.any()),
            lost_potential_queries=int(old_common.any() and not new_any.any()),
            candidate_rows_without_attempt=record['candidates_with_no_eligible_spectrum']))
        annotation_counts.update(ledger['annotation_status'])
        capability_counts.update(ledger['row_capability'])
    require(totals['spectra'] == 8074 and totals['old_metadata_common_spectra'] == 3956, 'reference totals differ')
    require(totals['old_scored_common_spectra'] == 3951 and totals['old_scored_available_queries'] == 940, 'scored reference differs')
    array_path = output / 'compatibility.npz'
    np.savez_compressed(array_path, **arrays)
    manifest = dict(schema=1, **freeze, arrays_file=array_path.name, arrays_sha256=sha(array_path),
        mass_state_codes=MASS_CODES, records=records)
    write(output / 'manifest.json', manifest)
    # Verify serialized alignment and all cells, including empty matrices.
    with np.load(array_path, allow_pickle=False) as replay:
        require(set(replay.files) == set(arrays), 'array keys changed')
        for name, array in arrays.items():
            require(np.array_equal(replay[name], array), 'serialized ledger changed')
    require(sha(HERE / 'compatibility.py') == core_sha, 'core changed during run')
    require(sha(paths['reservation']) == hashes['reservation'], 'reservation changed')
    summary = dict(kind='original-candidate compatibility ledger; metadata feasibility only',
        queries=len(records), **dict(totals), annotation_status_counts=dict(annotation_counts),
        row_capability_counts=dict(capability_counts),
        newly_potential_queries_ids=[r['opaque_id'] for r in records if r['metadata_has_any_attempt'] and not r['original_metadata_available']],
        lost_potential_queries_ids=[r['opaque_id'] for r in records if r['original_metadata_available'] and not r['metadata_has_any_attempt']],
        protocol_sha256=PROTOCOL_SHA, core_sha256=core_sha, manifest_sha256=sha(output / 'manifest.json'),
        arrays_sha256=sha(array_path), freeze_sha256=sha(output / 'freeze.json'),
        answer_labels_used_for_decisions=False, new_graphs_executed=0, graph_scores_known=0,
        new_ranking_score=None, fresh_holdout_sealed=True, baseline_unchanged=True,
        limitation='Eligibility is an attempt budget, not successful graph generation, evidence quality, or ranking improvement.')
    write(output / 'summary.json', summary)
    write(HERE / 'census-results.json', summary)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    main(parser.parse_args().output.resolve())
