"""Replay only the sealed, already-opened F3 assignment bank into fingerprints.

No raw spectrum cache, encoder, optimizer or fresh holdout measurement is read.
The reservation file supplies identity exclusion only. Old artifacts are inputs.
"""
from __future__ import annotations

import os
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'
import argparse
from dataclasses import replace
import gzip
import hashlib
import json
from multiprocessing import get_context
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'fragment_f3_20261207'
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
sys.path.insert(0, str(WORK))
import numpy as np
from casmi.fragment_score import Graph, Node, Problem

METHODS = ('greedy', 'voracity', 'milp', 'no_edges')
MAIN_METHODS = METHODS[:3]
RESERVATION = 'a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
ORIGINAL_CENSUS = '0b54015b671baef057ff8b442388abf869e6c11a2063cbf46660d869dde211c1'
ORIGINAL_FREEZE = '6e7c9b26d40d4cfe3b6fd396cfb24d90914cbce82ac240bef60fc8943240d7e5'
ENERGY_FREEZE = 'b2f382b3be1a455d1bc35a45ee566c07bdf01d4d630f9665bcc32b9e0d8bd7a2'
PROTOCOL = '4f6aaa7a4e636f78a93f791dd4a5feb529c5255fd2ba7b1b62ccf6263dde7f2f'


def require(value, message):
    if not value:
        raise AssertionError(message)


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    os.replace(temporary, path)


def assert_opened_keys(opened, reserved, requested):
    requested = list(requested)
    require(len(requested) == len(set(requested)), 'duplicate query identity')
    require(set(requested) == set(opened), 'opened cohort identity mismatch')
    require(not set(requested).intersection(reserved), 'reserved identity overlap')


def validate_header(header, record, pids, row_ids, strata):
    require(header.get('kind') == 'query', 'trace header kind')
    require(header['index'] == record['index'] and header['key'] == record['key'], 'query alignment')
    require(header['pids'] == list(pids) and len(pids) == record['candidates'], 'candidate order mismatch')
    require(header['row_ids'] == list(row_ids), 'row order mismatch')
    require(header['strata'] == list(strata), 'stratum alignment mismatch')
    require(header['source_indices'] == record['common_indices'] and len(row_ids) == record['common_spectra'], 'source-index alignment')
    require(header['freeze_sha256'] == record['original_solver_freeze_sha256'], 'original trace freeze changed')


def verify_graph_record(item, ci, si, pid):
    require(item.get('kind') == 'graph' and (item['candidate_index'], item['source_index'], item['pid']) == (ci, si, pid), 'graph cell alignment mismatch')
    payload = item['graph']
    graph = Graph(tuple(payload['weights']), tuple(Node(n['id'], n['peak'], n['rho'], n['root'], tuple(n['parents'])) for n in payload['nodes']), payload.get('provenance', ''))
    digest = graph.digest
    require(digest == item['graph_sha256'], 'stored graph digest mismatch')
    bare = replace(graph, nodes=tuple(replace(node, parents=()) for node in graph.nodes))
    bare_digest = bare.digest
    require(set(item['results']) == set(METHODS), 'method set mismatch')
    graphs = {}
    for method in METHODS:
        used = bare if method == 'no_edges' else graph
        result = item['results'][method]
        actual = Problem(used, .5, .5).score(result['assignment'])
        require(np.isfinite(result['score']) and abs(actual - result['score']) <= 1e-10, 'actual assignment ledger mismatch')
        if method == 'milp':
            require(result['certified'] and result['status'] == 0 and result['gap'] <= 1e-8 and result['bound'] >= actual - 1e-8, 'strict oracle certificate missing')
        else:
            require(result['work_limit'] == 100000 and result['kappa'] == .5 and result['lambda_m'] == .5, 'method budget/objective mismatch')
            require(result['graph_sha256'] == (bare_digest if method == 'no_edges' else digest), 'method shared graph mismatch')
        if method == 'no_edges':
            best = {}
            problem = Problem(bare, .5, .5)
            for node in bare.nodes:
                value = problem.unary(node) - (0. if node.root else .5 * bare.weights[node.peak])
                best[node.peak] = max(best.get(node.peak, 0.), value)
            require(abs(result['score'] - sum(best.values())) <= 1e-8, 'no-edge separable optimum mismatch')
        graphs[method] = used
    require(item['results']['voracity']['score'] >= item['results']['greedy']['score'] - 1e-8, 'greedy retention failed')
    require(item['results']['milp']['score'] >= max(item['results'][m]['score'] for m in MAIN_METHODS[:2]) - 1e-8, 'oracle below feasible incumbent')
    return graphs


