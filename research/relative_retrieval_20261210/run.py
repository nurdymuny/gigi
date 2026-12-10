"""Three explicit stages: encode measured rows, freeze blind retrieval, evaluate.

Private paths come from an external config. No training-table reader exists here.
"""
import argparse
from collections import Counter, defaultdict
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

import core as C

HERE = Path(__file__).resolve().parent
PINS = dict(
    manifest='e4f4624f3938ccd254bccab2f476f3fc136e2e942996097ac0392603074a0035',
    adapter='93bc2b34946d5fb2865d09bfd76dca6c4224508914d0be41c58438dd3e041acd',
    runtime='10e270746d61e39f90a5c02ac4c44a6e40aff9fa46a56da680673ac6b30d349a',
    rows='01a352f64dbfad1ae2d5bfe7e3c45b332cf2c82f41d23b1dcb43ca88c012874e',
    split='dd62549f81b9540890e0da17a06d0dcd216a2781b2c31687bd333445fe57d45e',
    labels='d6bbb34ce974f23d14523572e7dfa226c1809ce91f3159b92b8d35b6e38b5d10',
    lattice='25a5b0224a82d6ce388b8c86036e75ce76e871ebe5c9aedee9fe7e362bf92b27')


def protect_files(allow_tier0_labels=False):
    def audit(event, args):
        if event != 'open' or not args or not isinstance(args[0], (str, bytes, os.PathLike)):
            return
        path = os.fsdecode(args[0]).replace('\\', '/').lower()
        name = path.rsplit('/', 1)[-1]
        forbidden = name == 'train.parquet' or any(x in name for x in ('holdout', 'reservation', 'sealed'))
        forbidden |= name == 'np_lists.json' and not allow_tier0_labels
        if forbidden:
            raise PermissionError('prohibited query-label/holdout access: '+name)
    sys.addaudithook(audit)


def context(config, out):
    b = Path(config['baseline_package'])
    C.verify(b/'inference_adapter.py', PINS['adapter']); C.verify(b/'runtime_assets.py', PINS['runtime'])
    sys.path.insert(0, str(b))
    A = importlib.import_module('inference_adapter')
    R = importlib.import_module('runtime_assets')
    manifest = R.load_manifest(b/'asset-manifest.json', PINS['manifest'])
    paths = R.verify_assets(manifest, {k: Path(v) for k, v in config['roots'].items()})
    helpers = A.Helpers(*R.import_helpers(paths, out/'verified-code'))
    split_path = Path(config['roots']['folds'])/'split.parquet'
    C.verify(split_path, PINS['split'])
    split = pd.read_parquet(split_path, columns=['fold', 'inchikey14'])
    excluded = set(split.loc[split.fold == 'np', 'inchikey14'])
    C.require(len(excluded) == 265, 'NP exclusion set differs')
    pool = pd.read_parquet(paths['pool_meta'], columns=['src', 'key', 'formula', 'smiles', 'mass'])
    lib = C.library_ids(pool.src, pool.key, excluded)
    C.require(len(lib) == 248439 and not set(pool.key.iloc[lib]) & excluded, 'library differs')
    C.require(np.isfinite(pool.mass).all() and (np.diff(pool.mass) >= 0).all(), 'pool mass ordering')
    fp = np.load(paths['pool_fp'], mmap_mode='r', allow_pickle=False)
    bits = np.load(paths['pool_bits'], allow_pickle=False)
    C.require(fp.shape[0] == len(pool) and len(bits) == 10226, 'fingerprint alignment')
    return A, helpers, manifest, paths, pool, lib, fp, bits


def measured_plan(config, A, helpers):
    rows_path = Path(config['tier0_package'])/'np_rows.parquet'
    C.verify(rows_path, PINS['rows'])
    frame = pd.read_parquet(rows_path)
    C.require(set(frame.columns) == set(A.MEASURED_COLUMNS) | {'row_id'}, 'query boundary: extra input columns')
    C.require(set(frame.molecule_id) == {f'np-{i:03}' for i in range(250)}, 'query population differs')
    return A.prepare_views(frame, helpers)


