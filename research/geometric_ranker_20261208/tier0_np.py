"""Tier 0 (REGISTRATION-TIER0-NP-PROXY.md): the 250 Enveda NP examples as a hidden-like proxy. Mac side.

stage 'build': read the enveda-np-examples rows of train.parquet; apply B0's row rule (first eight per ionisation mode
in source order); build the deployed 10-ppm candidate lists with canonical de-duplication; record each truth's
official identity and pool source; write
  tier0/np_rows.parquet     the exact measured rows (B0's measured columns + row_id; molecule_id is an opaque index)
  tier0/np_lists.json       per query: molecule_id, pids, identities, truth identity, truth position, pool source
and score M5 (confirmation model) on those lists -> tier0/np_m5.npz.
stage 'eval' (after B0 scores arrive as tier0/np_b0.npz from the Windows run): coverage, MRR@25 for N, G and the
registered fusion, and the paired bootstrap. Writes tier0-np-proxy.json.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WS = Path.home() / "casmi26-data/workspace"
OUT = Path.home() / "casmi26-data/tier0"
MEASURED = ("molecule_id", "precursor_mz", "adduct", "ionization_mode", "collision_energy_ev", "ms2_mzs",
            "ms2_normalized_intensities")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def build():
    import pandas as pd
    import pyarrow.parquet as pq
    sys.path.insert(0, str(HERE))
    import m5_submission as M
    C = M.setup(WS / "cache/baseline/assets/casmi26-v2-pool", WS / "cache/baseline/assets/casmi26-v3-models/code/casmi",
                WS / "casmi/casmi", OUT / "m5-work")
    rk = C.ranking_mod()
    C.L._init()
    OUT.mkdir(parents=True, exist_ok=True)
    rows, off = [], 0
    cols = list(MEASURED[1:]) + ["inchikey14", "ingest_lib", "normalized_smiles"]
    for b in pq.ParquetFile(Path.home() / "casmi26-data/raw/train.parquet").iter_batches(batch_size=65536, columns=cols):
        d = b.to_pydict()
        for i, lib in enumerate(d["ingest_lib"]):
            if lib == "enveda-np-examples":
                rows.append({k: d[k][i] for k in cols} | {"row_id": off + i})
        off += b.num_rows
    df = pd.DataFrame(rows)
    keys = sorted(df.inchikey14.unique())
    qid = {k: f"np-{n:03d}" for n, k in enumerate(keys)}
    df["molecule_id"] = df.inchikey14.map(qid)
    truth = {qid[k]: rk.canonical_identity(g.normalized_smiles.iloc[0]) for k, g in df.groupby("inchikey14")}
    df[list(MEASURED) + ["row_id"]].to_parquet(OUT / "np_rows.parquet", index=False)
    pool = pd.read_parquet(WS / "cache/baseline/assets/casmi26-v2-pool/pool_meta.parquet", columns=["smiles", "mass", "src"])
    mass = pool.mass.to_numpy(float)
    ident = {}
    lists, records = {}, {}
    for mid, g in df.sort_values("row_id").groupby("molecule_id"):
        sel, cnt = [], {}
        for r in g.to_dict("records"):
            m = r["ionization_mode"]
            if cnt.get(m, 0) < 8:
                sel.append(r); cnt[m] = cnt.get(m, 0) + 1
        obs = C.L._C.chem.neutral_mass([r["precursor_mz"] for r in sel], [r["adduct"] for r in sel])
        pids, ids, seen = [], [], set()
        for p in rk.mass_candidates(mass, obs):
            p = int(p)
            if p not in ident:
                ident[p] = rk.canonical_identity(pool.iloc[p].smiles)
            if ident[p] and ident[p] not in seen:
                seen.add(ident[p]); pids.append(p); ids.append(ident[p])
        t = ids.index(truth[mid]) if truth[mid] in ids else None
        lists[mid] = dict(pids=pids, identities=ids, truth=truth[mid], truth_pos=t,
                          truth_src=int(pool.src.iloc[pids[t]]) if t is not None else None,
                          row_ids=[int(r["row_id"]) for r in sel])
        records[mid] = dict(pids=pids, spectra=M.spectra_for(sel))
    (OUT / "np_lists.json").write_text(json.dumps(lists) + "\n")
    res = M.score_all(records, workers=8)
    np.savez_compressed(OUT / "np_m5.npz", molecule_ids=np.array(list(lists)),
                        distances=np.concatenate([res[m][0] for m in lists]),
                        offsets=np.r_[0, np.cumsum([len(lists[m]["pids"]) for m in lists])])
    man = dict(rows=len(df), queries=len(lists), np_rows_sha256=sha(OUT / "np_rows.parquet"),
               np_lists_sha256=sha(OUT / "np_lists.json"), np_m5_sha256=sha(OUT / "np_m5.npz"),
               coverage=sum(v["truth_pos"] is not None for v in lists.values()),
               empty_lists=sum(not v["pids"] for v in lists.values()))
    (OUT / "MANIFEST.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1))


def evaluate():
    sys.path.insert(0, str(HERE))
    import gn_fusion as GF
    lists = json.loads((OUT / "np_lists.json").read_text())
    z = np.load(OUT / "np_m5.npz"); b = np.load(OUT / "np_b0.npz")
    assert list(z["molecule_ids"]) == list(lists) == list(b["molecule_ids"]), "query order differs"
    params = json.loads((HERE / "gn-fusion-params.json").read_text())
    off = z["offsets"]
    rr = {"N": [], "G": [], "fusion": []}
    meta = []
    for q, mid in enumerate(lists):
        L = lists[mid]; lo, hi = int(off[q]), int(off[q + 1])
        assert list(b["identities"][lo:hi]) == L["identities"], ("B0 list differs", mid)
        sN = b["b0"][lo:hi]; S = z["distances"][lo:hi]
        D = S[:, 1] if len(S) and np.isfinite(S[:, 1]).all() else None
        t = L["truth_pos"]
        for name, w in (("N", 0.0), ("G", 1.0), ("fusion", params["w_G"])):
            if hi == lo:
                rr[name].append(0.0); continue
            o, _ = GF.order(D, sN, L["identities"], params["T_G"], params["T_N"], w)
            pos = None if t is None else int(np.flatnonzero(o == t)[0])
            rr[name].append(0.0 if pos is None or pos >= 25 else 1.0 / (pos + 1))
        meta.append(dict(covered=t is not None, src=L["truth_src"], G_available=D is not None))
    R = {k: np.array(v) for k, v in rr.items()}
    cov = np.array([m["covered"] for m in meta])
    d = R["fusion"] - R["N"]
    rng = np.random.default_rng(20261210)
    bs = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(10000)])
    out = dict(queries=len(lists), coverage=float(cov.mean()), G_available=int(sum(m["G_available"] for m in meta)),
               mrr={k: float(v.mean()) for k, v in R.items()},
               mrr_given_covered={k: float(v[cov].mean()) for k, v in R.items()},
               by_truth_source={str(s): dict(n=int(sum(1 for m in meta if m["src"] == s)),
                                             **{k: float(np.mean([R[k][i] for i, m in enumerate(meta) if m["src"] == s]))
                                                for k in R}) for s in sorted({m["src"] for m in meta if m["src"] is not None})},
               fusion_minus_N=dict(diff=float(d.mean()), ci95=[float(np.quantile(bs, .025)), float(np.quantile(bs, .975))],
                                   improved=int((d > 0).sum()), worsened=int((d < 0).sum())),
               G_minus_N=float((R["G"] - R["N"]).mean()), params=params)
    (HERE / "tier0-np-proxy.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"build": build, "eval": evaluate}[sys.argv[1]]()
