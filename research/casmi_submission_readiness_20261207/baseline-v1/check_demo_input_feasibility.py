"""Official downloadable demonstration metadata only; not hidden-test evaluation.

Reads exactly molecule_id, precursor_mz, adduct and ionization_mode. No peaks,
answers, encoder, ranking, guesses, training archive or fresh local holdout.
"""
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
COLUMNS = ['molecule_id', 'precursor_mz', 'adduct', 'ionization_mode']
INPUTS = {
    'demonstration_test': (CACHE / 'data/raw/test.parquet',
        '2fa29c4aa06e93b48e0cd6619fd2de3f4e956f0019d242141678b7287f2b43e0'),
    'candidate_pool': (CACHE / 'baseline/assets/casmi26-v2-pool/pool_meta.parquet',
        '82b8c40315611289b9a4004b3af18d6d3402b3cd5baa4ee5723da07b7e2f6bb0'),
    'chemistry_helper': (CACHE / 'baseline/assets/casmi26-v3-models/code/casmi/chem.py',
        '99474f23d8a67040b0c0f8c70e73592a6f7f656f50103e350ca473451e2169f1'),
}


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def window(masses, observed):
    found = set()
    for m in observed:
        if np.isfinite(m) and m > 0:
            low = int(np.searchsorted(masses, m * (1 - 10.e-6)))
            high = int(np.searchsorted(masses, m * (1 + 10.e-6), side='right'))
            found.update(range(low, high))
    return sorted(found)


def run():
    started = time.perf_counter()
    source_hashes = {name: sha(path) for name, (path, _) in INPUTS.items()}
    if any(source_hashes[name] != expected for name, (_, expected) in INPUTS.items()):
        raise ValueError('demo or frozen public-asset hash changed')
    metadata = pd.read_parquet(INPUTS['demonstration_test'][0], columns=COLUMNS)
    masses = pd.read_parquet(INPUTS['candidate_pool'][0], columns=['mass']).mass.to_numpy(float)
    if not np.isfinite(masses).all() or np.any(np.diff(masses) < 0):
        raise ValueError('candidate masses must be sorted and finite')
    spec = importlib.util.spec_from_file_location('demo_verified_chemistry', INPUTS['chemistry_helper'][0])
    chem = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chem)
    grouped, invalid = {}, Counter()
    unknown_adducts = Counter()
    for ordinal, row in enumerate(metadata.to_dict('records')):
        mid = row['molecule_id']
        if not isinstance(mid, str) or not mid:
            invalid['invalid_molecule_id'] += 1
            continue
        if not isinstance(row['ionization_mode'], str):
            invalid['invalid_mode_type'] += 1
        if not isinstance(row['adduct'], str):
            invalid['invalid_adduct_type'] += 1
        elif row['adduct'] not in chem.ADDUCTS:
            unknown_adducts[row['adduct']] += 1
        try:
            valid_precursor = bool(np.isfinite(row['precursor_mz']) and row['precursor_mz'] > 0)
        except (TypeError, ValueError):
            valid_precursor = False
        if not valid_precursor:
            invalid['invalid_precursor_mz'] += 1
        grouped.setdefault(mid, []).append((ordinal, row))
    if invalid:
        raise ValueError('strict adapter metadata requirements fail: ' + json.dumps(invalid))
    counts, retained, unusable = [], 0, 0
    retained_unknown = Counter()
    no_mass_queries = 0
    direct_checks = 0
    keys = sorted(grouped)
    selected_checks = set(np.linspace(0, max(0, len(keys) - 1), min(20, len(keys)), dtype=int))
    for qi, mid in enumerate(keys):
        selected, mode_counts = [], Counter()
        for _, row in grouped[mid]:  # input order is the adapter's implicit source row_id
            mode = row['ionization_mode']
            if mode_counts[mode] < 8:
                selected.append(row)
                mode_counts[mode] += 1
        retained += len(selected)
        for row in selected:
            if row['adduct'] not in chem.ADDUCTS:
                retained_unknown[row['adduct']] += 1
        observed = chem.neutral_mass([row['precursor_mz'] for row in selected],
                                    [row['adduct'] for row in selected])
        usable = np.isfinite(observed) & (observed > 0)
        unusable += int((~usable).sum())
        no_mass_queries += int(not usable.any())
        candidates = window(masses, observed)
        counts.append(len(candidates))
        if qi in selected_checks:
            mask = np.zeros(len(masses), bool)
            for m in observed[usable]:
                mask |= (masses >= m * (1 - 10.e-6)) & (masses <= m * (1 + 10.e-6))
            if candidates != np.flatnonzero(mask).tolist():
                raise AssertionError('independent union-of-windows check differs')
            direct_checks += 1
    result = {
        'kind': 'official_downloadable_demo_input_feasibility_metadata_only',
        'scope': 'public demonstration input plumbing; not hidden evaluation or local holdout',
        'input_hashes': source_hashes, 'source_sha256': sha(__file__),
        'read_columns': COLUMNS, 'pool_columns': ['mass'],
        'selection': 'first eight rows per exact ionization_mode string, preserving original file order',
        'retrieval': 'union of unchanged 10-ppm windows around recognized-adduct neutral mass',
        'raw_rows': len(metadata), 'molecules': len(keys), 'retained_rows': retained,
        'invalid_metadata_rows': dict(invalid),
        'unrecognized_adduct_rows_before_selection': int(sum(unknown_adducts.values())),
        'unrecognized_adduct_rows_after_selection': int(sum(retained_unknown.values())),
        'unrecognized_adduct_counts': dict(unknown_adducts),
        'unusable_neutral_mass_rows_after_selection': unusable,
        'molecules_without_usable_neutral_mass': no_mass_queries,
        'empty_raw_candidate_lists': int(sum(n == 0 for n in counts)),
        'all_queries_have_raw_mass_candidates': bool(counts and min(counts) > 0),
        'raw_candidate_entries': int(sum(counts)),
        'raw_candidate_count_min': int(min(counts)) if counts else None,
        'raw_candidate_count_median': float(np.median(counts)) if counts else None,
        'raw_candidate_count_max': int(max(counts)) if counts else None,
        'independent_direct_window_checks': direct_checks,
        'molecule_id_set_sha256': hashlib.sha256(json.dumps(keys, separators=(',', ':')).encode()).hexdigest(),
        'peak_arrays_read': False, 'query_labels_read': False, 'catalog_smiles_read': False,
        'encoder_run': False, 'predictions_generated': False, 'ranking_score_computed': False,
        'fresh_local_holdout_read': False, 'raw_training_archive_read': False,
        'retrieval_policy_changed': False, 'seconds': time.perf_counter() - started,
        'limitations': [
            'Raw mass-window nonemptiness is necessary but does not prove post-canonicalization nonemptiness.',
            'Peak validity, encoder compatibility, score finiteness and final CSV correctness are separate checks.',
            'The downloadable demonstration is not the hidden Kaggle scoring set.',
            'No candidate-recall or MRR claim can be made without labels, which were not read.'
        ],
    }
    (HERE / 'demo-input-feasibility.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    run()
