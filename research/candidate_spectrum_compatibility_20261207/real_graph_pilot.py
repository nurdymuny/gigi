"""At most six predeclared opened-development graph attempts; no ranking fit.

Selection uses metadata eligibility only. The selection receipt is saved before
loading selected peak arrays or attempting any candidate graph. Refused cells
are recorded and never replaced by easier cases.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
BASE = HERE.parent / 'casmi_submission_readiness_20261207/baseline-v1'
ASSET_MANIFEST_SHA = 'e4f4624f3938ccd254bccab2f476f3fc136e2e942996097ac0392603074a0035'
CENSUS_MANIFEST_SHA = 'c975d15483eeca22b7564ff2f5390dad016afb15a1539b1d1f7e5b288ff9fa66'
METHODS = ('greedy', 'voracity', 'milp')
CONFIG = dict(kappa=.5, lambda_m=.5, heuristic_assignment_checks=100000,
              milp_nodes=100000, milp_seconds=60., max_graph_nodes=2048,
              max_graph_edges=16384, max_fragment_records=200000,
              equal_wall_clock_budgets=False, score_target='actual_algorithm_output')


def require(value, message):
    if not value:
        raise AssertionError(message)


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def json_default(value):
    if hasattr(value, 'tolist'):
        return value.tolist()
    raise TypeError(type(value).__name__)


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False,
                                    default=json_default) + '\n', encoding='utf-8')


def select_cells(manifest, arrays):
    """First three qualifying queries, lowest row ID, first two eligible columns.

    Validate every eligibility matrix and its declared partial indices before
    choosing anything. Candidate indices stay in their original universe/order.
    """
    import numpy as np
    records = manifest['records']
    require([r['index'] for r in records] == list(range(len(records))), 'census order changed')
    chosen_queries, cells = [], []
    for record in records:
        pids, row_ids = record['pids'], record['spectrum_ids']
        require(len(pids) == len(set(pids)) and len(row_ids) == len(set(row_ids)), 'duplicate IDs')
        require([str(r['row_id']) for r in record['spectra']] == list(map(str, row_ids)),
                'spectrum metadata alignment differs')
        mask = np.asarray(arrays[record['eligibility_array']])
        require(mask.dtype == np.bool_ and mask.shape == (len(pids), len(row_ids)),
                'eligibility matrix shape/type differs')
        counts = mask.sum(axis=0)
        partial = np.flatnonzero((counts > 0) & (counts < len(pids))).tolist()
        require(partial == record['partial_spectrum_indices'], 'partial-spectrum census differs')
        if not partial or len(chosen_queries) >= 3:
            continue
        si = min(partial, key=lambda j: int(row_ids[j]))
        indices = np.flatnonzero(mask[:, si])[:2].tolist()
        chosen_queries.append(record['index'])
        for ci in indices:
            cells.append(dict(query_index=record['index'], opaque_id=record['opaque_id'],
                candidate_index=ci, pid=int(pids[ci]), spectrum_index=si,
                row_id=int(row_ids[si]), candidate_count=len(pids),
                compatible_candidate_count=int(counts[si]), spectrum_count=len(row_ids),
                spectrum_metadata=record['spectra'][si], score_state='unknown'))
    require(len(cells) <= 6, 'pilot selection exceeded its declared limit')
    return cells


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def run(manifest_path, destination):
    import numpy as np
    import pandas as pd
    manifest_path, destination = Path(manifest_path).resolve(), Path(destination).resolve()
    require(destination.is_relative_to(HERE) and not destination.exists(),
            'use a fresh pilot output directory within this research folder')
    require(not (HERE / 'pilot-results.json').exists(), 'pilot result already exists; do not overwrite')
    destination.mkdir(parents=True)
    os.environ['NUMBA_CACHE_DIR'] = str(destination / 'numba-cache')
    os.environ['OMP_NUM_THREADS'] = '1'
    os.environ['OPENBLAS_NUM_THREADS'] = '1'

    require(sha(manifest_path) == CENSUS_MANIFEST_SHA, 'frozen census manifest changed')
    manifest = read(manifest_path)
    require(manifest['schema'] == 1, 'unknown census schema')
    require(sha(HERE / 'PROTOCOL.md') == manifest['protocol_sha256'], 'protocol differs from census')
    require(sha(HERE / 'compatibility.py') == manifest['core_sha256'], 'compatibility core differs')
    arrays_path = (manifest_path.parent / manifest['arrays_file']).resolve()
    require(arrays_path.is_relative_to(manifest_path.parent), 'census array path escaped its folder')
    require(sha(arrays_path) == manifest['arrays_sha256'], 'census arrays changed')
    with np.load(arrays_path, allow_pickle=False) as arrays:
        cells = select_cells(manifest, arrays)
    require(cells, 'no qualifying metadata cells; no substitute selection permitted')

    prior = read(HERE.parent / 'precursor_consistency_20261207/local-work/census-v2/freeze.json')
    data_paths = dict(groups=CACHE / 'pilot-v1/groups.json', spectra=CACHE / 'pilot-v1/spectra.parquet',
        pool=CACHE / 'baseline/assets/casmi26-v2-pool/pool_meta.parquet',
        reservation=WORK / 'evidence/bit-holdout/reservation.csv',
        cohort=WORK / 'evidence/fold-holdout/cohort.csv')
    data_hashes = {name: sha(path) for name, path in data_paths.items()}
    for name, digest in data_hashes.items():
        require(digest == prior['input_sha256'][name], 'opened input changed: ' + name)
        if name in manifest['input_sha256']:
            require(digest == manifest['input_sha256'][name], 'census input differs: ' + name)
    groups = read(data_paths['groups'])
    cohort = set(pd.read_csv(data_paths['cohort'], usecols=['official_key']).official_key)
    reservation = pd.read_csv(data_paths['reservation'], usecols=['official_key', 'role'])
    require(len(groups) == 1280 and len(cohort) == 1280 and {g['key'] for g in groups} == cohort,
            'opened routing cohort differs')
    require(not cohort.intersection(set(reservation.official_key)), 'reserved identity overlap')
    require(Counter(reservation.role) == {'train_pool': 47357, 'validation': 2048, 'test': 4096},
            'reserved role counts differ')
    # Check the complete cache membership before reading any peak column.
    membership = pd.read_parquet(data_paths['spectra'], columns=['official_key'])
    require(set(membership.official_key).issubset(cohort), 'spectra cache escapes opened cohort')
    selected_keys = sorted({groups[cell['query_index']]['key'] for cell in cells})
    selected_rows = sorted({cell['row_id'] for cell in cells})
    for cell in cells:
        group = groups[cell['query_index']]
        record = manifest['records'][cell['query_index']]
        require(record['pids'] == group['pids'], 'census candidate universe/order changed')
        require(cell['pid'] == group['pids'][cell['candidate_index']], 'selected candidate misaligned')
        require(cell['spectrum_count'] == group['spectra'], 'retained spectrum count changed')

    asset_manifest_path = BASE / 'asset-manifest.json'
    require(sha(asset_manifest_path) == ASSET_MANIFEST_SHA, 'verified public asset manifest changed')
    asset_manifest = read(asset_manifest_path)
    roots = {'pool': CACHE / 'baseline/assets/casmi26-v2-pool',
             'models': CACHE / 'baseline/assets/casmi26-v3-models'}
    names = ['pool_meta', 'pool_frag_mass', 'pool_frag_off',
             'code_chem', 'code_fpnet', 'code_spectra', 'code_frag']
    verified, asset_hashes = {}, {}
    for name in names:
        item = asset_manifest['assets'][name]
        path = roots[item['root']] / item['path']
        require(path.stat().st_size == item['size'] and sha(path) == item['sha256'],
                'public asset changed: ' + name)
        verified[name], asset_hashes[name] = path, item['sha256']
    f2_freeze_path = WORK / 'evidence/fragment-f2/feature-freeze.json'
    f2_freeze = read(f2_freeze_path)
    source_names = ['f2_fragment_fast.py', 'f2_fragment_graph.py', 'f2_fragment_oracle.py',
                    'fragment_graph.py', 'fragment_score.py']
    source_hashes = {}
    for name in source_names:
        path = WORK / 'casmi' / name
        digest = sha(path)
        require(digest == f2_freeze['sources']['casmi\\' + name], 'frozen F2 source changed: ' + name)
        source_hashes['casmi/' + name] = digest
    source_hashes.update(pilot=sha(__file__), protocol=sha(HERE / 'PROTOCOL.md'),
                         compatibility=sha(HERE / 'compatibility.py'),
                         runtime_assets=sha(BASE / 'runtime_assets.py'))
    selection = dict(schema=1, kind='bounded_metadata_selected_graph_feasibility',
        created_utc=datetime.now(timezone.utc).isoformat(), source_sha256=source_hashes,
        input_sha256=data_hashes, public_asset_sha256=asset_hashes,
        census_manifest_sha256=sha(manifest_path), census_arrays_sha256=sha(arrays_path),
        asset_manifest_sha256=ASSET_MANIFEST_SHA, f2_freeze_sha256=sha(f2_freeze_path),
        selection_rule='first three proper-partial queries; lowest source row ID; first two eligible original candidates',
        selected_cells=cells, config=CONFIG, answers_consulted=False,
        fresh_holdout_sealed=True, original_candidates_preserved=True,
        no_graph_built_yet=True, no_new_ranking_or_submission=True)
    write(destination / 'selection-freeze.json', selection)
    selection_sha = sha(destination / 'selection-freeze.json')
    print('Frozen pilot selection: ' + json.dumps([(c['opaque_id'], c['row_id'], c['pid']) for c in cells]), flush=True)

    # Only selected opened rows and measured columns are returned from Parquet.
    columns = ['official_key', 'row_id', 'precursor_mz', 'adduct', 'ionization_mode',
               'ms2_mzs', 'ms2_normalized_intensities']
    spectra = pd.read_parquet(data_paths['spectra'], columns=columns,
        filters=[('official_key', 'in', selected_keys), ('row_id', 'in', selected_rows)])
    expected_pairs = {(groups[c['query_index']]['key'], c['row_id']) for c in cells}
    actual_pairs = list(zip(spectra.official_key, map(int, spectra.row_id)))
    require(len(actual_pairs) == len(set(actual_pairs)) and set(actual_pairs) == expected_pairs,
            'scoped peak read returned wrong or duplicate rows')
    by_row = {(r['official_key'], int(r['row_id'])): r for r in spectra.to_dict('records')}
    pool = pd.read_parquet(verified['pool_meta'], columns=['smiles', 'mass'])
    fragment_masses = np.load(verified['pool_frag_mass'], mmap_mode='r', allow_pickle=False)
    offsets = np.load(verified['pool_frag_off'], mmap_mode='r', allow_pickle=False)

    sys.path.insert(0, str(WORK))
    runtime = _load_module('pilot_runtime_assets', BASE / 'runtime_assets.py')
    chem, fpnet, _, frag = runtime.import_helpers(verified, destination / 'verified-code')
    core = _load_module('pilot_compatibility', HERE / 'compatibility.py')
    from casmi.fragment_graph import enumerate_fragments, unique_masses, Refusal
    from casmi.f2_fragment_graph import Prepared, build_indexed
    from casmi.f2_fragment_fast import solve_fast
    from casmi.f2_fragment_oracle import certify_strict
    from casmi.fragment_score import Graph, Problem
    warm_started = time.perf_counter()
    solve_fast(Graph((), ()), 'greedy', kappa=.5, lambda_m=.5, limit=100000)
    warm_seconds = time.perf_counter() - warm_started
    results = []
    for cell in cells:
        started = time.perf_counter()
        result = dict(**cell, graph_state='not_computed', graph_sha256=None,
                      methods={method: dict(score=None, score_state='unknown') for method in METHODS})
        row = by_row[groups[cell['query_index']]['key'], cell['row_id']]
        measured = {name: row[name] for name in core.SPECTRUM_FIELDS}
        measured['row_id'] = str(measured['row_id'])
        require(measured == cell['spectrum_metadata'], 'selected measured metadata differs from census')
        ledger = core.build_ledger([cell['pid']], [float(pool.iloc[cell['pid']].mass)], [measured], chem.ADDUCTS)
        require(ledger['metadata_eligible'] == [[True]], 'selected cell is not metadata eligible')
        try:
            mz = np.asarray(row['ms2_mzs'], float)
            intensity = np.asarray(row['ms2_normalized_intensities'], float)
            if (mz.ndim != 1 or intensity.shape != mz.shape or not np.isfinite(mz).all()
                    or not np.isfinite(intensity).all() or np.any(intensity < 0)):
                raise Refusal('invalid_peak_data')
            pm, sqrt_intensity = fpnet.prep_peaks(mz, intensity, row['precursor_mz'])
            pi = sqrt_intensity * sqrt_intensity
            fs, bonds = enumerate_fragments(str(pool.iloc[cell['pid']].smiles), chem, frag,
                                           max_out=CONFIG['max_fragment_records'])
            cached = fragment_masses[offsets[cell['pid']]:offsets[cell['pid'] + 1]]
            require(np.array_equal(unique_masses(fs, fragment_masses.dtype), cached),
                    'candidate fragment mass provenance parity failed')
            prepared = Prepared(fs, bonds, frag)
            graph, _ = build_indexed(prepared, pm, pi, row['adduct'], chem, frag,
                max_nodes=CONFIG['max_graph_nodes'], max_edges=CONFIG['max_graph_edges'],
                source_id=f'partial-pilot:{cell["opaque_id"]}:{cell["row_id"]}:{cell["pid"]}')
            actual = np.zeros(len(pm), bool)
            for node in graph.nodes:
                actual[node.peak] = True
            official = np.zeros(len(pm), bool)
            for delta in frag.ion_deltas(row['adduct']):
                official |= frag.explain_peaks(cached, np.asarray(pm, float),
                    np.sqrt(np.asarray(pi, float)), delta, 2, .01, 15.)
            require(np.array_equal(actual, official), 'exact baseline match-mask parity failed')
            result.update(graph_state='built', graph_sha256=graph.digest,
                raw_peaks=len(mz), prepared_peaks=len(pm), matched_peaks=int(actual.sum()),
                fragment_records=len(fs), unique_cached_fragment_masses=len(cached),
                graph_nodes=len(graph.nodes), graph_edges=sum(len(n.parents) for n in graph.nodes),
                mass_provenance_parity=True, exact_match_mask_parity=True)
            graph_path = destination / f'graph-{cell["query_index"]:04d}-{cell["pid"]}.json'
            write(graph_path, dict(graph=asdict(graph), graph_sha256=graph.digest,
                                  prepared_mz=pm, prepared_intensity=pi,
                                  baseline_match_mask=official, config=CONFIG))
            result['graph_artifact_sha256'] = sha(graph_path)
            problem = Problem(graph, .5, .5, expected_hash=graph.digest)
            for method in METHODS:
                begin = time.perf_counter()
                before = graph.digest
                output = (certify_strict(graph, .5, .5, time_limit=60., node_limit=100000)
                          if method == 'milp' else
                          solve_fast(graph, method, .5, .5, limit=100000, expected_hash=before))
                require(graph.digest == before, 'solver changed the shared graph')
                score = output.get('score')
                if score is not None:
                    require(np.isfinite(score) and -1e-12 <= score <= 1 + 1e-12,
                            'solver output outside normalized numerical range')
                    require(abs(problem.score(output['assignment']) - score) <= 1e-9,
                            'solver result disagrees with independent objective')
                result['methods'][method] = dict(score=score,
                    score_state='known_algorithm_output' if score is not None else 'unknown',
                    graph_sha256=before, seconds=time.perf_counter() - begin,
                    budget_unit='MILP branch-and-bound nodes' if method == 'milp' else 'distinct assignment evaluations',
                    solver_result=output)
            require(result['methods']['voracity']['score'] >= result['methods']['greedy']['score'] - 1e-8,
                    'Voracity failed to retain the greedy incumbent')
            if result['methods']['milp']['solver_result'].get('certified'):
                require(result['methods']['milp']['score'] >= max(result['methods'][m]['score'] for m in METHODS[:2]) - 1e-8,
                        'certified MILP score below a known feasible incumbent')
        except Refusal as error:
            result.update(graph_state='refused', refusal_reason=str(error))
        result['seconds'] = time.perf_counter() - started
        results.append(result)
        write(destination / 'attempts-so-far.json', results)
        print(f'Pilot cell {len(results)}/{len(cells)}: {cell["opaque_id"]}, pid={cell["pid"]}, {result["graph_state"]}', flush=True)

    require(sha(destination / 'selection-freeze.json') == selection_sha, 'selection changed during attempts')
    require(sha(__file__) == source_hashes['pilot'] and sha(HERE / 'compatibility.py') == source_hashes['compatibility'],
            'pilot or eligibility core changed during run')
    require(sha(manifest_path) == selection['census_manifest_sha256'], 'census changed during run')
    report = dict(schema=1, kind='six_cell_graph_plumbing_feasibility_not_ranking_evidence',
        selection_freeze_sha256=selection_sha, output_directory=str(destination), config=CONFIG,
        selected_queries=len({c['query_index'] for c in cells}), attempted_cells=len(results),
        built_cells=sum(r['graph_state'] == 'built' for r in results),
        refused_cells=sum(r['graph_state'] == 'refused' for r in results),
        certified_milp_cells=sum(r['methods']['milp'].get('solver_result', {}).get('certified', False) for r in results),
        warmup_seconds=warm_seconds, results=results,
        answers_consulted=False, fresh_holdout_sealed=True, no_candidate_replacement=True,
        no_ranking_fit=True, no_mrr_computed=True, no_submission_change=True,
        caveats=['Selected by frozen metadata order, not representative sampling.',
                 'Assignment evaluations and MILP nodes are different work units.',
                 'A known heuristic output is not a certified optimal score.',
                 'Refused/uncomputed cells remain unknown, not zero.'])
    write(destination / 'pilot-results.json', report)
    write(HERE / 'pilot-results.json', report)
    print(json.dumps({key: report[key] for key in ['attempted_cells', 'built_cells', 'refused_cells', 'certified_milp_cells']}), flush=True)


def self_test():
    import unittest
    import numpy as np

    class SelectionTests(unittest.TestCase):
        def fixture(self):
            records, arrays = [], {}
            for qi in range(5):
                # First column has lower eligible candidate index, but higher row ID.
                mask = np.array([[True, False], [False, True], [False, True], [False, True]], dtype=bool)
                if qi == 0:
                    mask[:] = True
                key = f'q{qi:04d}_eligible'
                arrays[key] = mask
                records.append(dict(index=qi, opaque_id=f'dev-{qi:04d}', pids=[30, 20, 10, 40],
                    spectrum_ids=['9', '2'], spectra=[{'row_id': '9'}, {'row_id': '2'}],
                    eligibility_array=key, partial_spectrum_indices=[] if qi == 0 else [0, 1]))
            return dict(records=records), arrays

        def test_exact_predeclared_selection(self):
            manifest, arrays = self.fixture()
            result = select_cells(manifest, arrays)
            self.assertEqual([(c['query_index'], c['row_id'], c['pid']) for c in result],
                             [(q, 2, pid) for q in [1, 2, 3] for pid in [20, 10]])

        def test_one_eligible_candidate_not_replaced(self):
            manifest, arrays = self.fixture()
            arrays['q0001_eligible'][2:, 1] = False
            result = select_cells(manifest, arrays)
            self.assertEqual([c['pid'] for c in result if c['query_index'] == 1], [20])
            self.assertEqual(len(result), 5)

        def test_late_matrix_corruption_is_not_ignored(self):
            manifest, arrays = self.fixture()
            arrays['q0004_eligible'] = arrays['q0004_eligible'].astype(int)
            with self.assertRaisesRegex(AssertionError, 'shape/type'):
                select_cells(manifest, arrays)

    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(SelectionTests))
    if not result.wasSuccessful():
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--manifest', type=Path, default=HERE / 'local-work/census-v1/manifest.json')
    parser.add_argument('--output', type=Path, default=HERE / 'pilot-local-work/run-v1')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        run(args.manifest, args.output)