def preflight():
    """Inspect identity manifests before opening any trace/feature measurement."""
    import csv
    require(sha(HERE / 'PROTOCOL.md') == PROTOCOL, 'frozen protocol changed')
    require(sha(OLD / 'full-census.json') == ORIGINAL_CENSUS, 'original census changed')
    require(sha(OLD / 'full-feature-freeze.json') == ORIGINAL_FREEZE, 'original solver freeze changed')
    require(sha(OLD / 'energy-v2/full-feature-freeze.json') == ENERGY_FREEZE, 'corrected energy freeze changed')
    original = read(OLD / 'full-census.json')
    corrected = read(OLD / 'energy-v2/full-census.json')
    require(corrected['original_solver_census_sha256'] == ORIGINAL_CENSUS and corrected['feature_freeze_sha256'] == ENERGY_FREEZE, 'energy census lineage mismatch')
    require(corrected['queries'] == 1280 and corrected['available_queries'] == 940 and corrected['graphs_scored'] == corrected['oracle_certified'] == 451872, 'reference census size changed')
    reservation = WORK / 'evidence/bit-holdout/reservation.csv'
    cohort = WORK / 'evidence/fold-holdout/cohort.csv'
    require(sha(reservation) == RESERVATION, 'holdout reservation seal changed')
    with reservation.open(newline='', encoding='utf-8') as stream:
        reserved = {row['official_key'] for row in csv.DictReader(stream)}
    with cohort.open(newline='', encoding='utf-8') as stream:
        opened = {row['official_key'] for row in csv.DictReader(stream)}
    assert_opened_keys(opened, reserved, [r['key'] for r in corrected['records']])
    oldfreeze = read(OLD / 'full-feature-freeze.json')
    groups_path = CACHE / 'pilot-v1/groups.json'
    expected_groups = oldfreeze['inputs'][str(groups_path)]
    require(sha(groups_path) == expected_groups, 'opened routing manifest changed')
    groups = read(groups_path)
    assert_opened_keys(opened, reserved, [g['key'] for g in groups])
    for qi, (old, new, group) in enumerate(zip(original['records'], corrected['records'], groups)):
        require(qi == old['index'] == new['index'] and old['key'] == new['key'] == group['key'], 'census/query order changed')
        require(old['trace_sha256'] == new['trace_sha256'] and old['graph_sequence_sha256'] == new['graph_sequence_sha256'], 'trace lineage changed')
        require(new['candidates'] == len(group['pids']) and new['common_indices'] == old['common_indices'], 'candidate or observation universe changed')
        require(new['original_solver_freeze_sha256'] == ORIGINAL_FREEZE, 'trace freeze lineage changed')
    f2freeze = read(WORK / 'evidence/fragment-f2/feature-freeze.json')
    for name, digest in f2freeze['sources'].items():
        require(sha(WORK / name) == digest, 'original source changed: ' + name)
    for name, digest in read(OLD / 'energy-v2/full-feature-freeze.json')['source_files'].items():
        require(sha(OLD / name) == digest, 'old feature source changed: ' + name)
    return corrected, groups, dict(original_census_sha256=ORIGINAL_CENSUS,
        energy_census_sha256=sha(OLD / 'energy-v2/full-census.json'), energy_freeze_sha256=ENERGY_FREEZE,
        groups_sha256=sha(groups_path), cohort_sha256=sha(cohort), reservation_sha256=RESERVATION,
        no_fresh_measurement_read=True, no_raw_spectrum_cache_read=True)


