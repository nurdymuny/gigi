"""Run registered nested calibration from hash-pinned development caches only.

No encoder, raw parquet, holdout, deployment, or Kaggle API is used.
"""
import os
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path
import time

import numpy as np
from scipy.special import logsumexp

import gn_nested as N
import gn_fusion as GF
import m5_submission as M

HERE = Path(__file__).resolve().parent


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def source_hashes():
    paths = [HERE/name for name in ('gn_nested.py', 'run_gn_nested.py', 'gn_fusion.py', 'm5_submission.py')]
    paths += sorted((HERE/'gn_b0_reference').glob('*.py'))
    return {str(p.relative_to(HERE)).replace('\\', '/'): N.sha(p) for p in paths}


def worker(cache, folds, destination, block):
    started = time.monotonic()
    data, x, plan = N.load_development(cache, folds)
    p = next(p for p in plan if p['block'] == block)
    pkg, provenance = N.train_block(data, x, p, lambda j: print(f'block {block}: head {j+1}/5 fitted; {time.monotonic()-started:.1f}s', flush=True))
    ids = sorted(p['calibration'] + p['evaluation'])
    rows = data.rows(ids)
    scores = N.score_ensemble(pkg, x[rows], data.baseline[rows])
    score_path = Path(destination)/f'block-{block}-scores.npz'
    np.savez_compressed(score_path, query_indices=np.asarray(ids), scores=scores)
    receipt = dict(block=block, package=pkg, provenance=provenance, score_sha256=N.sha(score_path),
                   seconds=time.monotonic()-started, training=p['training'], prediction=ids)
    dump(Path(destination)/f'block-{block}-model.json', receipt)
    return block


def rr(order, truth):
    if truth is None:
        return 0.
    rank = int(np.flatnonzero(order == truth)[0]) + 1
    return 1./rank if rank <= 25 else 0.


def bootstrap(delta):
    rng = np.random.default_rng(20261210)
    means = []
    for start in range(0, 10000, 100):
        means.extend(delta[rng.integers(0, len(delta), (100, len(delta)))].mean(axis=1).tolist())
    return np.quantile(means, [.025, .975]).tolist()