def plan_metadata(plan, helpers):
    groups, owners = [], []
    for g in plan.groups:
        masses, skipped = C.neutral_masses(g.rows, helpers.chem.ADDUCTS)
        groups.append(dict(opaque_id=g.molecule_id, start=g.start, singles=g.singles, merges=g.merges,
                           row_ids=[r['row_id'] for r in g.rows], neutral_masses=masses.tolist(), skipped=skipped))
        owners.extend([g.molecule_id]*(g.singles+g.merges))
    return groups, owners


def encode(config, out):
    C.require(not (out/'encoder.json').exists() and not (out/'views.npz').exists(), 'encoder output already exists')
    started = time.perf_counter()
    A, helpers, manifest, paths, _, _, _, _ = context(config, out)
    plan = measured_plan(config, A, helpers)
    groups, owners = plan_metadata(plan, helpers)
    print(json.dumps(dict(stage='encoder_start', views=len(plan.items), queries=len(groups), device=config['device'])), flush=True)
    encoder = A.FPNetEncoder(paths['checkpoint'], manifest['assets']['checkpoint']['sha256'], helpers,
                            device=config['device'], batch_size=manifest['encoder']['batch_size'])
    z, e = encoder.infer(plan.items)
    C.validate_views(groups, owners, z, e)
    np.savez_compressed(out/'views.npz', logits=z, elements=e, owners=np.array(owners))
    C.write_json(out/'plan.json', groups)
    import torch
    import rdkit
    C.write_json(out/'encoder.json', dict(files={n: C.sha(out/n) for n in ('views.npz', 'plan.json')},
        rows_sha256=PINS['rows'], asset_manifest_sha256=PINS['manifest'], adapter_sha256=PINS['adapter'],
        checkpoint_sha256=manifest['assets']['checkpoint']['sha256'], split_sha256=PINS['split'],
        no_fitting=True, device=config['device'], dtype=str(encoder.dtype), views=len(z), queries=len(groups),
        seconds=time.perf_counter()-started, torch_version=torch.__version__, numpy_version=np.__version__,
        rdkit_version=rdkit.__version__, python=sys.version, code_sha256={p.name: C.sha(p) for p in (HERE/'core.py', HERE/'run.py')}))
    print(json.dumps(dict(stage='encoder_complete', seconds=time.perf_counter()-started)), flush=True)


def transformations():
    C.verify(HERE.parent/'geometric_ranker_20261208/lattice_e2i.py', PINS['lattice'])
    sys.path.insert(0, str(HERE.parent/'geometric_ranker_20261208'))
    import lattice_e2i as L
    d = L.deltas({k: L.vec(v) for k, v in L.T.items()}, 2)
    shifts = np.unique(np.array(list(d), float) @ np.array([L.MASS[e] for e in L.ELEM]))
    return L, d, shifts


