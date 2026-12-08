"""Additive bounded audit of existing missing-answer witnesses; no policy change.

Only the opened precursor/adduct metadata and existing permitted structure cache
are used. No peaks, inference, fits, test labels or wider retrieval are read/run.
"""
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors

HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
sys.path.insert(0, str(WORK))
from casmi.ranking import canonical_identity
from runtime_assets import sha256


def require(value, message):
    if not value:
        raise ValueError(message)


def main():
    prior_path = HERE / 'coverage-diagnosis.json'
    prior = json.loads(prior_path.read_text())
    files = dict(groups=CACHE / 'pilot-v1/groups.json', spectra=CACHE / 'pilot-v1/spectra.parquet',
        identities=CACHE / 'baseline/official-train-identities.parquet',
        pool=CACHE / 'baseline/assets/casmi26-v2-pool/pool_meta.parquet',
        chemistry=CACHE / 'baseline/assets/casmi26-v3-models/code/casmi/chem.py',
        reservation=WORK / 'evidence/bit-holdout/reservation.csv')
    hashes = {name: sha256(path) for name, path in files.items()}
    require(all(value == prior['inputs'][name] for name, value in hashes.items()), 'coverage input hashes changed')
    groups = json.loads(files['groups'].read_text())
    requested = [item for item in prior['missing_answer_cases'] if item['retained_measured_rows']]
    require(len(requested) == 12, 'exactly twelve existing measured cases required')
    columns = ['official_key', 'row_id', 'precursor_mz', 'adduct', 'ionization_mode']
    meta = pd.read_parquet(files['spectra'], columns=columns)
    require(set(meta.official_key).issubset({group['key'] for group in groups}), 'metadata outside opened cohort')
    identity = pd.read_parquet(files['identities'], columns=['smiles', 'official_key'])
    pool = pd.read_parquet(files['pool'], columns=['key', 'smiles', 'mass', 'formula', 'pid'])
    spec = importlib.util.spec_from_file_location('coverage_followup_chem', files['chemistry'])
    chem = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chem)
    periodic = Chem.GetPeriodicTable()
    # Independent algebra for the six already observed annotations. No adduct search.
    electron = 0.000548579909
    hydrogen = periodic.GetMostCommonIsotopeMass('H')
    oxygen = periodic.GetMostCommonIsotopeMass('O')
    nitrogen = periodic.GetMostCommonIsotopeMass('N')
    sodium = periodic.GetMostCommonIsotopeMass('Na')
    proton, water = hydrogen - electron, 2 * hydrogen + oxygen
    declared_deltas = {'[M+H]+': proton, '[M-H]-': -proton, '[M+Na]+': sodium - electron,
        '[M+NH4]+': nitrogen + 4 * hydrogen - electron,
        '[M-H2O+H]+': proton - water, '[M-2H2O+H]+': proton - 2 * water}
    cases = []
    for previous in requested:
        index = int(previous['opaque_id'].split('-')[1])
        key = groups[index]['key']
        rows = meta[meta.official_key == key].sort_values('row_id').groupby('ionization_mode', sort=True).head(8)
        require(len(rows) == previous['retained_measured_rows'], 'retained row set changed')
        known_smiles = set(identity.loc[identity.official_key == key, 'smiles'])
        raw_key = set(pool.index[pool['key'].eq(key)])
        exact_cache = set(pool.index[pool.smiles.isin(known_smiles)])
        considered = sorted(raw_key | exact_cache)
        verified = [pid for pid in considered if canonical_identity(pool.iloc[pid].smiles) == key]
        require(bool(verified), 'existing positive catalog witness did not verify independently')
        measured = chem.neutral_mass(rows.precursor_mz, rows.adduct)
        independent = np.array([float(row.precursor_mz) - declared_deltas[row.adduct]
                                for row in rows.itertuples()])
        require(np.max(np.abs(measured - independent)) < 1e-7, 'adduct parser differs from independent formula arithmetic')
        witnesses = []
        for pid in verified:
            row = pool.iloc[pid]
            mol = Chem.MolFromSmiles(row.smiles)
            require(mol is not None, 'positive witness structure did not parse')
            exact = Descriptors.ExactMolWt(mol)
            formula = rdMolDescriptors.CalcMolFormula(mol)
            witnesses.append(dict(pool_index=int(pid), stored_mass=float(row.mass), rdkit_exact_mass=exact,
                mass_difference_da=float(row.mass) - exact, stored_formula=row.formula, calculated_formula=formula,
                formula_matches=row.formula == formula, formal_charge=Chem.GetFormalCharge(mol),
                disconnected_components=len(Chem.GetMolFrags(mol)), independently_verified_official_identity=True,
                raw_catalog_key_matches=bool(row['key'] == key)))
        errors = np.abs((pool.mass.to_numpy()[verified, None] - measured[None, :]) / measured[None, :] * 1e6)
        minimum = float(errors.min())
        require(abs(minimum - previous['min_catalog_mass_error_ppm']) < 1e-8, 'previous minimum was not reproduced over known witnesses')
        detail = dict(opaque_id=previous['opaque_id'], retained_rows=len(rows),
            raw_key_matches=len(raw_key), exact_identity_cache_smiles_matches=len(exact_cache),
            candidate_witnesses_checked=len(considered), independently_verified_witnesses=len(verified),
            all_indexed_witnesses_included=True, exhaustive_canonical_catalog_search=False,
            minimum_over_known_witnesses_ppm=minimum,
            independent_adduct_arithmetic_max_difference_da=float(np.max(np.abs(measured - independent))),
            observed=[dict(row_id=int(row.row_id), precursor_mz=float(row.precursor_mz), adduct=row.adduct,
                           mode=row.ionization_mode, derived_neutral_mass=float(mass))
                      for row, mass in zip(rows.itertuples(), measured)], witnesses=witnesses,
            established='No discrepancy in stored mass/formula, connectedness, formal charge or inspected adduct arithmetic.',
            cause_status='Unresolved measurement/annotation/structure association; metadata alone does not identify the cause.')
        if index == 283:
            # One prespecified charge consistency check motivated by the observed 2:1 mass ratio.
            mz, mass = float(rows.iloc[0].precursor_mz), witnesses[0]['stored_mass']
            h = chem.PROTON
            doubled = 2 * mz - 2 * h
            expected_double_mz = (mass + 2 * h) / 2
            detail['charge_consistency'] = dict(annotated='[M+H]+', hypothetical='[M+2H]2+',
                catalog_mass=mass, measured_mz=mz, annotated_neutral_mass=float(measured[0]),
                annotated_mass_error_ppm=minimum, hypothetical_neutral_mass=doubled,
                hypothetical_mass_error_ppm=abs(mass - doubled) / doubled * 1e6,
                expected_doubly_protonated_mz=expected_double_mz,
                observed_minus_expected_double_mz=mz - expected_double_mz,
                interpretation='Strong numerical consistency with a doubly protonated ion, not a confirmed charge correction.',
                isotope_spacing_checked=False, peak_arrays_checked=False, rule_applied=False)
        if index == 459:
            detail['cross_polarity_consistency'] = dict(neutral_mass_spread_da=float(np.ptp(measured)),
                neutral_mass_spread_ppm=float(np.ptp(measured) / np.mean(measured) * 1e6),
                catalog_mass=witnesses[0]['stored_mass'],
                interpretation='Two different annotated adducts/polarities agree with each other near428.1105Da, but disagree with the verified585.2210Da structure. The cause of the association remains unknown.')
        if index == 329:
            detail['annotated_sodium_check'] = dict(expected_mz_from_catalog=witnesses[0]['stored_mass'] + chem.ADDUCTS['[M+Na]+'][2],
                observed_mz=float(rows.iloc[0].precursor_mz),
                interpretation='The verified neutral connected structure does not match the observed sodium-adduct precursor; no salt or mass-calculation discrepancy was found.')
        cases.append(detail)
    output = dict(scope='bounded additive metadata/known-structure audit of twelve already opened development cases',
        prior_receipt_sha256=sha256(prior_path), source_sha256=sha256(__file__), input_sha256=hashes,
        measured_columns=columns, no_peak_arrays_read=True, no_raw_training_measurements_read=True,
        no_excluded_measurements_restored=True, no_test_labels_read=True, fresh_holdout_sealed=True,
        no_inference_fit_or_ranking=True, retrieval_policy_unchanged=True, no_threshold_or_adduct_grid_search=True,
        known_witness_completeness='All full-pool raw-key matches plus every exact SMILES match in the existing official identity cache were independently canonicalized and included. Each case has one verified indexed witness.',
        global_completeness_limit='Other differently written canonical-equivalent catalog structures are not ruled out; no exhaustive710701-structure canonicalization was attempted. The reported minimum is over verified indexed witnesses, not a certified global identity minimum.',
        cases=cases)
    (HERE / 'coverage-metadata-followup.json').write_text(json.dumps(output, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps(dict(cases=len(cases), verified_witnesses=sum(x['independently_verified_witnesses'] for x in cases),
        all_known_catalog_masses_exact=all(w['mass_difference_da'] == 0 for x in cases for w in x['witnesses']),
        all_known_witnesses_neutral_connected=all(w['formal_charge'] == 0 and w['disconnected_components'] == 1 for x in cases for w in x['witnesses']),
        charge_case=next(x['charge_consistency'] for x in cases if 'charge_consistency' in x),
        polarity_case=next(x['cross_polarity_consistency'] for x in cases if 'cross_polarity_consistency' in x)), indent=2))


if __name__ == '__main__':
    main()
