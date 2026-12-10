"""Export E2-i's exact per-query relative sets on the machine with its source.

Evaluation artifact only. Never imported by the blind retrieval runner.
Reads only Enveda NP rows through a dataset predicate; no ranking or inference.
"""
import argparse
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
import core as C

HERE = Path(__file__).resolve().parent


def collect_np_queries(raw_path):
    # The scanner returns only NP rows; do not load then filter a full label table.
    scanner = ds.dataset(raw_path, format='parquet').scanner(
        columns=['inchikey14', 'normalized_smiles'],
        filter=ds.field('ingest_lib') == 'enveda-np-examples', use_threads=False)
    queries = {}
    for batch in scanner.to_batches():
        for row in batch.to_pylist():
            queries.setdefault(row['inchikey14'], row['normalized_smiles'])
    return queries


def main():
    sys.path.insert(0, str(HERE.parent/'geometric_ranker_20261208'))
    import lattice_e2i as L
    p = argparse.ArgumentParser()
    p.add_argument('--home', type=Path, default=Path.home()/'casmi26-data')
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    C.require(not a.out.exists(), 'new output path required')
    assets = a.home/'workspace/cache/baseline/assets'
    pool_root = assets/'casmi26-v2-pool'
    code_root = assets/'casmi26-v3-models/code'
    split_path = a.home/'workspace/cache/baseline/fold-safe/split.parquet'
    expected = {
        pool_root/'pool_meta.parquet': '82b8c40315611289b9a4004b3af18d6d3402b3cd5baa4ee5723da07b7e2f6bb0',
        pool_root/'pool_fp.npy': 'f02d91eeb4e2be5687ce678c199aa09a3acda1e821478372fc23fd1c7edf55e8',
        pool_root/'fp_bits.npy': 'c3869e86449d6fed6e79e9655f8a7d35bd55c3138ecddfc1dae5072627e78677',
        code_root/'casmi/chem.py': '99474f23d8a67040b0c0f8c70e73592a6f7f656f50103e350ca473451e2169f1',
        split_path: 'dd62549f81b9540890e0da17a06d0dcd216a2781b2c31687bd333445fe57d45e'}
    for path, digest in expected.items():
        C.verify(path, digest)
    sys.path.insert(0, str(code_root))
    from casmi import chem
    split = pd.read_parquet(split_path, filters=[('fold', '==', 'np')], columns=['inchikey14'])
    excluded = set(split.inchikey14)
    queries = collect_np_queries(a.home/'raw/train.parquet')
    C.require(len(queries) == 250 and len(excluded) == 265 and set(queries) <= excluded, 'NP query population differs')
    pool = pd.read_parquet(pool_root/'pool_meta.parquet', columns=['src', 'key', 'formula'])
    lib = C.library_ids(pool.src, pool.key, excluded)
    C.require(len(lib) == 248439, 'library differs')
    fp = np.load(pool_root/'pool_fp.npy', mmap_mode='r', allow_pickle=False)
    bits = np.load(pool_root/'fp_bits.npy', allow_pickle=False)
    by_formula = defaultdict(list)
    for pid in lib:
        parsed = chem.parse_formula(pool.formula.iloc[pid])
        if parsed and set(parsed) <= set(L.ELEM):
            by_formula[L.vec(parsed)].append(int(pid))
    delta = L.deltas({n: L.vec(v) for n, v in L.T.items()}, 2)
    output, usable = [], 0
    for i, (key, smiles) in enumerate(sorted(queries.items())):
        props, raw = chem.mol_props(smiles), chem.raw_fingerprint(smiles)
        parsed = chem.parse_formula(props[0]) if props else None
        relevant = []
        if parsed and set(parsed) <= set(L.ELEM) and raw is not None:
            usable += 1
            qv, qb = np.array(L.vec(parsed)), raw[bits].astype(bool)
            pids = sorted({pid for d in delta for pid in by_formula.get(tuple(qv-np.array(d)), [])})
            f = np.unpackbits(np.asarray(fp[pids]), axis=1)[:, :len(bits)].astype(bool)
            inter = (f & qb).sum(1)
            tanimoto = inter/np.maximum(1, f.sum(1)+qb.sum()-inter)
            relevant = np.asarray(pids, int)[tanimoto >= .7].tolist()
        output.append(dict(opaque_id=f'np-{i:03}', source_key=key, official_key=chem.score_key(smiles), relevant_pids=relevant))
    feasible = sum(bool(r['relevant_pids']) for r in output)
    C.require(usable == 235 and feasible == 85, 'original-source census differs; stop without changing thresholds')
    import rdkit
    result = dict(kind='E2-i-original-query-oracle', queries=output, usable=usable, feasible=feasible,
        tau=.7, max_steps=2, library_rows=len(lib), rdkit_version=rdkit.__version__,
        source_filter='ingest_lib == enveda-np-examples',
        source_train_sha256=C.sha(a.home/'raw/train.parquet'),
        pinned_inputs={str(path.relative_to(a.home)): digest for path, digest in expected.items()},
        exporter_sha256=C.sha(Path(__file__)), lattice_source_sha256=C.sha(Path(L.__file__)),
        no_rankings_read=True, no_fitting=True)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    C.write_json(a.out, result)
    print(dict(queries=len(output), usable=usable, feasible=feasible, sha256=C.sha(a.out)))


if __name__ == '__main__':
    main()
