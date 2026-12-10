"""Registered Circle D0. Read cached DEVELOPMENT headers only; never raw spectra/holdout.

python run_circle.py --workspace RESTORED --nested EXISTING_NESTED_RUN --out NEW_DIR --workers 4
Private per-query output stays outside git. No fitting, encoder or GIGI HTTP call.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
import gzip
import hashlib
import importlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import types

os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')
import numpy as np
import pandas as pd
import scipy

import circle as C

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'geometric_ranker_20261208'
REG = HERE.parents[1]/'docs/research/geometric-ranker-20261208/REGISTRATION-CIRCLE-D0.md'
NAMES = ['line', 'circle', 'mass_circle', 'coverage', 'scramble_0', 'scramble_1', 'scramble_2']
GROUP = 'cache/bits-v1/development/groups.json'
FOLD = 'casmi/evidence/ranking-development-v2/fold-0.json'
F3 = 'gigi/research/fragment_f3_20261207/cache/full/queries'
POOL = 'cache/baseline/assets/casmi26-v2-pool'
UP = 'cache/baseline/assets/casmi26-v3-models/code/casmi'
PINS = {
    GROUP: '26323348786ad683c088da000fb18f8cfc08bc6526a382092d7b87d4fb274022',
    FOLD: '8290b01d1d8663eaa00a1613c60b5d13141a339e652ffea04a2a9c8521546532',
    'casmi/evidence/bit-holdout/reservation.csv': 'a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d',
    'casmi/evidence/fold-holdout/cohort.csv': '55611c5a55f7c02e7019620c9ae0649565ed9cf1b61df7924d389bb19f91bab9',
    POOL+'/pool_frag_mass.npy': '9afbdc02856b287e06e6c9f61a9f0032b2dd53b20557942c1d00542d9c490ffc',
    POOL+'/pool_frag_off.npy': '354015a6eab8b6762f9124384e959d606e961c35b999d1b088153d69538765e7',
    UP+'/chem.py': '99474f23d8a67040b0c0f8c70e73592a6f7f656f50103e350ca473451e2169f1',
    UP+'/frag.py': '809f5582494cee4cf6dcace4b04699b8427e81022b78d42162cc0239a57773de',
    'casmi/casmi/fragment_graph.py': '76cdf63f44fe357013e09a658b56a485d9f7b05c09737212c0bb2e3d2cce388b',
    'casmi/casmi/fragment_score.py': '2c04a7c19d271a066694d52194b3cd19895e7d0068532184708e652a25c227d8',
}


def sha(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def dump(p, obj):
    Path(p).write_text(json.dumps(obj, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def header(ws, qi):
    with gzip.open(ws/F3/f'{qi:04d}.jsonl.gz', 'rt', encoding='utf-8') as f:
        return json.loads(next(f))


def imports(ws):
    for name, path in [('circle_upstream', ws/UP), ('circle_workbench', ws/'casmi/casmi')]:
        pkg = types.ModuleType(name); pkg.__path__ = [str(path)]; sys.modules[name] = pkg
    return (importlib.import_module('circle_upstream.chem'), importlib.import_module('circle_upstream.frag'),
            importlib.import_module('circle_workbench.fragment_graph'))


def validate_b0(receipt, query_ids):
    C.require(sorted(receipt['prediction']) == sorted(query_ids), 'B0 prediction set differs')
    C.require(not set(receipt['training']) & set(query_ids), 'B0 training overlaps evaluation')
    C.require(len(receipt['provenance']) == 5, 'B0 requires five heads')
    for p in receipt['provenance']:
        for key in ('fit_ids', 'tuning_fit', 'tuning_validation'):
            C.require(not set(p[key]) & set(query_ids), 'B0 head leaks evaluation')


def preflight(ws, nested, out):
    hashes = {}
    for name, expected in PINS.items():
        hashes[name] = sha(ws/name)
        C.require(hashes[name] == expected, 'input hash mismatch: '+name)
    groups = json.loads((ws/GROUP).read_text())
    ids = sorted(json.loads((ws/FOLD).read_text())['outer_stage']['external_ids'])
    C.require(len(ids) == len(set(ids)) == 256, 'expected 256 distinct fixed development queries')
    sealed = set(pd.read_csv(ws/'casmi/evidence/bit-holdout/reservation.csv', usecols=['official_key']).official_key)
    opened = set(pd.read_csv(ws/'casmi/evidence/fold-holdout/cohort.csv', usecols=['official_key']).official_key)
    C.validate_membership([g['key'] for g in groups], sealed, opened)
    for qi in ids:
        C.validate_alignment(groups[qi], header(ws, qi))
        hashes[f'{F3}/{qi:04d}.jsonl.gz'] = sha(ws/F3/f'{qi:04d}.jsonl.gz')
    model = json.loads((nested/'block-0-model.json').read_text())
    validate_b0(model, ids)
    config = json.loads((nested/'configuration.json').read_text())
    C.require(config['cache_pins']['groups.json'] == PINS[GROUP] and config['fold_pins'][0] == PINS[FOLD],
              'B0 cohort provenance mismatch')
    C.require(sha(nested/'block-0-scores.npz') == model['score_sha256'], 'B0 scores hash mismatch')
    neural = {}
    with np.load(nested/'block-0-scores.npz', allow_pickle=False) as z:
        C.require(list(z['query_indices']) == ids, 'B0 query order differs')
        offset = 0
        for qi in ids:
            n = len(groups[qi]['pids']); neural[qi] = z['scores'][offset:offset+n].copy(); offset += n
        C.require(offset == len(z['scores']) and np.isfinite(z['scores']).all(), 'B0 scores shape/values differ')
    controls = json.loads((HERE/'controls.json').read_text())
    C.require(controls['pass_all'] and all(m['killed'] for m in controls['mutants']), 'controls failed')
    C.require(controls['source_sha256'] == sha(HERE/'circle.py'), 'controls ran on different geometry')
    provenance = dict(registration_sha256=sha(REG), input_hashes=hashes,
                      source_hashes={p.name: sha(p) for p in HERE.glob('*.py')},
                      b0_hashes={p: sha(nested/p) for p in ['block-0-scores.npz', 'block-0-model.json', 'configuration.json']},
                      git_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=HERE, text=True).strip(),
                      queries=ids, candidate_count=sum(len(groups[i]['pids']) for i in ids),
                      fresh_holdout_opened=False, reservation_read='identity exclusion only',
                      workspace=str(ws), nested=str(nested), no_fitting=True, no_encoder_run=True,
                      environment=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__),
                      constants=dict(CH2_MASS=C.CH2_MASS, PERIOD=C.PERIOD, null_seeds=C.NULL_SEEDS))
    dump(out/'preflight.json', provenance)
    return groups, ids, neural, provenance


def init_worker(ws):
    global CHEM, FRAG, FG, MASS, OFF, WS
    WS = Path(ws)
    CHEM, FRAG, FG = imports(WS)
    MASS = np.load(WS/POOL/'pool_frag_mass.npy', mmap_mode='r', allow_pickle=False)
    OFF = np.load(WS/POOL/'pool_frag_off.npy', mmap_mode='r', allow_pickle=False)


def measure_signature(x):
    values, count = np.unique(x, return_counts=True)
    return hashlib.sha256(values.astype('<f8').tobytes() + (count/count.sum()).astype('<f8').tobytes()).hexdigest()


@lru_cache(maxsize=128)
def candidate(pid, adduct):
    C.require(0 <= pid < len(OFF)-1, 'invalid pool id')
    neutral = np.asarray(MASS[OFF[pid]:OFF[pid+1]], float)
    C.require(np.isfinite(neutral).all() and (np.diff(neutral) >= 0).all(), 'invalid cached masses')
    ions = C.ion_masses(neutral, FRAG.ion_deltas(adduct), FRAG.H_MASS)
    angle = C.angles(ions)
    nulls = [C.scramble(ions, f'candidate:{pid}:{adduct}', seed) for seed in C.NULL_SEEDS]
    signature = measure_signature(angle) if len(angle) else 'empty'
    raw_signature = hashlib.sha256(neutral.astype('<f8').tobytes()).hexdigest()
    return neutral, ions, angle, nulls, signature, raw_signature


def prepare_spectra(h, qi, adduct_table):
    C.require(len(h['source_indices']) == len(h['strata']) == len(h['row_ids']), 'spectrum metadata misalignment')
    spec = {r['source_index']: r for r in h['spectra']}
    C.require(len(spec) == len(h['spectra']), 'duplicate source indices')
    spectra, excluded = [], Counter()
    for source, st, row in zip(h['source_indices'], h['strata'], h['row_ids']):
        ad = st[0]
        if ad not in adduct_table or adduct_table[ad][:2] != (1, 1):
            excluded['unsupported_charge_or_adduct'] += 1; continue
        s = spec[source]
        mz, intensity = np.asarray(s['mz'], float), np.asarray(s['intensity'], float)
        C.require(mz.shape == intensity.shape and np.isfinite(mz).all(), 'invalid cached spectrum')
        w = C.peak_weights(intensity)
        if w is None:
            excluded['empty_or_zero_intensity'] += 1; continue
        spectra.append(dict(mz=mz, intensity=intensity, w=w, adduct=ad, row=int(row), angle=C.angles(mz),
                            nulls=[C.scramble(mz, f'query:{qi}:{source}', seed) for seed in C.NULL_SEEDS]))
    return spectra, dict(excluded)


def score_query(task):
    qi, group, destination = task
    start = time.monotonic()
    h = header(WS, qi); C.validate_alignment(group, h)
    spectra, excluded = prepare_spectra(h, qi, CHEM.ADDUCTS)
    scores = np.full((len(group['pids']), len(NAMES)), np.nan)
    masks_checked, peak_checks, max_aggregate_error = 0, 0, 0.
    catalog_sig, circle_sig, sizes = [], [], []
    for ci, pid in enumerate(group['pids']):
        by_spectrum, signatures = [], []
        for s in spectra:
            neutral, ions, angle, nulls, csig, rsig = candidate(int(pid), s['adduct'])
            signatures.append((s['adduct'], csig))
            mask = C.coverage_mask(ions, s['mz'])
            ref = FG.match_mask(neutral, s['mz'], FRAG.ion_deltas(s['adduct']), FRAG.H_MASS)
            C.require(np.array_equal(mask, ref), f'coverage mask mismatch at query {qi}, candidate {ci}')
            masks_checked += 1; peak_checks += len(mask)
            coverage = float(s['w'][mask].sum())
            if not len(ions):
                by_spectrum.append([np.inf, np.inf, np.inf, -coverage, np.inf, np.inf, np.inf]); continue
            cw = np.ones(len(ions))
            line = C.line_w1(s['mz'], s['w'], ions, cw)
            circle = C.circle_w1(s['angle'], s['w'], angle, cw)
            scrambled = [C.circle_w1(a, s['w'], b, cw) for a, b in zip(s['nulls'], nulls)]
            by_spectrum.append([line, circle, C.joint_distance(line, circle), -coverage, *scrambled])
        if spectra:
            scores[ci] = [C.spectrum_mean(list(v)) for v in np.asarray(by_spectrum).T]
            legacy = FRAG.frag_features(neutral, [(s['mz'], s['intensity'], s['adduct']) for s in spectra])[1]
            err = abs(float(legacy) + scores[ci, 3]); max_aggregate_error = max(max_aggregate_error, err)
            C.require(err <= 1e-7, 'frozen coverage aggregate differs')
            catalog_sig.append(rsig); circle_sig.append(tuple(signatures)); sizes.append(len(neutral))
    np.savez_compressed(Path(destination)/f'{qi:04d}.npz', scores=scores, names=np.array(NAMES),
                        pids=np.asarray(group['pids']), identities=np.asarray(group['candidates']),
                        catalog_signatures=np.asarray(catalog_sig),
                        circle_signatures=np.asarray([hashlib.sha256(repr(s).encode()).hexdigest() for s in circle_sig]),
                        catalog_sizes=np.asarray(sizes))
    info = dict(qi=qi, spectra=len(spectra), cached_spectra=len(h['source_indices']), excluded=excluded,
                masks_checked=masks_checked, peak_checks=peak_checks, coverage_max_error=max_aggregate_error,
                candidate_count=len(group['pids']), catalog_duplicate_candidates=len(catalog_sig)-len(set(catalog_sig)),
                circle_duplicate_candidates=len(circle_sig)-len(set(circle_sig)), seconds=time.monotonic()-start)
    dump(Path(destination)/f'{qi:04d}.json', info)
    return info


def paired(a, b):
    diff = np.asarray(a)-np.asarray(b)
    rng = np.random.default_rng(20261210)
    boot = np.array([diff[rng.integers(len(diff), size=len(diff))].mean() for _ in range(10000)])
    return dict(delta=float(diff.mean()), ci95=np.quantile(boot, [.025, .975]).tolist(),
                lower_familywise=float(np.quantile(boot, .05/3)), improved=int((diff > 1e-14).sum()),
                worsened=int((diff < -1e-14).sum()), tied=int((np.abs(diff) <= 1e-14).sum()))


def report(groups, ids, neural, out, provenance, elapsed):
    rows, infos = [], []
    for qi in ids:
        group = groups[qi]; identities = group['candidates']
        truth = identities.index(group['key']) if group['key'] in identities else None
        with np.load(out/'queries'/f'{qi:04d}.npz', allow_pickle=False) as z:
            C.require(list(z['pids']) == group['pids'] and list(z['identities']) == identities, 'saved candidate alignment differs')
            C.require(list(z['names']) == NAMES, 'saved method order differs')
            scores = z['scores']
        available = len(scores) > 0 and not np.isnan(scores).any()
        metrics = {name: C.rank_metrics(scores[:, j] if available else None, identities, truth) for j, name in enumerate(NAMES)}
        metrics['B0'] = C.rank_metrics(-neural[qi], identities, truth, round_distance=False)
        infos.append(json.loads((out/'queries'/f'{qi:04d}.json').read_text()))
        rows.append(dict(qi=qi, available=available, truth_present=truth is not None, metrics=metrics))
    dump(out/'query-metrics.json', rows)
    def aggregate(subset):
        result = {}
        for name in NAMES+['B0']:
            m = [r['metrics'][name] for r in subset]
            au = [v['auc'] for v in m if v['auc'] is not None]
            result[name] = dict(mrr=float(np.mean([v['rr'] for v in m])),
                                expected_mrr_ties=float(np.mean([v['expected_rr'] for v in m])),
                                top1=int(sum(v['top1'] for v in m)),
                                mean_within_query_auc=float(np.mean(au)) if au else None, auc_queries=len(au),
                                queries_with_truth_ties=int(sum(v['ties_with_truth'] > 0 for v in m)))
        return result
    rr = {name: [r['metrics'][name]['rr'] for r in rows] for name in NAMES+['B0']}
    nullmean = np.mean([rr[f'scramble_{i}'] for i in range(3)], axis=0)
    comparisons = {name: paired(rr['circle'], values) for name, values in
                   [('line', rr['line']), ('coverage', rr['coverage']), ('scrambled_mean', nullmean), ('B0', rr['B0'])]}
    b0wrong = [r for r in rows if r['metrics']['B0']['rank'] != 1]
    b0right = [r for r in rows if r['metrics']['B0']['rank'] == 1]
    summary = dict(kind='circle_D0_development_diagnostic', queries=len(ids),
                   available_queries=sum(r['available'] for r in rows), truths_absent=sum(not r['truth_present'] for r in rows),
                   all_queries=aggregate(rows), common_available=aggregate([r for r in rows if r['available']]),
                   circle_minus=comparisons,
                   primary_gate_pass=all(comparisons[x]['lower_familywise'] > 0 for x in ['line', 'coverage', 'scrambled_mean']),
                   b0_top1_errors_rescued=sum(r['metrics']['circle']['top1'] for r in b0wrong),
                   b0_top1_correct_damaged=sum(not r['metrics']['circle']['top1'] for r in b0right),
                   masks_checked=sum(v['masks_checked'] for v in infos), peak_checks=sum(v['peak_checks'] for v in infos),
                   coverage_max_error=max(v['coverage_max_error'] for v in infos),
                   catalog_duplicate_candidates=sum(v['catalog_duplicate_candidates'] for v in infos),
                   exact_circle_duplicate_candidates=sum(v['circle_duplicate_candidates'] for v in infos),
                   spectra=sum(v['spectra'] for v in infos), cached_spectra=sum(v['cached_spectra'] for v in infos),
                   exclusions=dict(sum((Counter(v['excluded']) for v in infos), Counter())),
                   seconds=elapsed, fresh_holdout_opened=False, no_fitting=True, no_encoder_run=True,
                   registration_sha256=provenance['registration_sha256'], source_commit=provenance['git_commit'],
                   source_hashes=provenance['source_hashes'], input_manifest_sha256=sha(out/'preflight.json'),
                   evidence_sha256={p.name: sha(p) for p in [out/'query-metrics.json']})
    dump(out/'results.json', summary)
    dump(out/'output-hashes.json', {p.name: sha(p) for p in sorted((out/'queries').iterdir())})
    print(json.dumps(summary, indent=2), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--workspace', type=Path, required=True); p.add_argument('--nested', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True); p.add_argument('--workers', type=int, default=4)
    a = p.parse_args()
    C.require(1 <= a.workers <= 8, 'workers must be between 1 and 8')
    C.require(not a.out.exists(), 'new output directory required; no unbound resume')
    a.out.mkdir(parents=True); (a.out/'queries').mkdir()
    start = time.monotonic()
    groups, ids, neural, provenance = preflight(a.workspace, a.nested, a.out)
    print(f'Preflight passed: {len(ids)} queries, {provenance["candidate_count"]} candidates; no fitting.', flush=True)
    with ProcessPoolExecutor(max_workers=a.workers, initializer=init_worker, initargs=(str(a.workspace),)) as pool:
        futures = [pool.submit(score_query, (qi, groups[qi], str(a.out/'queries'))) for qi in ids]
        for done, f in enumerate(as_completed(futures), 1):
            info = f.result()
            status = dict(completed=done, total=len(ids), seconds=time.monotonic()-start, last_query=info['qi'])
            dump(a.out/'progress.json', status)
            if done % 16 == 0 or done == len(ids):
                print(json.dumps(status), flush=True)
    report(groups, ids, neural, a.out, provenance, time.monotonic()-start)


if __name__ == '__main__':
    main()