def calculate(task):
    """One query per worker; only one candidate's descriptors retained at once."""
    import fingerprint as fp
    record, pids, destination, freeze_sha = task
    destination = Path(destination)
    qi = record['index']
    output = destination / 'queries' / f'{qi:04d}.npz'
    receipt_path = output.with_suffix('.json')
    if receipt_path.exists():
        receipt = read(receipt_path)
        require(receipt['feature_freeze_sha256'] == freeze_sha and sha(output) == receipt['features_sha256'], 'checkpoint stale or corrupt')
        return receipt
    began = time.perf_counter()
    trace = OLD / 'cache/full/queries' / f'{qi:04d}.jsonl.gz'
    energy_path = OLD / 'energy-v2/cache/full/queries' / f'{qi:04d}.npz'
    require(sha(trace) == record['trace_sha256'], 'trace bytes changed')
    require(sha(energy_path) == record['features_sha256'], 'corrected spectrum feature bytes changed')
    with np.load(energy_path, allow_pickle=False) as source:
        values = {name: source[name] for name in source.files}
    ns, nc = record['common_spectra'], record['candidates']
    row_ids, strata = values['row_ids'].tolist(), values['strata'].tolist()
    offsets = values['raw_energy_offsets']
    require(len(offsets) == ns + 1 and offsets[0] == 0 and offsets[-1] == len(values['raw_energy_values']) and np.all(np.diff(offsets) >= 0), 'raw energy offsets malformed')
    energies = [values['raw_energy_values'][offsets[i]:offsets[i + 1]].tolist() for i in range(ns)]
    require(values['source_indices'].tolist() == record['common_indices'], 'corrected observation order mismatch')
    for method in METHODS:
        require(values[method].shape == (nc, 38) and values[method + '_per_spectrum'].shape == (nc, ns, 12), 'source feature dimensions changed')
    outputs = {m: np.zeros((nc, len(fp.FEATURE_NAMES)), dtype=float) for m in METHODS}
    outputs.update({m + '_identity_removed': np.zeros_like(outputs[m]) for m in MAIN_METHODS})
    digest = hashlib.sha256()
    graphs_count = edges = certified = 0
    changed = {m: 0 for m in MAIN_METHODS}
    pair_count = energy_pair_count = 0
    shared_availability = None
    with gzip.open(trace, 'rt', encoding='utf-8') as stream:
        header = json.loads(next(stream))
        validate_header(header, record, pids, row_ids, strata)
        for ci, pid in enumerate(pids):
            descriptors = {m: [] for m in METHODS}
            for sj, si in enumerate(record['common_indices']):
                line = next(stream, None)
                require(line is not None, 'trace missing graph cells')
                item = json.loads(line)
                graphs = verify_graph_record(item, ci, si, pid)
                digest.update(item['graph_sha256'].encode())
                graphs_count += 1
                certified += int(item['results']['milp']['certified'])
                edges += sum(len(n.parents) for n in graphs['greedy'].nodes)
                for method in METHODS:
                    result = item['results'][method]
                    stored = values[method + '_per_spectrum'][ci, sj]
                    require(abs(float(stored[0] + stored[4]) - result['score']) <= 1e-10, 'stored spectrum objective differs')
                    descriptors[method].append(fp.describe_spectrum(graphs[method], result['assignment']))
            for method in METHODS:
                current = fp.fingerprint(descriptors[method], energies, strata)
                outputs[method][ci] = current['values']
                require(tuple(current['names']) == tuple(fp.FEATURE_NAMES), 'fingerprint coordinate order changed')
                if shared_availability is None:
                    shared_availability = np.array(current['values'][-4:], copy=True)
                require(np.array_equal(current['values'][-4:], shared_availability), 'candidate or method availability changed')
                pair_count, energy_pair_count = current['pair_count'], current['energy_pair_count']
                if method in MAIN_METHODS:
                    removed = fp.fingerprint(descriptors[method], energies, strata, identity_removed=True)
                    outputs[method + '_identity_removed'][ci] = removed['values']
                    changed[method] += int(not np.array_equal(current['values'], removed['values']))
                    require(current['pair_count'] == removed['pair_count'] and current['energy_pair_count'] == removed['energy_pair_count'], 'identity ablation changed observations')
                    require(np.array_equal(removed['values'][-4:], shared_availability), 'identity ablation changed availability')
        require(not any(line.strip() for line in stream), 'trace contains extra graph cells')
    require(graphs_count == record['graphs_scored'] == nc * ns and certified == record['oracle_certified'], 'graph count mismatch')
    require(digest.hexdigest() == record['graph_sequence_sha256'], 'graph sequence mismatch')
    for matrix in outputs.values():
        require(np.isfinite(matrix).all(), 'nonfinite new fingerprint')
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(output.name + '.tmp')
    with temporary.open('wb') as stream:
        np.savez_compressed(stream, **outputs)
    os.replace(temporary, output)
    receipt = dict(index=qi, key=record['key'], candidates=nc, common_spectra=ns,
        file=str(output.relative_to(destination)).replace('\\', '/'), features_sha256=sha(output),
        feature_freeze_sha256=freeze_sha, source_trace_sha256=record['trace_sha256'],
        source_energy_features_sha256=record['features_sha256'], graph_sequence_sha256=digest.hexdigest(),
        graphs_checked=graphs_count, strict_certificates_checked=certified, graph_edges=edges,
        pair_count=int(pair_count), energy_pair_count=int(energy_pair_count),
        shared_availability=[] if shared_availability is None else shared_availability.tolist(),
        all_candidate_method_availability_identical=True,
        identity_changed_candidates=changed, seconds=time.perf_counter() - began)
    write(receipt_path, receipt)
    return receipt


