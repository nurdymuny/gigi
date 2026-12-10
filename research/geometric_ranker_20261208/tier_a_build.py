"""Tier A Mac build (REGISTRATION-TIER-A-CANDIDATES.md + Amendment 1).

stage 'ext':   parse the four sources, drop structures already in the pool (source InChIKey14 pre-filter, then the
               pool's own score_key after standardize_smiles), de-duplicate across sources (lowest src wins), featurise
               exactly as the pool, and write tierA/ext/ (meta, packed fps, fragment masses and offsets).
stage 'merge': C1 (1,000 random pool molecules rebuilt from SMILES: fingerprints, fragments, props identical) and
               C2 (the rule equals the deployed mass_candidates on the v2 pool, 2,000 random masses); then the
               mass-sorted merged pool tierA/pool-A/ (same files and schema as casmi26-v2-pool, plus pid_v2), and a
               manifest with every hash.
stage 'proxy': A2 descriptive counts and the rule's candidate lists for the 250 Enveda NP queries (B0 row rule),
               tierA/np_lists_A.json, for the Windows identity check.
Data stays under ~/casmi26-data (private). Nothing here reads a hidden label or scores anything.
"""
import gzip
import hashlib
import importlib.util
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
HOME = Path.home() / "casmi26-data"
ASSETS = HOME / "workspace/cache/baseline/assets"
V2 = ASSETS / "casmi26-v2-pool"
RAW = HOME / "tierA/raw"
OUT = HOME / "tierA"
SOURCES = {  # src id, file, sha256 recorded at download (10 Dec 2026)
    4: ("LOTUS v11 frozen metadata (Zenodo 19360665, CC BY 4.0)", "lotus_260413_frozen_metadata.csv.gz",
        "09885dcfb3bc0e6d700fefcd5778e91446a1f9d5d2fbbcbf00eb5d2e83b68844"),
    5: ("PubChemLite for Exposomics 3.5.0 (Zenodo 24777699, CC BY 4.0)", "PubChemLite_exposomics_20261127.csv",
        "592b111940712fd9fe2991b84ecf818181bc4ffb0e4c4f5b71ea500023d6f935"),
    6: ("ChEBI flat_files structures.tsv.gz (EBI FTP, CC BY 4.0)", "chebi_structures.tsv.gz",
        "a6ed24073f4f1bd49bfd1886dbea13549f3278d143f73036937ed6dfedacfc1f"),
    7: ("LIPID MAPS LMSD ids/InChIKey/SMILES TSV (CC0)", "lipidmaps_ids_cc0.tsv",
        "df63796cbaf620eade21f802e094c92a83e9bec68812dca60880e8529293182e"),
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def casmi():
    sys.path.insert(0, str(ASSETS / "casmi26-v3-models/code"))
    from casmi import chem, frag
    return chem, frag


COLS = {4: ("structure_smiles", "structure_inchikey", ","), 5: ("SMILES", "InChIKey", ","),
        6: ("smiles", "standard_inchi_key", "\t"), 7: ("smiles", "inchi_key", "\t")}


def read_sources(which=(4, 5, 6, 7)):
    """Amendment 2: columns are selected BY NAME. (pandas usecols returns file order; the first build renamed
    LOTUS and LIPID MAPS columns positionally and swapped SMILES with InChIKey.)"""
    import pandas as pd
    out = []
    for s in which:
        _, fn, h = SOURCES[s]
        p = RAW / fn
        assert sha(p) == h, f"{fn} hash differs from the recorded download"
        smi, ik, sep = COLS[s]
        d = pd.read_csv(p, sep=sep, usecols=[smi, ik], dtype=str)[[smi, ik]]
        d.columns = ["smiles", "ik"]
        d = d.dropna(subset=["smiles"]).drop_duplicates("smiles")
        assert d.ik.dropna().str.match(r"^[A-Z]{14}-").mean() > 0.99, f"src {s}: InChIKey column check failed"
        assert d.smiles.str.contains(r"[A-Za-z]").all() and not d.smiles.str.match(r"^[A-Z]{14}-[A-Z]{10}-[A-Z]$").any(), \
            f"src {s}: SMILES column check failed"
        d["src"] = s
        print(f"[src {s}] {len(d):,} distinct SMILES", flush=True)
        out.append(d)
    return pd.concat(out, ignore_index=True)


def _std_key(smi):
    chem, _ = casmi()
    s = chem.standardize_smiles(smi)
    if s is None:
        return None, None
    return s, chem.score_key(s)


def _features(smi):
    chem, frag = casmi()
    bits = _features.bits
    r = chem.struct_record(smi, bits)
    if r is None:
        return None
    f = frag.fragments_for_smiles(smi).astype(np.float32)
    return r["formula"], r["mass"], r["n_heavy"], r["fp"], f


def _init_feat():
    _features.bits = np.load(V2 / "fp_bits.npy")
    casmi()


def stage_ext():
    import pandas as pd
    os.environ.setdefault("NUMBA_CACHE_DIR", str(OUT / "numba-cache"))
    pool = pd.read_parquet(V2 / "pool_meta.parquet", columns=["key"])
    pool_keys = set(pool.key)
    d = read_sources()
    d["ik14"] = d.ik.str[:14]
    pre = d.ik14.isin(pool_keys)
    print(f"pre-filter: {pre.sum():,} rows whose source InChIKey14 is already a pool key", flush=True)
    d = d[~pre].reset_index(drop=True)
    t = time.time()
    with Pool(8, initializer=casmi) as P:
        sk = P.map(_std_key, d.smiles.tolist(), chunksize=500)
    d["std"] = [a for a, _ in sk]
    d["key"] = [b for _, b in sk]
    print(f"standardise + key: {len(d):,} in {time.time() - t:.0f}s; failed {d.key.isna().sum():,}", flush=True)
    d = d.dropna(subset=["std", "key"])
    d = d[~d.key.isin(pool_keys)].sort_values(["src", "std"]).drop_duplicates("key")
    print(f"new structures after pool and cross-source de-duplication: {len(d):,}", d.src.value_counts().to_dict(),
          flush=True)
    t = time.time()
    with Pool(8, initializer=_init_feat) as P:
        feats = P.map(_features, d["std"].tolist(), chunksize=200)
    keep = [i for i, f in enumerate(feats) if f is not None]
    print(f"featurised {len(keep):,} in {time.time() - t:.0f}s; failed {len(feats) - len(keep):,}", flush=True)
    d = d.iloc[keep].reset_index(drop=True)
    feats = [feats[i] for i in keep]
    meta = pd.DataFrame(dict(key=d.key.values, smiles=d["std"].values, formula=[f[0] for f in feats],
                             mass=[f[1] for f in feats], n_heavy=[f[2] for f in feats], src=d.src.values.astype(int),
                             train_sid=-1, np_likeness=np.nan))
    (OUT / "ext").mkdir(parents=True, exist_ok=True)
    meta.to_parquet(OUT / "ext/ext_meta.parquet", index=False)
    np.save(OUT / "ext/ext_fp.npy", np.stack([f[3] for f in feats]))
    lens = np.array([len(f[4]) for f in feats])
    np.save(OUT / "ext/ext_frag_off.npy", np.r_[0, np.cumsum(lens)].astype(np.int64))
    np.save(OUT / "ext/ext_frag_mass.npy", np.concatenate([f[4] for f in feats]).astype(np.float32))
    print(json.dumps(dict(new=len(meta), by_src=meta.src.value_counts().sort_index().to_dict()), default=int))


def stage_merge():
    import pandas as pd
    os.environ.setdefault("NUMBA_CACHE_DIR", str(OUT / "numba-cache"))
    chem, frag = casmi()
    sys.path.insert(0, str(HERE))
    import tier_a_rule as R
    bits = np.load(V2 / "fp_bits.npy")
    pm = pd.read_parquet(V2 / "pool_meta.parquet")
    pfp = np.load(V2 / "pool_fp.npy", mmap_mode="r")
    pfm = np.load(V2 / "pool_frag_mass.npy", mmap_mode="r")
    pfo = np.load(V2 / "pool_frag_off.npy")
    # C1
    rng = np.random.default_rng(20261210)
    sample = rng.choice(len(pm), 1000, replace=False)
    ok = 0
    for p in sample:
        r = chem.struct_record(pm.smiles.iloc[p], bits)
        f = np.sort(frag.fragments_for_smiles(pm.smiles.iloc[p]))
        ref = np.sort(np.asarray(pfm[pfo[p]:pfo[p + 1]], np.float64))
        ok += (r is not None and np.array_equal(r["fp"], pfp[p]) and r["formula"] == pm.formula.iloc[p]
               and abs(r["mass"] - pm.mass.iloc[p]) < 1e-6 and len(f) == len(ref)
               and np.allclose(f, ref, rtol=0, atol=1e-3))
    print(f"C1: {ok}/1000 pool molecules rebuilt identically", flush=True)
    assert ok == 1000, "C1 failed"
    # C2
    sys.path.insert(0, str(Path.home() / "casmi26-data/workspace/gigi/research/casmi_submission_readiness_20261207/baseline-v1"))
    spec = importlib.util.spec_from_file_location("b0_adapter_rule", Path.home() / "casmi26-data/workspace/gigi/research/casmi_submission_readiness_20261207/baseline-v1/inference_adapter.py")
    ad = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = ad  # dataclasses need the module registered before exec
    spec.loader.exec_module(ad)
    masses = pm.mass.to_numpy(float)
    rule = R.make_rule(pm.src.to_numpy())
    obs = rng.uniform(100, 1200, size=(2000, 2))
    c2 = sum(np.array_equal(rule(masses, o), ad.mass_candidates(masses, o)) for o in obs)
    print(f"C2: rule equals the deployed mass_candidates on the v2 pool for {c2}/2000 queries", flush=True)
    assert c2 == 2000, "C2 failed"
    # merge
    em = pd.read_parquet(OUT / "ext/ext_meta.parquet")
    efp = np.load(OUT / "ext/ext_fp.npy")
    efm = np.load(OUT / "ext/ext_frag_mass.npy")
    efo = np.load(OUT / "ext/ext_frag_off.npy")
    n0 = len(pm)
    mass = np.r_[masses, em.mass.to_numpy(float)]
    is_ext = np.r_[np.zeros(n0, int), np.ones(len(em), int)]
    order = np.lexsort((np.arange(len(mass)), is_ext, mass))
    meta = pd.concat([pm.drop(columns=["pid"]).assign(pid_v2=np.arange(n0)),
                      em.assign(pid_v2=-1)[list(pm.drop(columns=["pid"]).columns) + ["pid_v2"]]],
                     ignore_index=True).iloc[order].reset_index(drop=True)
    meta["pid"] = np.arange(len(meta))
    dst = OUT / "pool-A"
    dst.mkdir(exist_ok=True)
    meta.to_parquet(dst / "pool_meta.parquet", index=False)
    fp = np.lib.format.open_memmap(dst / "pool_fp.npy", mode="w+", dtype=np.uint8, shape=(len(meta), pfp.shape[1]))
    lens = np.r_[np.diff(pfo), np.diff(efo)][order]
    off = np.r_[0, np.cumsum(lens)].astype(np.int64)
    fm = np.lib.format.open_memmap(dst / "pool_frag_mass.npy", mode="w+", dtype=np.float32, shape=(int(off[-1]),))
    for k in range(0, len(order), 50000):
        idx = order[k:k + 50000]
        a, b = idx[idx < n0], idx[idx >= n0] - n0
        pos_a, pos_b = np.flatnonzero(idx < n0) + k, np.flatnonzero(idx >= n0) + k
        fp[pos_a] = pfp[a]
        fp[pos_b] = efp[b]
        for i, p in zip(pos_a, a):
            fm[off[i]:off[i + 1]] = pfm[pfo[p]:pfo[p + 1]]
        for i, p in zip(pos_b, b):
            fm[off[i]:off[i + 1]] = efm[efo[p]:efo[p + 1]]
    fp.flush()
    fm.flush()
    np.save(dst / "pool_frag_off.npy", off)
    np.save(dst / "fp_bits.npy", bits)
    assert np.all(np.diff(meta.mass.to_numpy(float)) >= 0)
    # spot check: every v2 row is unchanged under the new pid
    chk = rng.choice(np.flatnonzero(meta.pid_v2.to_numpy() >= 0), 2000, replace=False)
    good = all(np.array_equal(fp[i], pfp[meta.pid_v2.iloc[i]]) and
               np.array_equal(fm[off[i]:off[i + 1]], pfm[pfo[meta.pid_v2.iloc[i]]:pfo[meta.pid_v2.iloc[i] + 1]])
               for i in chk)
    print(f"merge spot check (2,000 v2 rows bit-identical under new pids): {good}", flush=True)
    assert good
    man = dict(rule="tier_a_rule.py cap=150 ppm=10", n_v2=n0, n_ext=len(em), n_total=len(meta),
               by_src=meta.src.value_counts().sort_index().to_dict(),
               sources={str(k): dict(name=v[0], file=v[1], sha256=v[2]) for k, v in SOURCES.items()},
               files={f: sha(dst / f) for f in ["pool_meta.parquet", "pool_fp.npy", "pool_frag_mass.npy",
                                                 "pool_frag_off.npy", "fp_bits.npy"]},
               ext_files={f: sha(OUT / "ext" / f) for f in ["ext_meta.parquet", "ext_fp.npy", "ext_frag_mass.npy",
                                                            "ext_frag_off.npy"]},
               controls=dict(C1="1000/1000", C2="2000/2000", merge_spot_check="2000/2000"))
    (OUT / "MANIFEST-A.json").write_text(json.dumps(man, indent=1, default=int) + "\n")
    print(json.dumps(man, indent=1, default=int))


def stage_proxy():
    import pandas as pd
    sys.path.insert(0, str(HERE))
    import tier_a_rule as R
    chem, _ = casmi()
    spec = importlib.util.spec_from_file_location("casmi_ranking", HOME / "workspace/casmi/casmi/ranking.py")
    rk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rk)
    meta = pd.read_parquet(OUT / "pool-A/pool_meta.parquet", columns=["smiles", "mass", "src", "key", "pid_v2"])
    t0 = json.loads((HOME / "tier0/np_lists.json").read_text())
    rows = pd.read_parquet(HOME / "tier0/np_rows.parquet")
    ext_keys = meta[meta.src >= 4].groupby("key").src.min().to_dict()
    base12 = set(meta.key[meta.src <= 2])
    truths = {m: v["truth"] for m, v in t0.items()}
    a2 = dict(in_new_sources=sum(t in ext_keys for t in truths.values()),
              in_new_not_in_src12=sum(t in ext_keys and t not in base12 for t in truths.values()),
              in_src12=sum(t in base12 for t in truths.values()),
              by_new_source={str(s): sum(ext_keys.get(t) == s for t in truths.values()) for s in (4, 5, 6, 7)})
    mass = meta.mass.to_numpy(float)
    rule = R.make_rule(meta.src.to_numpy())
    lists = {}
    for mid, g in rows.sort_values("row_id").groupby("molecule_id"):
        sel = [r for r in g.to_dict("records") if r["row_id"] in set(t0[mid]["row_ids"])]
        obs = chem.neutral_mass([r["precursor_mz"] for r in sel], [r["adduct"] for r in sel])
        pids, ids, seen = [], [], set()
        for p in rule(mass, obs):
            i = rk.canonical_identity(meta.smiles.iloc[p])
            if i and i not in seen:
                seen.add(i); pids.append(int(p)); ids.append(i)
        t = truths[mid]
        lists[mid] = dict(pids=pids, identities=ids, truth=t, truth_pos=ids.index(t) if t in ids else None,
                          n_new=int(sum(meta.src.iloc[p] >= 4 for p in pids)), row_ids=t0[mid]["row_ids"])
    (OUT / "np_lists_A.json").write_text(json.dumps(lists) + "\n")
    n = [len(v["pids"]) for v in lists.values()]
    a2.update(lists_sha256=sha(OUT / "np_lists_A.json"), coverage=sum(v["truth_pos"] is not None for v in lists.values()),
              median_len=float(np.median(n)), max_len=int(max(n)),
              median_new=float(np.median([v["n_new"] for v in lists.values()])))
    (HERE / "tier-a-a2.json").write_text(json.dumps(a2, indent=1) + "\n")
    print(json.dumps(a2, indent=1))


