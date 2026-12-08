"""Exact parallel identity memoization for already-frozen precursor decisions.

Never reads spectrum columns, answer identities, or holdout measurements; never
changes a candidate decision, chemistry parameter, tautomer limit, or ranking.
Byte hashes verify pinned inputs without decoding the spectrum/holdout files.
"""
from __future__ import annotations

import os
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time


HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
BASE = HERE.parent / 'casmi_submission_readiness_20261207/baseline-v1'
OUTPUT = HERE / 'local-work/census-v2'
WORKERS = 4
EXPECTED_COUNT = 13839
IDENTIFY = None


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source_paths():
    return dict(groups=CACHE / 'pilot-v1/groups.json', spectra=CACHE / 'pilot-v1/spectra.parquet',
        identities=CACHE / 'baseline/official-train-identities.parquet',
        pool=CACHE / 'baseline/assets/casmi26-v2-pool/pool_meta.parquet',
        chemistry=CACHE / 'baseline/assets/casmi26-v3-models/code/casmi/chem.py',
        reservation=WORK / 'evidence/bit-holdout/reservation.csv',
        cohort=WORK / 'evidence/fold-holdout/cohort.csv')


def verify(freeze, decision_freeze):
    expected_code = {
        HERE / 'PROTOCOL.md': freeze['protocol_sha256'],
        HERE / 'run_census.py': freeze['source_sha256'],
        HERE / 'consistency.py': freeze['core_sha256'],
        WORK / 'casmi/ranking.py': freeze['ranking_helper_sha256'],
        BASE / 'inference_adapter.py': freeze['baseline_adapter_sha256'],
        BASE / 'notebook/voracity-casmi-spectrum-relationships.ipynb': freeze['baseline_notebook_sha256'],
    }
    for path, expected in expected_code.items():
        require(sha(path) == expected, 'pinned source changed: ' + str(path))
    require({name: sha(path) for name, path in source_paths().items()} == freeze['input_sha256'],
            'pinned input byte hash changed')
    require(sha(OUTPUT / 'measured-decisions.json') == decision_freeze['decisions_sha256'],
            'frozen measured decisions changed')


def init_worker(expected_ranking):
    global IDENTIFY
    require(sha(WORK / 'casmi/ranking.py') == expected_ranking, 'worker ranking helper differs')
    sys.path.insert(0, str(WORK))
    import rdkit
    require(rdkit.__version__ == '2026.03.3', 'exact pinned RDKit version required')
    from casmi.ranking import canonical_identity
    IDENTIFY = canonical_identity


def identify_task(task):
    pid, smiles = task
    key = IDENTIFY(smiles)
    require(key is None or isinstance(key, str) and len(key) == 14,
            'canonical identity has unexpected type')
    return pid, key


