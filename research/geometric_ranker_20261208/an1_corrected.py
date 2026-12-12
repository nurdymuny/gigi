"""AN1 amendment 1 replay and conditional per-query deployment parity.

All data paths are explicit and private. No training, holdout, or Kaggle API.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
for _name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS'):
    os.environ[_name] = '1'
import numpy as np

HERE = Path(__file__).resolve().parent
PINS = {
    'np_rows.parquet': '01a352f64dbfad1ae2d5bfe7e3c45b332cf2c82f41d23b1dcb43ca88c012874e',
    'np_lists.json': 'd6bbb34ce974f23d14523572e7dfa226c1809ce91f3159b92b8d35b6e38b5d10',
    'np_encoder.npz': '7043bd60a24ddb352e2eb50c69115e8782a1b08731ef428e2af2af0300a7dcd8',
    'np_b0.npz': 'd1d6e651175988a29542f3ec8192c9f47c491a62136702acd0180e464616abca',
    'asset-manifest.json': 'e4f4624f3938ccd254bccab2f476f3fc136e2e942996097ac0392603074a0035',
    'baseline_heads.json': 'e9f549f50f6dacb74f6c5e4fd9d0ad53922b05ce8372dbd45d8a5b939588b8e3',
    'split.parquet': 'dd62549f81b9540890e0da17a06d0dcd216a2781b2c31687bd333445fe57d45e',
}
STATE = None
FIELDS = ('raw_base8', 'base8', 'baseline', 'scores')


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def write(path, value):
    with Path(path).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2, allow_nan=False)
        f.write('\n')


def rr(ranking, truth):
    return 1. / (ranking.index(truth) + 1) if truth in ranking[:25] else 0.


def initialize(config, paths, out):
    global STATE
    import pandas as pd
    sys.path.insert(0, config['baseline'])
    import inference_adapter as IA
    from runtime_assets import import_helpers
    from baseline_head import load_package
    from an1_core import Channel
    helpers = IA.Helpers(*import_helpers({k: Path(v) for k,v in paths.items()}, Path(out)/f'helpers-{os.getpid()}'))
    pool = pd.read_parquet(paths['pool_meta'], columns=['smiles','mass','formula','src','key'])
    fp = np.load(paths['pool_fp'], mmap_mode='r', allow_pickle=False)
    fm = np.load(paths['pool_frag_mass'], mmap_mode='r', allow_pickle=False)
    fo = np.load(paths['pool_frag_off'], mmap_mode='r', allow_pickle=False)
    bits = np.load(paths['pool_bits'], allow_pickle=False)
    np.testing.assert_array_equal(bits, np.load(paths['fold_bits'], allow_pickle=False))
    split = pd.read_parquet(Path(config['roots']['folds'])/'split.parquet')
    keys = set(split.loc[split.fold == 'np', 'inchikey14'])
    assert len(keys) == 265
    heads = load_package(Path(config['baseline'])/'baseline_heads.json', PINS['baseline_heads.json'])
    channel = Channel(pool, fp, fm, fo, bits, keys, helpers, heads, len(bits))
    assert len(channel.lib) == 248439
    assert np.all(np.diff(channel.lib_mass) >= 0)
    cache = np.load(Path(config['package'])/'np_encoder.npz', allow_pickle=False)
    STATE = dict(channel=channel, z=cache['z'], e=cache['e'], out=Path(out))


def gate_query(item):
    from an1_core import generate_arms
    index, mid, group, entry, baseline_ranking = item
    s = STATE
    ch, z, e = s['channel'], s['z'], s['e']
    pids, identities, truth = entry['pids'], entry['identities'], entry['truth']
    c0 = ch.rank_products(group, z, e, pids, [])
    assert c0['ranking'] == baseline_ranking, f'C0 per-query rank mismatch at index {index}'
    keep = [i for i, ident in enumerate(identities) if ident != truth]
    ids_i, pids_i = [identities[i] for i in keep], [pids[i] for i in keep]
    left, right = generate_arms(ch, group, z, ids_i, identities)
    result_i = ch.rank_products(group, z, e, pids_i, left[0])
    result_ii = ch.rank_products(group, z, e, pids, right[0])
    assert len(left[0]) <= 50 and len(right[0]) <= 50
    artifact = s['out']/'queries'/f'{index:03d}.npz'
    assert not artifact.exists()
    np.savez_compressed(artifact, **{k: result_ii[k] for k in FIELDS},
                        candidate_identities=np.array(result_ii['candidate_identities']),
                        product_identities=np.array(result_ii['product_identities']),
                        ranking=np.array(result_ii['ranking']))
    write(s['out']/'queries'/f'{index:03d}.json', dict(opaque_id=mid,
          products_i=left[0], products_ii=right[0], generation_skipped=left[1]))
    return dict(index=index, gen_hit=truth in result_i['product_identities'],
                c0=rr(c0['ranking'], truth), rr_i=rr(result_i['ranking'], truth),
                rr_ii=rr(result_ii['ranking'], truth), n_i=len(left[0]), n_ii=len(right[0]),
                skipped=left[1], artifact_sha256=sha(artifact))


def parity_query(item):
    from an1_kaggle import Channel as NotebookChannel
    index, mid, group, entry, _ = item
    s = STATE
    assert isinstance(s['channel'], NotebookChannel)
    result = s['channel'].rank_group(group, s['z'], s['e'], entry['pids'], entry['identities'], details=True)
    frozen = np.load(s['out'].parent/'queries'/f'{index:03d}.npz', allow_pickle=False)
    # Identity checks precede all numerical comparisons.
    for key in ('product_identities', 'candidate_identities'):
        assert result[key] == frozen[key].tolist(), f'{key} mismatch at index {index}'
    errors = {}
    for key in FIELDS:
        np.testing.assert_allclose(result[key], frozen[key], rtol=1e-10, atol=1e-10, equal_nan=False,
                                   err_msg=f'{key} mismatch at index {index}')
        errors[key] = float(np.max(np.abs(result[key]-frozen[key]))) if frozen[key].size else 0.
    assert result['ranking'] == frozen['ranking'].tolist(), f'rank mismatch at index {index}'
    return dict(index=index, identical=True, max_abs=errors)


def verify(config, out):
    import pandas as pd
    import rdkit
    sys.path.insert(0, config['baseline'])
    import inference_adapter as IA
    from runtime_assets import load_manifest, verify_assets, import_helpers
    from baseline_head import stable_order
    base, pkg = Path(config['baseline']), Path(config['package'])
    original = json.loads((HERE/'an1-notebook-build.json').read_text())
    for name in original['b0_files_identical']:
        assert sha(base/name) == original['embedded_files'][name], f'B0 source changed: {name}'
    locations = {name: pkg/name for name in ('np_rows.parquet','np_lists.json','np_encoder.npz','np_b0.npz')}
    locations.update({name: base/name for name in ('asset-manifest.json','baseline_heads.json')})
    locations['split.parquet'] = Path(config['roots']['folds'])/'split.parquet'
    for name, path in locations.items():
        assert sha(path) == PINS[name], f'input hash mismatch: {name}'
    manifest = load_manifest(locations['asset-manifest.json'], PINS['asset-manifest.json'])
    assert rdkit.__version__ == manifest['rdkit_version']
    paths = verify_assets(manifest, config['roots'])
    helpers = IA.Helpers(*import_helpers(paths, out/'verification-code'))
    frame = pd.read_parquet(locations['np_rows.parquet'])
    frame['row_id'] = frame['row_id'].astype('int64')
    plan = IA.prepare_views(frame, helpers)
    cache = np.load(locations['np_encoder.npz'], allow_pickle=False)
    entries = json.loads(locations['np_lists.json'].read_text())
    assert len(plan.groups) == len(entries) == 250
    assert cache['np_rows_sha256'].item() == PINS['np_rows.parquet']
    for field in ('molecule_id','start','singles','merges'):
        assert cache[field].tolist() == [getattr(g,field) for g in plan.groups], f'view binding: {field}'
    assert len(cache['z']) == len(cache['e']) == len(plan.items)
    assert np.isfinite(cache['z']).all() and np.isfinite(cache['e']).all()
    b0 = np.load(locations['np_b0.npz'], allow_pickle=False)
    by_b0 = {str(mid): i for i,mid in enumerate(b0['molecule_ids'])}
    by_group = {g.molecule_id:g for g in plan.groups}
    assert set(entries) == set(by_b0) == set(by_group)
    items = []
    for index,(mid,entry) in enumerate(entries.items()):
        i = by_b0[mid]
        lo,hi = int(b0['offsets'][i]),int(b0['offsets'][i+1])
        ids = b0['identities'][lo:hi].tolist()
        assert ids == entry['identities'], f'B0 identity binding at index {index}'
        assert len(ids) == len(set(ids)) == len(entry['pids'])
        ranking = [ids[k] for k in stable_order(b0['b0'][lo:hi], ids)]
        items.append((index,mid,by_group[mid],entry,ranking))
    return {k:str(v) for k,v in paths.items()}, items


def summary(results, seconds, commit):
    c0 = np.array([r['c0'] for r in results])
    ri = np.array([r['rr_i'] for r in results])
    d = np.array([r['rr_ii'] for r in results])-c0
    assert abs(c0.mean()-0.5550056171279701) < 1e-12, 'C0 aggregate mismatch'
    rng = np.random.default_rng(20261210)
    bi = np.array([ri[rng.integers(0,250,250)].mean() for _ in range(10000)])
    bd = np.array([d[rng.integers(0,250,250)].mean() for _ in range(10000)])
    hits = sum(r['gen_hit'] for r in results)
    flags = [hits/250 >= .05, ri.mean() >= .02, ri.mean() > abs(d.mean())]
    skipped = Counter()
    for r in results:
        skipped.update(r['skipped'])
    return dict(queries=250, commit=commit, C0_base_mrr=float(c0.mean()), C0_pass=True,
                C0_per_query_rank_parity=True, generation_hits=hits, generation_recall=hits/250,
                arm_i_truth_removed=dict(mrr=float(ri.mean()), ci95=np.quantile(bi,[.025,.975]).tolist(),
                                         truth_in_top25=int((ri>0).sum())),
                arm_ii_truth_present=dict(mrr=float((c0+d).mean()), diff=float(d.mean()),
                    ci95=np.quantile(bd,[.025,.975]).tolist(), improved=int((d>0).sum()), worsened=int((d<0).sum())),
                generation_skipped=dict(skipped), products_i=sum(r['n_i'] for r in results),
                products_ii=sum(r['n_ii'] for r in results),
                rule=dict(G1_recall_ge_5pct=bool(flags[0]), G2_armi_mrr_ge_0_02=bool(flags[1]),
                          G3_armi_gt_dilution=bool(flags[2]), probe=bool(all(flags))),
                seconds=seconds, device='CPU; reused GPU encoder cache', no_fitting=True, holdout_access=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('phase', choices=['gate','parity'])
    ap.add_argument('--config', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--workers', type=int, default=8)
    args = ap.parse_args()
    repo = HERE.parents[1]
    assert not args.out.resolve().is_relative_to(repo), 'private outputs must be outside repo'
    assert not subprocess.check_output(['git','status','--porcelain','--untracked-files=no'], cwd=repo).strip(), 'commit changes before scoring'
    commit = subprocess.check_output(['git','rev-parse','HEAD'], cwd=repo, text=True).strip()
    source_hashes = {n:sha(HERE/n) for n in ('an1_core.py','an1_corrected.py','an1_kaggle.py')}
    if args.phase == 'parity':
        gate = json.loads((args.out/'results.json').read_text())
        assert gate['rule']['probe'], 'gate failed: parity is not authorized'
        freeze = json.loads((args.out/'FREEZE.json').read_text())
        assert freeze['sources'] == source_hashes, 'source changed after gate'
        for name,digest in freeze['files'].items():
            assert sha(args.out/name) == digest, 'frozen output changed'
        out = args.out/'parity'
    else:
        out = args.out
    out.mkdir(parents=True, exist_ok=False)
    write(out/'STARTED.json', dict(phase=args.phase, commit=commit, sources=source_hashes, pins=PINS))
    t0 = time.perf_counter()
    config = json.loads(args.config.read_text())
    try:
        paths,items = verify(config,out)
        if args.phase == 'gate':
            (out/'queries').mkdir()
        results = []
        with ProcessPoolExecutor(max_workers=args.workers, initializer=initialize, initargs=(config,paths,str(out))) as ex:
            for result in ex.map(gate_query if args.phase == 'gate' else parity_query, items, chunksize=1):
                results.append(result)
                if len(results)%10 == 0:
                    print(json.dumps(dict(phase=args.phase, completed=len(results), total=250,
                                          seconds=time.perf_counter()-t0)), flush=True)
        if args.phase == 'gate':
            write(out/'per-query-private.json',results)
            aggregate = summary(results,time.perf_counter()-t0,commit)
        else:
            aggregate = dict(queries=250, all_identities_exact=True, all_rankings_exact=True,
                             rtol=1e-10, atol=1e-10, max_abs={k:max(r['max_abs'][k] for r in results) for k in FIELDS},
                             seconds=time.perf_counter()-t0, commit=commit)
        write(out/'results.json',aggregate)
        if args.phase == 'gate':
            files = {str(p.relative_to(out)).replace('\\','/'):sha(p)
                     for p in [out/'results.json',out/'per-query-private.json',*sorted((out/'queries').glob('*'))]}
            write(out/'FREEZE.json',dict(commit=commit,sources=source_hashes,files=files))
        print(json.dumps(aggregate,indent=2),flush=True)
    except Exception as exc:
        write(out/'FAILED.json', dict(type=type(exc).__name__, message=str(exc), seconds=time.perf_counter()-t0))
        raise


if __name__ == '__main__':
    main()