def run(output, workers=4, freeze_only=False):
    import fingerprint as fp
    output = Path(output).resolve()
    require(output.is_relative_to(HERE), 'bank output must remain inside this research directory')
    census, groups, inputs = preflight()
    # Parent freezes the protocol and source-removal control receipts before GO.
    controls = {}
    for name in ('fingerprint-controls.json', 'bank-controls.json'):
        path = HERE / name
        require(path.exists(), 'required source-removal controls missing: ' + name)
        receipt = read(path)
        require(receipt.get('baseline_pass') is True and receipt.get('restored_pass') is True, 'intact/restored controls failed: ' + name)
        require(bool(receipt.get('mutants')) and all(v.get('killed') is True for v in receipt['mutants'].values()), 'source-removal controls incomplete: ' + name)
        require(bool(receipt.get('sources')), 'control source hashes absent: ' + name)
        for source, digest in receipt['sources'].items():
            require(sha(HERE / source) == digest, 'control source changed: ' + source)
        controls[name] = sha(path)
    source_names = ('bank.py', 'test_bank.py', 'bank_controls.py', 'fingerprint.py',
                    'test_fingerprint.py', 'fingerprint_controls.py', 'PROTOCOL.md')
    freeze = dict(schema=1, inputs=inputs, controls_sha256=controls,
        sources={name: sha(HERE / name) for name in source_names}, feature_names=list(fp.FEATURE_NAMES),
        config=dict(methods=list(METHODS), heuristics_work_limit=100000, kappa=.5, lambda_m=.5,
                    cached_milp_seconds=60, cached_milp_nodes=100000, new_solver_calls=0,
                    original_common_bank_only=True, workers=workers),
        created_before_trace_reads=True, no_labels_used_for_feature_construction=True,
        holdout_sealed=True, original_bank_unchanged=True)
    freeze_path = output / 'feature-freeze.json'
    if freeze_path.exists():
        require(read(freeze_path) == freeze, 'new bank freeze changed')
    else:
        write(freeze_path, freeze)
    freeze_sha = sha(freeze_path)
    if freeze_only:
        print(json.dumps(dict(freeze_sha256=freeze_sha, freeze_only=True)), flush=True)
        return
    tasks = [(r, groups[r['index']]['pids'], str(output), freeze_sha) for r in census['records']]
    records = []
    began = time.perf_counter()
    with get_context('spawn').Pool(workers) as pool:
        for record in pool.imap_unordered(calculate, tasks, chunksize=1):
            records.append(record)
            if len(records) % 40 == 0:
                print(f'Fingerprint bank {len(records)}/1280; elapsed {time.perf_counter()-began:.1f}s', flush=True)
    records.sort(key=lambda r: r['index'])
    require([r['index'] for r in records] == list(range(1280)), 'final query index mismatch')
    require(sha(WORK / 'evidence/bit-holdout/reservation.csv') == RESERVATION, 'reservation changed during replay')
    for name, digest in freeze['sources'].items():
        require(sha(HERE / name) == digest, 'source changed during bank build: ' + name)
    summary = dict(schema=1, queries=1280, feature_names=list(fp.FEATURE_NAMES),
        feature_freeze_sha256=freeze_sha, records=records,
        available_queries=sum(r['common_spectra'] > 0 for r in records),
        pair_available_queries=sum(r['pair_count'] > 0 for r in records),
        energy_pair_available_queries=sum(r['energy_pair_count'] > 0 for r in records),
        graphs_checked=sum(r['graphs_checked'] for r in records),
        strict_certificates_checked=sum(r['strict_certificates_checked'] for r in records),
        identity_changed_candidates={m: sum(r['identity_changed_candidates'][m] for r in records) for m in MAIN_METHODS},
        seconds=time.perf_counter() - began, holdout_sealed=True, no_new_solver_calls=True,
        no_new_ranking_fit=True, no_raw_spectrum_cache_read=True)
    write(output / 'census.json', summary)
    print(json.dumps({k:v for k,v in summary.items() if k != 'records'}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=HERE / 'local-work/bank-v1')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--freeze-only', action='store_true')
    args = parser.parse_args()
    if not 1 <= args.workers <= 8:
        raise ValueError('workers must be between one and eight')
    run(args.output, args.workers, args.freeze_only)