def main():
    started = time.perf_counter()
    destination = OUTPUT / 'parallel-identity-cache.json'
    require(not destination.exists(), 'completed identity cache already exists; do not overwrite')
    freeze_path, decision_freeze_path = OUTPUT / 'freeze.json', OUTPUT / 'decision-freeze.json'
    freeze_hash, decision_freeze_hash = sha(freeze_path), sha(decision_freeze_path)
    freeze, decision_freeze = read(freeze_path), read(decision_freeze_path)
    script_hash = sha(__file__)
    verify(freeze, decision_freeze)
    decisions = read(OUTPUT / 'measured-decisions.json')
    groups = read(source_paths()['groups'])
    require(len(decisions) == len(groups) == 1280, 'fixed opened cohort size differs')
    require([d['opaque_id'] for d in decisions] == [f'dev-{i:04d}' for i in range(1280)],
            'frozen opaque query ordering differs')
    # Only the saved candidate PIDs determine which structures are evaluated.
    requested = sorted({int(pid) for d in decisions for pid in d['alternative_raw_pids']})
    require(len(requested) == EXPECTED_COUNT, 'expected frozen alternative PID union differs')
    requested_hash = hashlib.sha256(json.dumps(requested, separators=(',', ':')).encode()).hexdigest()
    import pandas as pd
    pool = pd.read_parquet(source_paths()['pool'], columns=['smiles'])
    require(requested[0] >= 0 and requested[-1] < len(pool), 'candidate PID outside frozen pool')
    identity_rows = pd.read_parquet(source_paths()['identities'], columns=['smiles', 'official_key'])
    by_smiles = {}
    for smiles, key in identity_rows.itertuples(index=False, name=None):
        require(isinstance(smiles, str) and isinstance(key, str) and len(key) == 14,
                'identity cache contains invalid records')
        require(smiles not in by_smiles or by_smiles[smiles] == key,
                'same SMILES has conflicting official cached identities')
        by_smiles[smiles] = key
    archived_by_pid = {}
    for group in groups:
        # Deliberately never accesses group['key'] (the query answer).
        require(len(group['pids']) == len(group['candidates']), 'candidate PID/key lengths differ')
        for raw_pid, key in zip(group['pids'], group['candidates']):
            pid = int(raw_pid)
            require(isinstance(key, str) and len(key) == 14, 'invalid archived candidate identity')
            require(pid not in archived_by_pid or archived_by_pid[pid] == key,
                    'archived candidate PID has conflicting identities')
            archived_by_pid[pid] = key
    smiles_by_pid = {pid: str(pool.iloc[pid].smiles) for pid in requested}
    resolved, sources, tasks = {}, Counter(), []
    for pid in requested:
        cached, archived = by_smiles.get(smiles_by_pid[pid]), archived_by_pid.get(pid)
        require(cached is None or archived is None or cached == archived,
                'SMILES and PID caches disagree')
        if cached is not None:
            resolved[pid] = cached
            sources['official_smiles_cache'] += 1
        elif archived is not None:
            resolved[pid] = archived
            sources['archived_candidate_pid'] += 1
        else:
            tasks.append((pid, smiles_by_pid[pid]))
    print(json.dumps(dict(stage='verified', requested=len(requested), already_resolved=len(resolved),
                         exact_calls_remaining=len(tasks), workers=WORKERS)), flush=True)
    # Deterministic small plumbing check: six shortest distinct strings, ties by PID.
    # This sample tests process agreement, not representative chemistry performance.
    check_pids, check_smiles = [], set()
    for pid in sorted(requested, key=lambda p: (len(smiles_by_pid[p]), p)):
        if smiles_by_pid[pid] not in check_smiles:
            check_pids.append(pid); check_smiles.add(smiles_by_pid[pid])
        if len(check_pids) == 6:
            break
    init_worker(freeze['ranking_helper_sha256'])
    serial = dict(identify_task((pid, smiles_by_pid[pid])) for pid in check_pids)
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=init_worker,
                             initargs=(freeze['ranking_helper_sha256'],)) as executor:
        parallel = dict(executor.map(identify_task, [(pid, smiles_by_pid[pid]) for pid in check_pids], chunksize=1))
        require(serial == parallel, 'exact serial/process identity parity failed')
        for pid in check_pids:
            require(pid not in resolved or resolved[pid] == serial[pid], 'cached identity parity failed')
        print(json.dumps(dict(stage='serial_parallel_parity', checked=len(check_pids), all_equal=True)), flush=True)
        iterator = iter(tasks)
        pending = {}
        completed = 0
        # Bound outstanding submissions as well as workers; no unbounded process queue.
        for _ in range(min(32, len(tasks))):
            task = next(iterator)
            pending[executor.submit(identify_task, task)] = task[0]
        while pending:
            done, _ = wait(pending, return_when=FIRST_COMPLETED)
            for future in done:
                expected_pid = pending.pop(future)
                pid, key = future.result()
                require(pid == expected_pid and pid not in resolved, 'worker PID alignment differs')
                resolved[pid] = key
                completed += 1
                sources['computed_exact'] += 1
                if completed % 500 == 0 or completed == len(tasks):
                    print(json.dumps(dict(stage='canonicalizing', completed=completed, total=len(tasks),
                        all_resolved=len(resolved), elapsed_seconds=time.perf_counter()-started)), flush=True)
                try:
                    task = next(iterator)
                except StopIteration:
                    continue
                pending[executor.submit(identify_task, task)] = task[0]
    require(sorted(resolved) == requested, 'identity cache must cover every frozen alternative PID')
    verify(freeze, decision_freeze)
    require(sha(freeze_path) == freeze_hash and sha(decision_freeze_path) == decision_freeze_hash,
            'freeze receipt changed during evaluation')
    require(sha(__file__) == script_hash, 'parallel evaluation source changed during execution')
    receipt = dict(schema=1, complete=True, kind='exact_parallel_identity_evaluation',
        created_utc=datetime.now(timezone.utc).isoformat(), pid_count=len(requested), worker_count=WORKERS,
        maximum_outstanding_tasks=32, requested_pids_sha256=requested_hash,
        freeze_sha256=freeze_hash, decision_freeze_sha256=decision_freeze_hash,
        decisions_sha256=decision_freeze['decisions_sha256'],
        ranking_helper_sha256=freeze['ranking_helper_sha256'], input_sha256=freeze['input_sha256'],
        source_sha256=script_hash, identity_source_counts=dict(sources),
        parity=dict(pids=check_pids, serial=serial, parallel=parallel, all_equal=True,
                    rdkit_version='2026.03.3', selection='six shortest distinct SMILES; ties by PID'),
        pid_to_key={str(pid): resolved[pid] for pid in requested},
        seconds=time.perf_counter()-started,
        spectrum_columns_read=False, fresh_measurements_read=False, query_answer_used=False,
        frozen_decisions_changed=False, canonicalizer_limits_changed=False,
        source_and_input_hashes_verified_before_and_after=True)
    temporary = destination.with_name(destination.name + f'.{os.getpid()}.tmp')
    require(temporary.resolve().is_relative_to(OUTPUT.resolve()), 'atomic output escaped requested directory')
    temporary.write_text(json.dumps(receipt, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    require(not destination.exists(), 'another completed identity cache appeared; do not overwrite')
    os.replace(temporary, destination)
    print(json.dumps(dict(stage='complete', path=str(destination), pid_count=len(requested),
                         sha256=sha(destination), seconds=receipt['seconds'])), flush=True)


if __name__ == '__main__':
    main()
