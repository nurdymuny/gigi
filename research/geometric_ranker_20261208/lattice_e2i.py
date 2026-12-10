"""E2-i (REGISTRATION-LATTICE-E2i.md): are the 250 Enveda NP identities a few biotransformations from a similar
training-library molecule? Descriptive count with a random-transformation null. Aggregates only are written to git."""
import itertools
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
HOME = Path.home() / "casmi26-data"
ASSETS = HOME / "workspace/cache/baseline/assets"
ELEM = ["C", "H", "N", "O", "S"]
T = {"O": dict(O=1), "CH2": dict(C=1, H=2), "H2": dict(H=2), "H2O": dict(H=2, O=1), "C2H2O": dict(C=2, H=2, O=1),
     "SO3": dict(S=1, O=3), "hexose": dict(C=6, H=10, O=5), "pentose": dict(C=5, H=8, O=4),
     "deoxyhexose": dict(C=6, H=10, O=4), "glucuronide": dict(C=6, H=8, O=6), "malonyl": dict(C=3, H=2, O=3),
     "coumaroyl": dict(C=9, H=6, O=2)}
MASS = dict(C=12.0, H=1.00782503207, N=14.0030740048, O=15.99491461956, S=31.97207100)


def vec(d):
    return tuple(int(d.get(e, 0)) for e in ELEM)


def deltas(tvecs, k):
    out = {}
    names = list(tvecs)
    for steps in range(1, k + 1):
        for combo in itertools.combinations_with_replacement(range(2 * len(names)), steps):
            v = np.zeros(len(ELEM), int)
            lab = []
            for c in combo:
                s = 1 if c < len(names) else -1
                v += s * np.array(tvecs[names[c % len(names)]])
                lab.append(("+" if s > 0 else "-") + names[c % len(names)])
            if v.any():
                out.setdefault(tuple(v), "".join(sorted(lab)))
    return out


def null_sets(seed):
    rng = np.random.default_rng(seed)
    out = {}
    for name, d in T.items():
        heavy = d.get("C", 0) + d.get("N", 0) + d.get("O", 0) + d.get("S", 0)
        m0 = sum(MASS[e] * n for e, n in d.items())
        for _ in range(10000):
            cuts = np.sort(rng.integers(0, heavy + 1, 3))
            c, n, o, s = cuts[0], cuts[1] - cuts[0], cuts[2] - cuts[1], heavy - cuts[2]
            h = int(rng.integers(0, 2 * heavy + 3))
            v = dict(C=c, H=h, N=n, O=o, S=s)
            m = sum(MASS[e] * x for e, x in v.items())
            if abs(m - m0) <= 0.3 * m0 and vec(v) != vec(d):
                out[name] = vec(v)
                break
        else:
            out[name] = vec(d)
    return out


def main():
    os.environ.setdefault("NUMBA_CACHE_DIR", str(HOME / "tierA/numba-cache"))
    import pandas as pd
    import pyarrow.parquet as pq
    sys.path.insert(0, str(ASSETS / "casmi26-v3-models/code"))
    from casmi import chem
    bits = np.load(ASSETS / "casmi26-v2-pool/fp_bits.npy")
    split = pd.read_parquet(HOME / "workspace/cache/baseline/fold-safe/split.parquet")
    npkeys = set(split[split.fold == "np"].inchikey14)
    q = {}
    for b in pq.ParquetFile(HOME / "raw/train.parquet").iter_batches(batch_size=200000, columns=["ingest_lib", "inchikey14", "normalized_smiles"]):
        d = b.to_pydict()
        for lib, k, s in zip(d["ingest_lib"], d["inchikey14"], d["normalized_smiles"]):
            if lib == "enveda-np-examples" and k not in q:
                q[k] = s
    assert len(q) == 250 and set(q) <= npkeys
    pool = pd.read_parquet(ASSETS / "casmi26-v2-pool/pool_meta.parquet", columns=["key", "formula", "src"])
    lib = np.flatnonzero((pool.src.to_numpy() == 1) & ~pool.key.isin(npkeys).to_numpy())
    fp = np.load(ASSETS / "casmi26-v2-pool/pool_fp.npy", mmap_mode="r")
    by_formula = defaultdict(list)
    for i in lib:
        pf = chem.parse_formula(pool.formula.iloc[i])
        if pf and set(pf) <= set(ELEM):
            by_formula[vec(pf)].append(int(i))
    lib_bits = np.unpackbits(np.asarray(fp[lib]), axis=1)[:, :len(bits)].astype(bool)
    lib_pos = {int(p): j for j, p in enumerate(lib)}
    lib_cnt = lib_bits.sum(1)
    queries = []
    for k, s in sorted(q.items()):
        props = chem.mol_props(s)
        raw = chem.raw_fingerprint(s)
        pf = chem.parse_formula(props[0]) if props else None
        if raw is None or not pf or not set(pf) <= set(ELEM):
            queries.append(None)
            continue
        queries.append((vec(pf), raw[bits].astype(bool)))
    print(f"queries usable {sum(x is not None for x in queries)}/250; library {len(lib):,} structures, "
          f"{len(by_formula):,} formulas", flush=True)

    def tani_all(qb):
        inter = lib_bits[:, qb].sum(1) if qb.any() else np.zeros(len(lib), int)
        return inter / np.maximum(1, lib_cnt + qb.sum() - inter)

    sims = [None if x is None else tani_all(x[1]) for x in queries]

    def count(dset, tau):
        hits, tally = 0, Counter()
        for x, sim in zip(queries, sims):
            if x is None:
                continue
            best = None
            for d, lab in dset.items():
                f = tuple(np.array(x[0]) - np.array(d))
                for p in by_formula.get(f, ()):
                    if sim[lib_pos[p]] >= tau:
                        best = lab
                        break
                if best:
                    break
            if best:
                hits += 1
                tally[best] += 1
        return hits, tally

    tv = {n: vec(d) for n, d in T.items()}
    out = dict(queries=250, usable=sum(x is not None for x in queries), library=len(lib), results={})
    for tau in (0.7, 0.5):
        A = sum(1 for sim in sims if sim is not None and (sim >= tau).any())
        r = dict(A_similar_any=A)
        for k in (1, 2):
            h, tally = count(deltas(tv, k), tau)
            r[f"B{k}"] = h
            if k == 2:
                r["B2_by_first_transformation"] = dict(tally.most_common(15))
        nulls = []
        for seed in range(20261210, 20261220):
            nulls.append(count(deltas(null_sets(seed), 2), tau)[0])
        r["null_B2"] = nulls
        r["null_B2_mean"] = float(np.mean(nulls))
        r["null_B2_max"] = int(max(nulls))
        out["results"][str(tau)] = r
        print(json.dumps({tau: r}, default=int), flush=True)
    b2 = out["results"]["0.7"]["B2"]
    nmax = out["results"]["0.7"]["null_B2_max"]
    out["reading"] = ("worth building" if b2 >= 0.25 * 250 and b2 > nmax else
                      "not worth building for this set" if b2 < 0.10 * 250 or b2 <= nmax else "inconclusive")
    (HERE / "lattice-e2i.json").write_text(json.dumps(out, indent=1, default=int) + "\n")
    print("READING:", out["reading"])


if __name__ == "__main__":
    main()
