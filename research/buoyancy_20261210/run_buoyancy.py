"""Registered development-only buoyancy diagnostic. No encoder or raw-data access."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
import numpy as np
import pandas as pd
from scipy.special import logsumexp
import scipy

import buoyancy as B

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent/'geometric_ranker_20261208'))
import gn_nested as N
REG = ROOT/'docs/research/geometric-ranker-20261208/REGISTRATION-BUOYANCY-D0.md'
GROUP = 'cache/bits-v1/development/groups.json'
POOL = 'cache/baseline/assets/casmi26-v2-pool'
PINS = {
    GROUP: N.CACHE_PINS['groups.json'],
    'casmi/evidence/bit-holdout/reservation.csv': 'a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d',
    'casmi/evidence/fold-holdout/cohort.csv': '55611c5a55f7c02e7019620c9ae0649565ed9cf1b61df7924d389bb19f91bab9',
    POOL+'/pool_meta.parquet': '82b8c40315611289b9a4004b3af18d6d3402b3cd5baa4ee5723da07b7e2f6bb0',
    POOL+'/pool_fp.npy': 'f02d91eeb4e2be5687ce678c199aa09a3acda1e821478372fc23fd1c7edf55e8',
    **{f'casmi/evidence/ranking-development-v2/fold-{i}.json': h for i, h in enumerate(N.FOLD_PINS)},
}
NP_CODE = 'ff44e9bd6beaa00ed83d222619919a6de0f81d57ad13fce57362de92a563ed6e'
NP_MODEL = '34db5b02d762e05a0243e640aee24202a5303b7ec810ced7ff929a233e082ab6'


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def preflight(a):
    from rdkit.Contrib.NP_Score import npscorer
    import rdkit
    hashes = {}
    for name, expected in PINS.items():
        hashes[name] = sha(a.workspace/name)
        B.require(hashes[name] == expected, 'input hash differs: '+name)
    npc = Path(npscorer.__file__); npm = npc.parent/'publicnp.model.gz'
    B.require(sha(npc) == NP_CODE and sha(npm) == NP_MODEL, 'NP descriptor model/source differs')
    groups = json.loads((a.workspace/GROUP).read_text())
    B.require(len(groups) == 1280, 'expected original 1280-query development cohort')
    sealed = set(pd.read_csv(a.workspace/'casmi/evidence/bit-holdout/reservation.csv', usecols=['official_key']).official_key)
    opened = set(pd.read_csv(a.workspace/'casmi/evidence/fold-holdout/cohort.csv', usecols=['official_key']).official_key)
    keys = {g['key'] for g in groups}
    B.require(len(keys) == 1280 and not keys & sealed and keys <= opened, 'development membership/holdout exclusion differs')
    meta = pd.read_parquet(a.workspace/POOL/'pool_meta.parquet', columns=['key', 'pid', 'smiles'])
    for g in groups:
        pids = np.asarray(g['pids'])
        B.check_order(g['candidates'], g['pids'], meta.iloc[pids]['key'].tolist(), meta.iloc[pids]['pid'].tolist())
    blocks = [json.loads((a.workspace/f'casmi/evidence/ranking-development-v2/fold-{i}.json').read_text())['outer_stage']['external_ids'] for i in range(5)]
    plan = N.make_plan(groups, blocks)
    config = json.loads((a.nested/'configuration.json').read_text())
    B.require(config['plan'] == plan and config['cache_pins']['groups.json'] == PINS[GROUP]
              and config['fold_pins'] == N.FOLD_PINS, 'nested reference plan differs')
    neural = {}; b0_hashes = {}
    for b in range(5):
        receipt = json.loads((a.nested/f'block-{b}-model.json').read_text())
        ids = sorted(blocks[b])
        B.require(sorted(receipt['prediction']) == ids and not set(receipt['training']) & set(ids), 'B0 block exclusion differs')
        B.require(len(receipt['provenance']) == 5, 'five B0 heads required')
        for p in receipt['provenance']:
            for role in ('fit_ids', 'tuning_fit', 'tuning_validation'):
                B.require(not set(p[role]) & set(ids), 'B0 head sees evaluation/calibration')
        score_path = a.nested/f'block-{b}-scores.npz'
        B.require(sha(score_path) == receipt['score_sha256'], 'B0 score hash differs')
        with np.load(score_path, allow_pickle=False) as z:
            B.require(list(z['query_indices']) == ids, 'B0 query order differs')
            off = 0
            for qi in ids:
                n = len(groups[qi]['pids']); neural[qi] = z['scores'][off:off+n].copy(); off += n
            B.require(off == len(z['scores']) and np.isfinite(z['scores']).all(), 'invalid B0 array')
        for name in (f'block-{b}-model.json', f'block-{b}-scores.npz'):
            b0_hashes[name] = sha(a.nested/name)
    b0_hashes['configuration.json'] = sha(a.nested/'configuration.json')
    b0_hashes['results.json'] = sha(a.nested/'results.json')
    controls = json.loads((HERE/'controls.json').read_text())
    B.require(controls['pass_all'] and all(v['killed'] for v in controls['mutants'])
              and controls['source_sha256'] == sha(HERE/'buoyancy.py'), 'controls differ or fail')
    record = dict(workspace=str(a.workspace), nested=str(a.nested), input_hashes=hashes, b0_hashes=b0_hashes,
                  source_hashes={p.name: sha(p) for p in HERE.glob('*.py')},
                  reference_source_hashes={'gn_nested.py': sha(HERE.parent/'geometric_ranker_20261208/gn_nested.py')},
                  np_code_sha256=NP_CODE, np_model_sha256=NP_MODEL, registration_sha256=sha(REG),
                  source_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=HERE, text=True).strip(),
                  query_count=len(groups), candidate_entries=sum(len(g['pids']) for g in groups), plan=plan,
                  fresh_holdout_opened=False, reservation_read='identities for exclusion only', no_encoder_run=True,
                  environment=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, rdkit=rdkit.__version__))
    dump(a.out/'preflight.json', record)
    return groups, neural, meta, plan, record


def np_init():
    global NPSCORER, NP_WEIGHTS, CHEM
    from rdkit import Chem
    from rdkit.Contrib.NP_Score import npscorer
    CHEM = Chem; NPSCORER = npscorer; NP_WEIGHTS = npscorer.readNPModel()


def describe(batch):
    out = []
    for pid, smiles in batch:
        mol = CHEM.MolFromSmiles(smiles)
        B.require(mol is not None, 'candidate cannot be parsed for descriptor')
        value = NPSCORER.scoreMolWConfidence(mol, NP_WEIGHTS)
        B.require(np.isfinite(value.nplikeness) and np.isfinite(value.confidence), 'invalid NP descriptor')
        out.append((pid, float(value.nplikeness), float(value.confidence)))
    return out


def score_init(workspace):
    global FP
    FP = np.load(Path(workspace)/POOL/'pool_fp.npy', mmap_mode='r', allow_pickle=False)


def score_query(task):
    qi, ids, pids, s, raw_phi, destination = task  # No truth label is supplied.
    if not pids:
        np.savez_compressed(Path(destination)/f'{qi:04d}.npz', original=np.empty((0, len(B.GRID))),
                            shuffled=np.empty((0, len(B.GRID))), b0=np.empty(0), phi=np.empty(0),
                            kernel=np.empty((0, 0)), permutation=np.empty(0, int),
                            identities=np.array([], dtype='U14'), pids=np.empty(0, int))
        return dict(qi=qi, max_iterations=0, max_residual=0., kernel_entries_checked=0,
                    duplicate_fingerprint_candidates=0)
    phi = np.asarray(raw_phi, float); phi = phi-phi.mean()
    packed = np.asarray(FP[pids])
    bits = np.unpackbits(packed, axis=1)
    B.require(not bits[:, 10226:].any(), 'nonzero padding in packed fingerprints')
    bits = bits[:, :10226]
    k = B.kernel(bits)
    checked = 0
    for i in range(min(8, len(bits))):
        for j in range(min(8, len(bits))):
            reference = np.count_nonzero(bits[i] & bits[j])/np.count_nonzero(bits[i] | bits[j])
            B.require(abs(k[i, j]-reference) < 1e-15, 'kernel differs from direct bit intersection/union')
            checked += 1
    seed = int.from_bytes(hashlib.sha256(f'buoyancy:20261210:{qi}'.encode()).digest()[:8], 'little')
    perm = np.random.default_rng(seed).permutation(len(pids))
    original = B.solve_many(s, phi, k)
    shuffled = B.solve_many(s, phi, k[np.ix_(perm, perm)])
    B.require(np.array_equal(original['logits'][:, 0], s), 'B0 endpoint differs')
    np.savez_compressed(Path(destination)/f'{qi:04d}.npz', original=original['logits'], shuffled=shuffled['logits'],
                        b0=s, phi=phi, kernel=k, permutation=perm, identities=np.asarray(ids), pids=np.asarray(pids))
    return dict(qi=qi, max_iterations=max(original['iterations'], shuffled['iterations']),
                max_residual=max(original['residual'], shuffled['residual']), kernel_entries_checked=checked,
                duplicate_fingerprint_candidates=len(bits)-len(np.unique(packed, axis=0)))


def metrics(logits, ids, truth):
    order = np.lexsort((ids, -np.asarray(logits)))
    result = dict(rr=0., top1=0, rank=None, nll=None)
    if truth is not None:
        rank = int(np.flatnonzero(order == truth)[0])+1
        result = dict(rr=1./rank if rank <= 25 else 0., top1=int(rank == 1), rank=rank,
                      nll=float(logsumexp(logits)-logits[truth]))
    return result, order


def paired(x, y):
    d = np.asarray(x)-np.asarray(y); rng = np.random.default_rng(20261210)
    b = np.array([d[rng.integers(len(d), size=len(d))].mean() for _ in range(10000)])
    return dict(delta=float(d.mean()), ci95=np.quantile(b, [.025, .975]).tolist(), lower_gate=float(np.quantile(b, .025)),
                improved=int((d > 1e-14).sum()), worsened=int((d < -1e-14).sum()), tied=int((np.abs(d) <= 1e-14).sum()))


def evaluate(a, groups, plan, pre, run_info, seconds):
    n = len(groups); loss = np.full((n, len(B.GRID)), np.nan); null_loss = loss.copy()
    for qi, g in enumerate(groups):
        if g['key'] not in g['candidates']:
            continue
        t = g['candidates'].index(g['key'])
        with np.load(a.out/'queries'/f'{qi:04d}.npz', allow_pickle=False) as z:
            B.check_order(g['candidates'], g['pids'], list(z['identities']), list(z['pids']))
            loss[qi] = logsumexp(z['original'], axis=0)-z['original'][t]
            null_loss[qi] = logsumexp(z['shuffled'], axis=0)-z['shuffled'][t]
    rules = dict(prior=[i for i, (b, l) in enumerate(B.GRID) if l == 0],
                 interactions=[i for i, (b, l) in enumerate(B.GRID) if b == 0],
                 full=list(range(len(B.GRID))), shuffled=list(range(len(B.GRID))))
    selections, rows = [], []
    for p in plan:
        choices = {name: B.choose(null_loss if name == 'shuffled' else loss, p['calibration'], p['evaluation'], eligible)
                   for name, eligible in rules.items()}
        selections.append(dict(block=p['block'], half=p['half'], parameters={name: B.GRID[j] for name, j in choices.items()}))
        for qi in p['evaluation']:
            g = groups[qi]; ids = np.asarray(g['candidates']); truth = list(ids).index(g['key']) if g['key'] in ids else None
            with np.load(a.out/'queries'/f'{qi:04d}.npz', allow_pickle=False) as z:
                s, phi = z['b0'], z['phi']
                bm, base_order = metrics(s, ids, truth)
                row = dict(qi=qi, metrics={'B0': bm, 'NP_only': metrics(phi, ids, truth)[0]}, diagnostics={})
                row['prior_auc'] = float(((phi < phi[truth]).sum()+.5*((phi == phi[truth]).sum()-1))/(len(phi)-1)) if truth is not None and len(phi)>1 else None
                for name, j in choices.items():
                    values = z['shuffled' if name == 'shuffled' else 'original'][:, j]
                    m, order = metrics(values, ids, truth); row['metrics'][name] = m
                    beta, lam = B.GRID[j]
                    prior_shift = beta*phi; graph_shift = values-s-prior_shift
                    if len(graph_shift):
                        graph_shift -= graph_shift.mean()  # Common score shifts cannot change ranks.
                    row['diagnostics'][name] = dict(candidate_order_changed=bool(not np.array_equal(order, base_order)),
                                                   truth_rank_changed=bool(m['rank'] != bm['rank']),
                                                   baseline_spread=float(np.std(s)) if len(s) else 0.,
                                                   prior_spread=float(np.std(prior_shift)) if len(s) else 0.,
                                                   graph_spread=float(np.std(graph_shift)) if len(s) else 0.,
                                                   graph_max_abs_centered=float(np.abs(graph_shift).max()) if len(s) else 0.)
                rows.append(row)
    rows.sort(key=lambda r: r['qi'])
    B.require([r['qi'] for r in rows] == list(range(n)), 'evaluation does not cover each query once')
    dump(a.out/'query-metrics.json', rows); dump(a.out/'selections.json', selections)
    methods = ['B0', 'NP_only', 'prior', 'interactions', 'full', 'shuffled']
    aggregate, diagnostics = {}, {}
    for name in methods:
        m = [r['metrics'][name] for r in rows]; ll = [v['nll'] for v in m if v['nll'] is not None]
        aggregate[name] = dict(mrr=float(np.mean([v['rr'] for v in m])), top1=sum(v['top1'] for v in m),
                               mean_nll=float(np.mean(ll)), nll_queries=len(ll))
        if name in rules:
            d = [r['diagnostics'][name] for r in rows]
            diagnostics[name] = {k: int(sum(v[k] for v in d)) if k.endswith('changed') else float(np.median([v[k] for v in d])) for k in d[0]}
    reference = json.loads((a.nested/'results.json').read_text())['pooled']['rr_N']['mean']
    B.require(abs(aggregate['B0']['mrr']-reference) < 1e-14, 'B0 MRR does not reproduce nested reference')
    pairs = {}
    for x, y in [('prior', 'B0'), ('interactions', 'B0'), ('full', 'prior'), ('full', 'shuffled'), ('full', 'B0')]:
        pairs[x+'_minus_'+y] = paired([r['metrics'][x]['rr'] for r in rows], [r['metrics'][y]['rr'] for r in rows])
    auc = [r['prior_auc'] for r in rows if r['prior_auc'] is not None]
    summary = dict(kind='buoyancy_D0_nested_development', queries=n, candidate_entries=pre['candidate_entries'],
                   empty_candidate_lists=sum(not g['pids'] for g in groups),
                   metrics=aggregate, comparisons=pairs, selected_parameters=selections, diagnostics=diagnostics,
                   prior_gate_pass=pairs['prior_minus_B0']['lower_gate'] > 0,
                   interaction_gate_pass=pairs['full_minus_prior']['lower_gate'] > 0 and pairs['full_minus_shuffled']['lower_gate'] > 0,
                   descriptor_auc=dict(mean=float(np.mean(auc)), queries=len(auc)),
                   max_solver_iterations=max(v['max_iterations'] for v in run_info),
                   max_solver_residual=max(v['max_residual'] for v in run_info),
                   independent_kernel_entries_checked=sum(v['kernel_entries_checked'] for v in run_info),
                   duplicate_fingerprint_candidates=sum(v['duplicate_fingerprint_candidates'] for v in run_info),
                   seconds_prepare_describe_score=seconds, source_commit=pre['source_commit'],
                   registration_sha256=pre['registration_sha256'], source_hashes=pre['source_hashes'],
                   input_manifest_sha256=sha(a.out/'preflight.json'), fresh_holdout_opened=False, no_encoder_run=True,
                   evidence_sha256={p: sha(a.out/p) for p in ['descriptors.npz', 'query-metrics.json', 'selections.json']})
    dump(a.out/'results.json', summary)
    dump(a.out/'output-hashes.json', {p.name: sha(p) for p in sorted((a.out/'queries').iterdir())})
    print(json.dumps(summary, indent=2), flush=True)


def main():
    p = argparse.ArgumentParser(); p.add_argument('--workspace', type=Path, required=True)
    p.add_argument('--nested', type=Path, required=True); p.add_argument('--out', type=Path, required=True)
    p.add_argument('--workers', type=int, default=4); a = p.parse_args()
    B.require(1 <= a.workers <= 8 and not a.out.exists(), 'bounded workers and a new output directory required')
    a.out.mkdir(parents=True); (a.out/'queries').mkdir(); start = time.monotonic()
    groups, neural, meta, plan, pre = preflight(a)
    pids = sorted({pid for g in groups for pid in g['pids']})
    print(f'Preflight passed: {len(groups)} queries; {len(pids)} distinct structures; descriptors next.', flush=True)
    tasks = [[(pid, meta.iloc[pid]['smiles']) for pid in pids[i:i+512]] for i in range(0, len(pids), 512)]
    descriptors = []
    with ProcessPoolExecutor(max_workers=a.workers, initializer=np_init) as pool:
        for i, batch in enumerate(pool.map(describe, tasks), 1):
            descriptors.extend(batch)
            if i % 20 == 0 or i == len(tasks):
                status = dict(stage='descriptors', completed=len(descriptors), total=len(pids), seconds=time.monotonic()-start)
                dump(a.out/'progress.json', status); print(json.dumps(status), flush=True)
    descriptors.sort(); table = {int(pid): float(value) for pid, value, conf in descriptors}
    np.savez_compressed(a.out/'descriptors.npz', pids=np.array([v[0] for v in descriptors]),
                        np_score=np.array([v[1] for v in descriptors]), confidence=np.array([v[2] for v in descriptors]))
    run_info = []
    with ProcessPoolExecutor(max_workers=a.workers, initializer=score_init, initargs=(str(a.workspace),)) as pool:
        jobs = [pool.submit(score_query, (qi, g['candidates'], g['pids'], neural[qi], [table[pid] for pid in g['pids']], str(a.out/'queries'))) for qi, g in enumerate(groups)]
        for i, f in enumerate(as_completed(jobs), 1):
            run_info.append(f.result())
            if i % 64 == 0 or i == len(groups):
                status = dict(stage='equilibria', completed=i, total=len(groups), seconds=time.monotonic()-start)
                dump(a.out/'progress.json', status); print(json.dumps(status), flush=True)
    dump(a.out/'solver-receipts.json', sorted(run_info, key=lambda x: x['qi']))
    evaluate(a, groups, plan, pre, run_info, time.monotonic()-start)


if __name__ == '__main__':
    main()
