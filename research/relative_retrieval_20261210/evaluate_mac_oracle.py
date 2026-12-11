"""Separate evaluator for the authenticated original-SMILES Mac oracle.

No encoder, retrieval, oracle reconstruction, fitting, or raw-table access.
The failed run.py evaluator and its frozen outputs remain unchanged.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
import core as C
import run as R

HERE = Path(__file__).resolve().parent
ORACLE_SHA = '87fd19f4bcdb5fc3dd312b2637596d9b4fe83786141b75ce60785d66b378501c'
FREEZE_SHA = 'b5547465a08b883a2c476018f022ba1af831dd83f0f313958488949ac8cc5176'
SOURCE_MANIFEST_SHA = '5f6201bd618311da0cd50faa6169b84d71b08ba77a035e84ba2fd229493ffdaf'
EXPORT_COMMIT = '4d428ec9'
RANK_NAMES = {'predicted', 'soft_tanimoto', 'mass_only', 'mismatched'} | {'random_'+str(i) for i in range(32)}
META = dict(kind='E2-i-original-query-oracle', usable=235, feasible=85, tau=.7, max_steps=2,
            library_rows=248439, rdkit_version='2026.03.3',
            source_filter='ingest_lib == enveda-np-examples', no_rankings_read=True, no_fitting=True)


def check_file(path, digest):
    C.verify(path, digest)


def check_output(frozen, out):
    C.require(not out.resolve().is_relative_to(frozen.resolve())
              and not frozen.resolve().is_relative_to(out.resolve()), 'separate output directory required')


def tree_hashes(path):
    return {p.relative_to(path).as_posix(): C.sha(p) for p in sorted(path.rglob('*')) if p.is_file()}


def check_unchanged(frozen, before):
    C.require(tree_hashes(frozen) == before, 'frozen directory changed')


def check_metadata(oracle, inputs, train_sha, exporter_sha, lattice_sha):
    expected = dict(META, pinned_inputs=inputs, source_train_sha256=train_sha,
                    exporter_sha256=exporter_sha, lattice_source_sha256=lattice_sha)
    C.require(all(oracle.get(k) == v for k,v in expected.items()), 'oracle provenance mismatch')


def bind_oracle(rows, labels, pool, library, excluded, canonicalize):
    ids = [f'np-{i:03}' for i in range(250)]
    C.require([q['opaque_id'] for q in rows] == ids and sorted(labels) == ids, 'oracle query alignment')
    source = [q['source_key'] for q in rows]
    C.require(len(set(source)) == 250 and source == sorted(source) and set(source) <= excluded,
              'oracle source population/order mismatch')
    C.require(len({q['official_key'] for q in rows}) == 250, 'duplicate official identity')
    relevant = []
    for q in rows:
        label = labels[q['opaque_id']]
        C.require(q['official_key'] == label['truth'], 'oracle official identity mismatch')
        pos = label['truth_pos']
        C.require(type(pos) is int and 0 <= pos < len(label['pids']), 'Tier 0 truth position')
        pid = label['pids'][pos]
        C.require(type(pid) is int and 0 <= pid < len(pool), 'Tier 0 truth PID')
        C.require(label['identities'][pos] == label['truth']
                  and canonicalize(pool.smiles.iloc[pid]) == label['truth'], 'Tier 0 catalog identity mismatch')
        pids = q['relevant_pids']
        C.require(all(type(p) is int for p in pids) and pids == sorted(set(pids))
                  and set(pids) <= library, 'oracle parent library mismatch')
        relevant.append(set(pids))
    C.require(sum(bool(x) for x in relevant) == 85, 'oracle must have 85 feasible queries')
    return relevant


def score_registered(ranked, relevant_sets, library_set):
    # Statistics are copied from the registered evaluator, with its same
    # methods, K values, RNG, denominators and interval function.
    C.require(len(ranked) == len(relevant_sets) == 250, '250-query denominator required')
    C.require(sum(bool(x) for x in relevant_sets) == 85, '85-query feasible denominator required')
    ks, names = [1, 5, 25, 100], ['predicted', 'soft_tanimoto', 'mass_only', 'random', 'random_exact', 'mismatched']
    hits = {name: {k: [] for k in ks} for name in names}
    recall = {name: {k: [] for k in ks} for name in names if name != 'random_exact'}
    pool_hits = []
    for r, relevant in zip(ranked, relevant_sets):
        C.require(set(r['pool']) <= library_set and len(set(r['pool'])) == len(r['pool']), 'pool includes excluded/duplicate library rows')
        C.require(set(r['ranks']) == RANK_NAMES, 'registered methods differ')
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
        summaries[name] = {str(k): dict(**R.intervals(hits[name][k], indices),
            expected_hit_queries=float(np.sum(hits[name][k])),
            hit_rate_oracle_feasible=float(np.mean(np.asarray(hits[name][k])[feasible_mask])),
            mean_parent_recall_feasible=float(np.mean(recall[name][k])) if name != 'random_exact' else None) for k in ks}
    contrasts = {name: R.intervals(np.array(hits['predicted'][25])-hits[name][25], indices,
                                .025 if name in ('mass_only', 'random') else .05)
                 for name in ('mass_only', 'random', 'soft_tanimoto', 'mismatched')}
    result = dict(methods=summaries, predicted_minus_at_25=contrasts,
                  gate_pass=all(contrasts[n]['ci'][0] > 0 for n in ('mass_only', 'random')),
                  pool_queries_with_relative=sum(pool_hits), pool_recall_feasible=sum(pool_hits)/85)
    return result, dict(relevant=[sorted(x) for x in relevant_sets], hits=hits)


def git_blob_sha(path):
    return hashlib.sha256(subprocess.check_output(['git','show',EXPORT_COMMIT+':'+path], cwd=HERE)).hexdigest()


def committed_adapter():
    paths = ['research/relative_retrieval_20261210/'+n for n in
             ('evaluate_mac_oracle.py','test_oracle_adapter.py','check_oracle_adapter.py')]
    paths.append('docs/research/geometric-ranker-20261208/RELATIVE-RETRIEVAL-ORACLE-ADAPTER.md')
    repo = HERE.parents[1]
    subprocess.run(['git','ls-files','--error-unmatch',*paths],cwd=repo,check=True,stdout=subprocess.DEVNULL)
    subprocess.run(['git','diff','--exit-code','HEAD','--',*paths],cwd=repo,check=True,stdout=subprocess.DEVNULL)
    return subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()


def verify_inputs(config, frozen, oracle_path, source_manifest, out):
    check_file(oracle_path, ORACLE_SHA)
    check_file(frozen/'FREEZE.json', FREEZE_SHA)
    freeze = C.verify_freeze(frozen)
    for name, digest in freeze['source_sha256'].items():
        check_file(HERE/name, digest)
    check_file(HERE.parents[1]/'docs/research/geometric-ranker-20261208/REGISTRATION-RELATIVE-RETRIEVAL.md', freeze['registration_sha256'])
    check_file(source_manifest, SOURCE_MANIFEST_SHA)
    train_sha = next(x['sha256'] for x in json.loads(source_manifest.read_text())['files'] if x['file']=='train.parquet')
    _, helpers, manifest, paths, pool, lib, _, _ = R.context(config, out)
    labels_path = Path(config['tier0_package'])/'np_lists.json'
    check_file(labels_path, R.PINS['labels'])
    check_file(Path(config['tier0_package'])/'np_rows.parquet', R.PINS['rows'])
    oracle = json.loads(oracle_path.read_text())
    inputs = {}
    for name, remote in [('pool_meta','assets/casmi26-v2-pool/pool_meta.parquet'),
                         ('pool_fp','assets/casmi26-v2-pool/pool_fp.npy'),
                         ('pool_bits','assets/casmi26-v2-pool/fp_bits.npy'),
                         ('code_chem','assets/casmi26-v3-models/code/casmi/chem.py')]:
        inputs['workspace/cache/baseline/'+remote] = manifest['assets'][name]['sha256']
    inputs['workspace/cache/baseline/fold-safe/split.parquet'] = R.PINS['split']
    check_metadata(oracle, inputs, train_sha,
                   git_blob_sha('research/relative_retrieval_20261210/export_oracle_on_mac.py'),
                   git_blob_sha('research/geometric_ranker_20261208/lattice_e2i.py'))
    labels = json.loads(labels_path.read_text())
    split = pd.read_parquet(Path(config['roots']['folds'])/'split.parquet',columns=['fold','inchikey14'])
    excluded = set(split.loc[split.fold=='np','inchikey14'])
    library = set(lib.tolist())
    relevant = bind_oracle(oracle['queries'], labels, pool, library, excluded, helpers.canonicalize)
    # Query order is checked before scores, but no hit/rank statistics are computed here.
    ranked = json.loads((frozen/'retrieval.json').read_text())
    C.require([r['opaque_id'] for r in ranked] == [q['opaque_id'] for q in oracle['queries']], 'retrieval/oracle alignment')
    receipt = dict(oracle_sha256=ORACLE_SHA, freeze_sha256=FREEZE_SHA, queries=250,
        usable=235, feasible=85, official_identity_matches=250, source_keys_in_np_fold=250,
        source_keys_differing_from_official=sum(q['source_key']!=q['official_key'] for q in oracle['queries']),
        library_rows=len(lib), pinned_inputs_verified=inputs, labels_sha256=R.PINS['labels'],
        source_train_sha256=train_sha, source_manifest_sha256=SOURCE_MANIFEST_SHA,
        source_train_verification='Matches the existing 7 December checksum receipt; raw train not reopened.',
        exporter_git_commit=EXPORT_COMMIT, exporter_sha256=oracle['exporter_sha256'],
        lattice_source_sha256=oracle['lattice_source_sha256'], source_hash_basis='Exact Git blob bytes (Mac LF); no arbitrary hash bypass.',
        no_fitting=True, holdout_opened=False, raw_training_table_opened=False,
        old_failure_receipt_sha256=C.sha(frozen/'oracle-replay.json'))
    return ranked, relevant, library, receipt


def main():
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=['verify','score'])
    for name in ('config','frozen','oracle','source-manifest','out'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    R.protect_files(True)
    check_output(a.frozen,a.out)
    C.require(not a.out.exists(), 'new evaluator output directory required')
    commit = committed_adapter() if a.stage == 'score' else None
    before = tree_hashes(a.frozen)
    a.out.mkdir(parents=True)
    started = time.perf_counter()
    with threadpool_limits(limits=4):
        ranked, relevant, library, receipt = verify_inputs(json.loads(a.config.read_text()),a.frozen,a.oracle,a.source_manifest,a.out)
        receipt['stage'] = a.stage
        receipt['adapter_commit'] = commit
        receipt['adapter_sha256'] = C.sha(Path(__file__))
        C.write_json(a.out/'verification.json',receipt)
        if a.stage == 'score':
            result, private = score_registered(ranked,relevant,library)
            check_unchanged(a.frozen,before)
            result.update(verification=receipt, retrieval=json.loads((a.frozen/'retrieval-receipt.json').read_text()),
                freeze_sha256=FREEZE_SHA, oracle=dict(usable=235,feasible=85),
                no_fitting=True, holdout_opened=False, no_kaggle_action=True,
                frozen_directory_unchanged=True, evaluation_seconds=time.perf_counter()-started,
                interpretation='Parent retrieval only; not chemical reachability or molecule-ranking MRR')
            C.write_json(a.out/'evaluation-private.json',private)
            C.write_json(a.out/'results.json',result)
            C.write_json(a.out/'receipt.json',dict(adapter_commit=commit,freeze_sha256=FREEZE_SHA,
                oracle_sha256=ORACLE_SHA,results_sha256=C.sha(a.out/'results.json'),
                evaluation_private_sha256=C.sha(a.out/'evaluation-private.json'),
                frozen_tree_sha256_before=hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),
                frozen_directory_unchanged=True,gate_pass=result['gate_pass']))
            print(json.dumps(result,indent=2))
        else:
            check_unchanged(a.frozen,before)
            print(json.dumps(receipt,indent=2))


if __name__ == '__main__':
    main()