def stage_supp():
    """Amendment 2: add LOTUS (4) and LIPID MAPS (7) to an ext/ built while they were mis-read. Same rules: pool-key
    pre-filter and de-duplication, standardise + score_key, cross-source de-duplication with the lowest src winning
    (a key already in ext from src 5/6 is relabelled 4 if LOTUS has it), identical featurisation."""
    import pandas as pd
    os.environ.setdefault("NUMBA_CACHE_DIR", str(OUT / "numba-cache"))
    pool_keys = set(pd.read_parquet(V2 / "pool_meta.parquet", columns=["key"]).key)
    em = pd.read_parquet(OUT / "ext/ext_meta.parquet")
    assert set(em.src.unique()) <= {5, 6}, "supp expects an ext/ without src 4 and 7"
    d = read_sources((4, 7))
    d = d[~d.ik.str[:14].isin(pool_keys)].reset_index(drop=True)
    with Pool(8, initializer=casmi) as P:
        sk = P.map(_std_key, d.smiles.tolist(), chunksize=200)
    d["std"] = [a for a, _ in sk]
    d["key"] = [b for _, b in sk]
    print(f"supp standardise + key: {len(d):,}; failed {d.key.isna().sum():,}", flush=True)
    d = d.dropna(subset=["std", "key"])
    d = d[~d.key.isin(pool_keys)].sort_values(["src", "std"]).drop_duplicates("key")
    ext_src = dict(zip(em.key, em.src))
    relabel = d[(d.src == 4) & d.key.isin(ext_src)].key
    em.loc[em.key.isin(set(relabel)), "src"] = 4
    new = d[~d.key.isin(ext_src)].reset_index(drop=True)
    print(f"supp: relabel {len(relabel):,} ext rows to src 4; new {len(new):,}", new.src.value_counts().to_dict(), flush=True)
    with Pool(8, initializer=_init_feat) as P:
        feats = P.map(_features, new["std"].tolist(), chunksize=100)
    keep = [i for i, f in enumerate(feats) if f is not None]
    new = new.iloc[keep].reset_index(drop=True)
    feats = [feats[i] for i in keep]
    add = pd.DataFrame(dict(key=new.key.values, smiles=new["std"].values, formula=[f[0] for f in feats],
                            mass=[f[1] for f in feats], n_heavy=[f[2] for f in feats], src=new.src.values.astype(int),
                            train_sid=-1, np_likeness=np.nan))
    efp = np.load(OUT / "ext/ext_fp.npy"); efm = np.load(OUT / "ext/ext_frag_mass.npy"); efo = np.load(OUT / "ext/ext_frag_off.npy")
    lens = np.array([len(f[4]) for f in feats])
    meta = pd.concat([em, add], ignore_index=True)
    meta.to_parquet(OUT / "ext/ext_meta.parquet", index=False)
    np.save(OUT / "ext/ext_fp.npy", np.concatenate([efp, np.stack([f[3] for f in feats])]) if feats else efp)
    np.save(OUT / "ext/ext_frag_off.npy", np.r_[efo, efo[-1] + np.cumsum(lens)].astype(np.int64))
    np.save(OUT / "ext/ext_frag_mass.npy", np.concatenate([efm] + [f[4].astype(np.float32) for f in feats]))
    print(json.dumps(dict(ext_total=len(meta), by_src=meta.src.value_counts().sort_index().to_dict()), default=int))


if __name__ == "__main__":
    {"ext": stage_ext, "supp": stage_supp, "merge": stage_merge, "proxy": stage_proxy}[sys.argv[1]]()