def evaluate(data, plan, neural, geometry, out):
    truths = [g['candidates'].index(g['key']) if g['key'] in g['candidates'] else None for g in data.groups]
    rows, temperatures = [], []
    for p in plan:
        N.validate_roles(p['training'], p['calibration'], p['evaluation'])
        tn = N.calibrate(neural, truths, p['calibration'], p['evaluation'], +1)
        tg = N.calibrate(geometry, truths, p['calibration'], p['evaluation'], -1) if geometry is not None else None
        temperatures.append(dict(block=p['block'], half=p['half'], N=tn, G=tg))
        for i in p['evaluation']:
            s, t, ids = neural[i], truths[i], data.groups[i]['candidates']
            base = np.lexsort((ids, -s))
            r = dict(query_index=i, block=p['block'], half=p['half'], n=len(s), rr_N=rr(base, t),
                     nll_N_T1=None, nll_N_calibrated=None)
            if t is not None:
                r.update(nll_N_T1=float(logsumexp(s)-s[t]),
                         nll_N_calibrated=float(logsumexp(s/tn['T'])-s[t]/tn['T']))
            if geometry is not None:
                d = geometry[i]
                fused, avail = GF.order(d, s, ids, tg['T'], tn['T'], N.WEIGHT)
                g_only, _ = GF.order(d, s, ids, tg['T'], tn['T'], 1.)
                r.update(rr_G_with_N_fallback=rr(g_only, t), rr_fusion=rr(fused, t), G_available=avail,
                         nll_G_T1=None, nll_G_calibrated=None, nll_fusion=None)
                if t is not None:
                    if d is not None:
                        r.update(nll_G_T1=float(logsumexp(-d)+d[t]),
                                 nll_G_calibrated=float(logsumexp(-d/tg['T'])+d[t]/tg['T']),
                                 nll_fusion=float(-GF.log_mix(d, s, tg['T'], tn['T'], N.WEIGHT)[t]))
                    else:
                        r['nll_fusion'] = r['nll_N_calibrated']
            rows.append(r)
    rows.sort(key=lambda r: r['query_index'])
    N.require([r['query_index'] for r in rows] == list(range(len(data.groups))), 'evaluation coverage differs')
    def aggregate(selected):
        keys = ['rr_N', 'nll_N_T1', 'nll_N_calibrated']
        if geometry is not None:
            keys += ['rr_G_with_N_fallback', 'rr_fusion', 'nll_G_T1', 'nll_G_calibrated', 'nll_fusion']
        return {k: dict(n=len(v), mean=float(np.mean(v)), total=float(np.sum(v)))
                for k in keys if (v := [r[k] for r in selected if r[k] is not None])}
    summary = dict(queries=len(rows), cached_encoder_reused=True, fresh_holdout_opened=False,
                   fusion_evaluated=geometry is not None, registered_w_G=N.WEIGHT,
                   pooled=aggregate(rows), temperatures=temperatures,
                   folds=[dict(block=p['block'], half=p['half'], metrics=aggregate([r for r in rows if r['block']==p['block'] and r['half']==p['half']])) for p in plan],
                   boundary_fits=sum(t[c]['boundary'] for t in temperatures for c in ('N','G') if t[c] is not None),
                   interpretation='Opened-development nested diagnostic of the five-head scoring procedure; not the old frozen heads, an untouched holdout, or a leaderboard prediction.')
    if geometry is not None:
        delta = np.array([r['rr_fusion']-r['rr_N'] for r in rows])
        summary['paired_fusion_minus_N'] = dict(mean=float(delta.mean()), fixed_prediction_ci95=bootstrap(delta),
                   improved=int((delta>0).sum()), worsened=int((delta<0).sum()), tied=int((delta==0).sum()),
                   interval_limit='Descriptive query bootstrap, conditional on fitted predictions; does not include refitting uncertainty or dependence of paired calibration halves.')
        summary['G_available'] = sum(r['G_available'] for r in rows)
    dump(out/'query-metrics.json', rows)
    dump(out/'results.json', summary)
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cache', required=True, type=Path)
    ap.add_argument('--folds', required=True, type=Path)
    ap.add_argument('--geometry-zip', type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--workers', type=int, default=2)
    args = ap.parse_args()
    N.require(1 <= args.workers <= 4, 'one to four bounded workers required')
    data, x, plan = N.load_development(args.cache, args.folds)
    geometry, geometry_receipt = (N.load_geometry_zip(args.geometry_zip, data, plan, HERE)
                                 if args.geometry_zip else (None, None))
    config = dict(schema=1, cache_pins=N.CACHE_PINS, fold_pins=N.FOLD_PINS, source_hashes=source_hashes(),
                  plan=plan, geometry_archive_sha256=N.sha(args.geometry_zip) if args.geometry_zip else None,
                  registration_sha256=N.sha(HERE.parent.parent/'docs/research/geometric-ranker-20261208/REGISTRATION-GN-NESTED.md'))
    args.out.mkdir(parents=True, exist_ok=True)
    config_path = args.out/'configuration.json'
    if config_path.exists():
        N.require(json.loads(config_path.read_text()) == config, 'resume configuration changed; use a new output directory')
    else:
        dump(config_path, config)
    if geometry_receipt:
        dump(args.out/'geometry-receipt.json', geometry_receipt)
    print(f'Verified {len(data.groups)} development queries, geometry available: {geometry_receipt["available"] if geometry_receipt else "not provided"}', flush=True)
    remaining = []
    for block in range(5):
        receipt_path = args.out/f'block-{block}-model.json'
        if receipt_path.exists():
            receipt = json.loads(receipt_path.read_text())
            N.verify_file(args.out/f'block-{block}-scores.npz', receipt['score_sha256'])
        else:
            remaining.append(block)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = [pool.submit(worker, args.cache, args.folds, args.out, k) for k in remaining]
        for job in as_completed(jobs):
            print(f'Completed block {job.result()}', flush=True)
    neural = [None]*len(data.groups)
    for block in range(5):
        with np.load(args.out/f'block-{block}-scores.npz', allow_pickle=False) as z:
            offset = 0
            for i in z['query_indices']:
                length = data.lengths[i]
                neural[i] = z['scores'][offset:offset+length].copy(); offset += length
            N.require(offset == len(z['scores']), 'cached neural score alignment differs')
    N.require(all(s is not None for s in neural), 'missing ensemble predictions')
    summary = evaluate(data, plan, neural, geometry, args.out)
    print(json.dumps({k:v for k,v in summary.items() if k not in ('temperatures','folds')}, indent=2), flush=True)


if __name__ == '__main__':
    main()