def retrieve(config, out):
    C.require(not (out/'FREEZE.json').exists() and not (out/'retrieval.json').exists(), 'retrieval output already exists')
    started = time.perf_counter()
    A, helpers, manifest, paths, pool, lib, fp, bits = context(config, out)
    receipt = json.loads((out/'encoder.json').read_text())
    C.require(receipt['rows_sha256'] == PINS['rows'] and receipt['asset_manifest_sha256'] == PINS['manifest']
              and receipt['adapter_sha256'] == PINS['adapter'] and receipt['no_fitting'] is True, 'encoder provenance differs')
    for n, h in receipt['files'].items():
        C.verify(out/n, h)
    groups = json.loads((out/'plan.json').read_text())
    expected, owners = plan_metadata(measured_plan(config, A, helpers), helpers)
    C.require(groups == expected, 'view binding: measured plan differs')
    with np.load(out/'views.npz', allow_pickle=False) as zfile:
        z, e, cached_owners = zfile['logits'], zfile['elements'], zfile['owners'].tolist()
    C.validate_views(groups, cached_owners, z, e)
    C.require(cached_owners == owners, 'view binding: owners differ from measured plan')
    single, merged = [], []
    for g in groups:
        s, n, m = g['start'], g['singles'], g['merges']
        single.append(z[s:s+n].astype(float).mean(0)); merged.append(z[s+n:s+n+m].astype(float).mean(0))
    _, _, shifts = transformations()
    result, sizes = [], []
    masses = pool.mass.to_numpy(float)[lib]
    for qi, g in enumerate(groups):
        local, errors = C.mass_pool(masses, g['neutral_masses'], shifts)
        pids = lib[local]
        f = np.unpackbits(np.asarray(fp[pids]), axis=1)[:, :len(bits)].astype(float)
        q = dict(opaque_id=g['opaque_id'], neutral_masses=g['neutral_masses'], fingerprint_logits=merged[qi])
        ranked = C.rank_methods(pids, f, errors, q, single[qi], merged[(qi+1) % len(groups)], qi)
        result.append(dict(opaque_id=g['opaque_id'], pool=pids.tolist(), ranks=ranked,
                           mass_hypotheses=len(g['neutral_masses']), skipped=g['skipped']))
        sizes.append(len(pids))
        if (qi+1) % 25 == 0:
            print(json.dumps(dict(stage='retrieval', completed=qi+1, total=len(groups), seconds=time.perf_counter()-started)), flush=True)
    C.write_json(out/'retrieval.json', result)
    C.write_json(out/'retrieval-receipt.json', dict(queries=len(result), library_rows=len(lib),
        duplicate_library_keys=int(len(lib)-pool.key.iloc[lib].nunique()), shifts=len(shifts),
        empty_pools=sum(x == 0 for x in sizes), pool_min=min(sizes), pool_median=float(np.median(sizes)), pool_max=max(sizes),
        seconds=time.perf_counter()-started, no_fitting=True, labels_read=False,
        pinned_inputs=PINS, encoder_seconds=receipt['seconds']))
    files = ['views.npz', 'plan.json', 'encoder.json', 'retrieval.json', 'retrieval-receipt.json']
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=HERE, text=True).strip()
    C.write_json(out/'FREEZE.json', dict(evaluated=False, commit=commit, files={n: C.sha(out/n) for n in files},
        source_sha256={p.name: C.sha(p) for p in (HERE/'core.py', HERE/'run.py')},
        registration_sha256=C.sha(HERE.parents[1]/'docs/research/geometric-ranker-20261208/REGISTRATION-RELATIVE-RETRIEVAL.md')))
    print(json.dumps(dict(stage='frozen', freeze_sha256=C.sha(out/'FREEZE.json'), **json.loads((out/'retrieval-receipt.json').read_text()))), flush=True)


def intervals(values, sample_indices, alpha=.05):
    a = np.asarray(values, float)
    means = a[sample_indices].mean(axis=1)
    return dict(mean=float(a.mean()), ci=[float(x) for x in np.quantile(means, [alpha/2, 1-alpha/2])])


