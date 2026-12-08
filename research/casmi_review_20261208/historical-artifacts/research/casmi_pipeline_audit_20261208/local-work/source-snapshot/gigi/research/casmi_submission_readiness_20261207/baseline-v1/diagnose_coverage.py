"""Read-only, opened-development mass retrieval diagnosis; never a submission policy.

Reads precursor/adduct metadata, not peak arrays. A fixed 30-ppm retry is examined
only on empty 10-ppm lists. Labels are consulted afterward for retrospective recall.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
sys.path.insert(0, str(WORK))
from casmi.ranking import canonical_identity, mass_candidates

RESERVATION = 'a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
CHEM = '99474f23d8a67040b0c0f8c70e73592a6f7f656f50103e350ca473451e2169f1'
POOL = '82b8c40315611289b9a4004b3af18d6d3402b3cd5baa4ee5723da07b7e2f6bb0'


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def retry_empty(masses, observed):
    first = mass_candidates(masses, observed, ppm=10.)
    if len(first):
        return first, first, False
    return first, mass_candidates(masses, observed, ppm=30.), True


def self_checks():
    masses = np.array([100., 100.002, 101.])
    a, b, retried = retry_empty(masses, [100.])
    require(a.tolist() == b.tolist() == [0] and not retried,
            'nonempty 10-ppm lists must not expand')
    a, b, retried = retry_empty(np.array([100.002]), [100.])
    require(a.tolist() == [] and b.tolist() == [0] and retried,
            'empty 10-ppm lists must examine the declared 30-ppm window')
    a, b, retried = retry_empty(masses, [np.nan, -1., 0.])
    require(len(a) == len(b) == 0 and retried, 'missing mass must not invent a candidate')
    a, b, retried = retry_empty(np.array([100.004]), [100.])
    require(len(a) == len(b) == 0 and retried, 'retry must remain bounded at 30 ppm')
    return 4


def removal_controls():
    """Exercise isolated function copies; restore the intact decision function."""
    intact = retry_empty
    source = inspect.getsource(intact)
    changes = [('remove_empty_only_gate', 'if len(first):', 'if False:'),
               ('remove_expansion', 'ppm=30.', 'ppm=10.'),
               ('remove_bound', 'ppm=30.', 'ppm=1e9')]
    receipts = []
    for name, before, after in changes:
        require(source.count(before) == 1, 'ambiguous diagnostic mutation')
        namespace = dict(globals())
        exec(compile(source.replace(before, after), '<coverage-mutant>', 'exec'), namespace)
        globals()['retry_empty'] = namespace['retry_empty']
        try:
            self_checks()
        except AssertionError as error:
            receipts.append(dict(name=name, killed=True, reason=str(error)))
        else:
            raise AssertionError('diagnostic removal control survived: ' + name)
        finally:
            globals()['retry_empty'] = intact
    require(self_checks() == 4, 'restored diagnostic failed')
    return receipts


def run():
    tests = self_checks()
    controls = removal_controls()
    sources = dict(groups=CACHE / 'pilot-v1/groups.json',
                   spectra=CACHE / 'pilot-v1/spectra.parquet',
                   identities=CACHE / 'baseline/official-train-identities.parquet',
                   pool=CACHE / 'baseline/assets/casmi26-v2-pool/pool_meta.parquet',
                   chemistry=CACHE / 'baseline/assets/casmi26-v3-models/code/casmi/chem.py',
                   reservation=WORK / 'evidence/bit-holdout/reservation.csv',
                   cohort=WORK / 'evidence/fold-holdout/cohort.csv')
    identity_audit = read(WORK / 'evidence/fold-holdout/audit.json')
    expected = dict(groups=read(WORK / 'evidence/fold-holdout/feature-build.json')['groups_sha256'],
                    spectra=read(WORK / 'evidence/fold-holdout/peak-overlap-audit.json')['spectra_sha256'],
                    identities=identity_audit['official_identity_cache_sha256'],
                    cohort=identity_audit['cohort_sha256'], pool=POOL, chemistry=CHEM,
                    reservation=RESERVATION)
    hashes = {name: sha(path) for name, path in sources.items()}
    require(hashes == expected, 'input provenance differs')
    with sources['reservation'].open(newline='', encoding='utf-8') as stream:
        reserved = {row['official_key'] for row in csv.DictReader(stream)}
    with sources['cohort'].open(newline='', encoding='utf-8') as stream:
        cohort = {row['official_key'] for row in csv.DictReader(stream)}
    groups = read(sources['groups'])
    keys = [g['key'] for g in groups]
    require(len(keys) == 1280 and len(set(keys)) == 1280 and set(keys) == cohort,
            'opened cohort differs')
    require(not set(keys).intersection(reserved), 'fresh reservation overlap')
    columns = ['official_key', 'row_id', 'precursor_mz', 'adduct', 'ionization_mode']
    # Check identity membership before reading measured metadata. Peak arrays are never read.
    identities_only = pd.read_parquet(sources['spectra'], columns=['official_key'])
    require(set(identities_only.official_key).issubset(cohort), 'spectrum outside opened cohort')
    meta = pd.read_parquet(sources['spectra'], columns=columns)
    rows_by_key = {key: frame.sort_values('row_id').groupby('ionization_mode', sort=True)
                   .head(8).to_dict('records') for key, frame in meta.groupby('official_key', sort=False)}
    spec = importlib.util.spec_from_file_location('coverage_chemistry', sources['chemistry'])
    chem = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chem)
    pool = pd.read_parquet(sources['pool'], columns=['key', 'smiles', 'mass', 'pid'])
    masses = pool.mass.to_numpy(float)
    require(np.isfinite(masses).all() and np.all(np.diff(masses) >= 0), 'sorted finite pool masses required')
    identity_cache = pd.read_parquet(sources['identities'], columns=['smiles', 'official_key'])
    key_by_smiles = dict(zip(identity_cache.smiles, identity_cache.official_key))
    pid_keys = {}

    def official(pid):
        pid = int(pid)
        if pid not in pid_keys:
            smiles = str(pool.iloc[pid].smiles)
            pid_keys[pid] = key_by_smiles.get(smiles) or canonical_identity(smiles)
        return pid_keys[pid]

    def deduplicate(pids):
        kept, seen, out = [], set(), []
        for pid in pids:
            identity = official(pid)
            if identity and identity not in seen:
                seen.add(identity); kept.append(int(pid)); out.append(identity)
        return kept, out

    # Fixed policy stage. No answer membership is used in a retrieval decision.
    decisions = []
    for i, g in enumerate(groups):
        rows = rows_by_key.get(g['key'], [])
        require(len(rows) == g['spectra'], 'retained metadata row count differs from original')
        observed = chem.neutral_mass([r['precursor_mz'] for r in rows], [r['adduct'] for r in rows])
        first, proposed, retried = retry_empty(masses, observed)
        require(set(g['pids']).issubset(set(map(int, first))), 'archived candidate outside replayed 10-ppm window')
        require((len(first) == 0) == (len(g['pids']) == 0), 'empty-list status differs')
        if retried:
            for tolerance, selected in [(10., first), (30., proposed)]:
                mask = np.zeros(len(masses), bool)
                for m in observed:
                    if np.isfinite(m) and m > 0:
                        mask |= (masses >= m * (1 - tolerance * 1e-6)) & (masses <= m * (1 + tolerance * 1e-6))
                require(np.array_equal(selected, np.flatnonzero(mask)), 'independent empty-case window check failed')
            pids, candidate_keys = deduplicate(proposed)
        else:
            pids, candidate_keys = list(g['pids']), list(g['candidates'])
        decisions.append(dict(index=i, opaque_id=f'dev-{i:04d}', source_rows=len(rows),
            observed=observed, usable_masses=observed[np.isfinite(observed) & (observed > 0)],
            unknown_adducts=sum(r['adduct'] not in chem.ADDUCTS for r in rows),
            raw_count_10=len(first), count_10=len(g['pids']), raw_count_proposed=len(proposed),
            count_proposed=len(pids), retried=retried, pids=pids, keys=candidate_keys))

    # Only now use answer identities to describe retrospective development recall.
    missing = [i for i, g in enumerate(groups) if g['key'] not in g['candidates']]
    require(len(missing) == 14, 'expected missing-answer census differs')
    details = []
    for i in missing:
        g, d = groups[i], decisions[i]
        truth_smiles = set(identity_cache.loc[identity_cache.official_key == g['key'], 'smiles'])
        found = pool.index[pool.smiles.isin(truth_smiles)].tolist()
        # This is a positive catalog witness, not an assumption that raw pool keys are official keys.
        raw_key_rows = pool.index[pool['key'].eq(g['key'])].tolist()
        found = sorted(set(found) | {pid for pid in raw_key_rows if official(pid) == g['key']})
        require(all(official(pid) == g['key'] for pid in found), 'catalog witness identity mismatch')
        valid = d['usable_masses']
        ppm = np.abs((masses[found, None] - valid[None, :]) / valid[None, :] * 1e6) if found and len(valid) else None
        smallest = float(ppm.min()) if ppm is not None else None
        if not d['source_rows']:
            reason = 'no_opened_measured_rows'
        elif not len(valid):
            reason = 'no_usable_neutral_mass'
        elif not found:
            reason = 'catalog_presence_unresolved'
        elif smallest > 10.:
            reason = 'catalog_present_outside_10ppm'
        else:
            reason = 'in_window_identity_or_retrieval_discrepancy'
        details.append(dict(opaque_id=d['opaque_id'], retained_measured_rows=d['source_rows'],
            usable_neutral_masses=len(valid), unrecognized_adduct_rows=d['unknown_adducts'],
            candidates_10ppm=d['count_10'], candidates_proposed=d['count_proposed'],
            catalog_witness_rows=len(found), min_catalog_mass_error_ppm=smallest,
            diagnosis=reason, empty_only_retry_applied=d['retried'],
            answer_in_proposed=g['key'] in d['keys']))
    final_present = sum(g['key'] in d['keys'] for g, d in zip(groups, decisions))
    report = dict(scope='opened development metadata only; fixed 30ppm empty-only retrospective diagnostic',
        no_policy_change=True, no_ranking_fit_or_scoring=True, holdout_sealed=True,
        peak_arrays_read=False, self_checks=tests, mechanism_removal_controls=controls,
        source_sha256=sha(__file__), inputs=hashes,
        measured_columns=columns, molecules=len(groups), retained_measured_rows=sum(d['source_rows'] for d in decisions),
        original_present=1280-len(missing), proposed_present=final_present,
        original_empty=sum(d['count_10'] == 0 for d in decisions),
        proposed_empty=sum(d['count_proposed'] == 0 for d in decisions),
        unchanged_nonempty=sum(not d['retried'] and d['keys'] == g['candidates'] for g, d in zip(groups, decisions)),
        candidate_entries_before=sum(d['count_10'] for d in decisions),
        candidate_entries_after=sum(d['count_proposed'] for d in decisions),
        missing_answer_cases=details,
        caveats=['Catalog witnesses prove presence; no full-catalog canonicalization was performed to prove absence.',
                 'Thirty ppm was taken from an existing public baseline before inspecting these outcomes, not tuned here.',
                 'New candidate presence is not a ranking gain; no encoder features or ranking scores were computed.',
                 'Observed mass discrepancies do not identify whether calibration, adduct annotation or catalog chemistry caused them.',
                 'No rows removed by the previous overlap audit were restored.'])
    path = HERE / 'coverage-diagnosis.json'
    path.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ['molecules','original_present','proposed_present',
        'original_empty','proposed_empty','unchanged_nonempty','candidate_entries_before','candidate_entries_after']}, indent=2))
    print(json.dumps(details, indent=2))


if __name__ == '__main__':
    run()