def evaluate(config, out):
    C.require(not (out/'results.json').exists(), 'evaluation output already exists')
    started = time.perf_counter()
    freeze = C.verify_freeze(out)
    for p in (HERE/'core.py', HERE/'run.py'):
        C.verify(p, freeze['source_sha256'][p.name])
    _, helpers, _, _, pool, lib, fp, bits = context(config, out)
    labels_path = Path(config['tier0_package'])/'np_lists.json'
    C.verify(labels_path, PINS['labels'])
    labels = json.loads(labels_path.read_text())
    ranked = json.loads((out/'retrieval.json').read_text())
    C.require([r['opaque_id'] for r in ranked] == sorted(labels), 'evaluation query alignment differs')
    L, delta, _ = transformations()
    formula_map = {}
    for f in pool.formula.iloc[lib].unique():
        parsed = helpers.chem.parse_formula(f)
        formula_map[f] = L.vec(parsed) if parsed and set(parsed) <= set(L.ELEM) else None
    by_formula = defaultdict(list)
    for pid in lib:
        v = formula_map[pool.formula.iloc[pid]]
        if v is not None:
            by_formula[v].append(int(pid))
    relevant_sets, valid = [], 0
    for r in ranked:
        label = labels[r['opaque_id']]
        C.require(label['truth_pos'] is not None, 'truth missing from verified Tier 0 list')
        pid = label['pids'][label['truth_pos']]
        smiles = pool.smiles.iloc[pid]
        C.require(helpers.canonicalize(smiles) == label['truth'], 'truth identity differs')
        props, raw = helpers.chem.mol_props(smiles), helpers.chem.raw_fingerprint(smiles)
        form = helpers.chem.parse_formula(props[0]) if props else None
        relevant = set()
        if raw is not None and form and set(form) <= set(L.ELEM):
            valid += 1
            qvec, qb = np.array(L.vec(form)), raw[bits].astype(bool)
            pids = sorted({p for d in delta for p in by_formula.get(tuple(qvec-np.array(d)), [])})
            # Full formula-feasible oracle set, independent of the measured pool.
            f = np.unpackbits(np.asarray(fp[pids]), axis=1)[:, :len(bits)].astype(bool)
            intersection = (f & qb).sum(axis=1)
            tanimoto = intersection/np.maximum(1, f.sum(axis=1)+qb.sum()-intersection)
            relevant = set(np.asarray(pids, int)[tanimoto >= .7].tolist())
        relevant_sets.append(relevant)
    oracle_count = sum(bool(r) for r in relevant_sets)
    oracle = dict(usable=valid, feasible=oracle_count, expected_usable=235, expected_feasible=85)
    C.write_json(out/'oracle-replay.json', oracle)
    C.require(valid == 235 and oracle_count == 85, 'oracle replay differs; stop without verdict, do not change thresholds')
    ks, names = [1, 5, 25, 100], ['predicted', 'soft_tanimoto', 'mass_only', 'random', 'random_exact', 'mismatched']
    hits = {name: {k: [] for k in ks} for name in names}
    recall = {name: {k: [] for k in ks} for name in names if name != 'random_exact'}
    pool_hits = []
    library_set = set(lib.tolist())
    for r, relevant in zip(ranked, relevant_sets):
        C.require(set(r['pool']) <= library_set, 'pool includes excluded library rows')
        for ranking in r['ranks'].values():
            C.validate_ranking(r['pool'], ranking, 100)
        available = relevant & set(r['pool']); pool_hits.append(bool(available))
        for k in ks:
            for name in names:
                rankings = [r['ranks']['random_'+str(j)] for j in range(32)] if name == 'random' else [r['ranks'][name]] if name != 'random_exact' else []
                h = (C.random_hit_probability(len(r['pool']), len(available), k) if name == 'random_exact'
                     else float(np.mean([C.hit(x, relevant, k) for x in rankings])))
                hits[name][k].append(h)
                if relevant and name != 'random_exact':
                    recall[name][k].append(float(np.mean([len(set(x[:k]) & relevant)/len(relevant) for x in rankings])))
    rng = np.random.default_rng(20261210)
    indices = rng.integers(0, 250, (10000, 250))
    feasible_mask = np.array([bool(r) for r in relevant_sets])
    summaries = {}
    for name in names:
        summaries[name] = {str(k): dict(**intervals(hits[name][k], indices),
            expected_hit_queries=float(np.sum(hits[name][k])),
            hit_rate_oracle_feasible=float(np.mean(np.asarray(hits[name][k])[feasible_mask])),
            mean_parent_recall_feasible=float(np.mean(recall[name][k])) if name != 'random_exact' else None) for k in ks}
    contrasts = {name: intervals(np.array(hits['predicted'][25])-hits[name][25], indices,
                                .025 if name in ('mass_only', 'random') else .05)
                 for name in ('mass_only', 'random', 'soft_tanimoto', 'mismatched')}
    result = dict(oracle=oracle, methods=summaries, predicted_minus_at_25=contrasts,
                  gate_pass=all(contrasts[n]['ci'][0] > 0 for n in ('mass_only', 'random')),
                  pool_queries_with_relative=sum(pool_hits), pool_recall_feasible=sum(pool_hits)/85,
                  retrieval=json.loads((out/'retrieval-receipt.json').read_text()), freeze_sha256=C.sha(out/'FREEZE.json'),
                  evaluation_seconds=time.perf_counter()-started, no_fitting=True, holdout_opened=False,
                  no_kaggle_action=True, interpretation='Parent retrieval only; not chemical reachability or molecule-ranking MRR')
    C.write_json(out/'evaluation-private.json', dict(relevant=[sorted(x) for x in relevant_sets], hits=hits))
    C.write_json(out/'results.json', result)
    print(json.dumps(result, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['encode', 'retrieve', 'evaluate'])
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    a = parser.parse_args()
    protect_files(a.stage == 'evaluate')
    config = json.loads(a.config.read_text())
    a.out.mkdir(parents=True, exist_ok=True)
    with threadpool_limits(limits=4):
        {'encode': encode, 'retrieve': retrieve, 'evaluate': evaluate}[a.stage](config, a.out)


if __name__ == '__main__':
    main()
