"""Density test (REGISTRATION-DENSITY-NP-ENVEDA.md): within-list AUC of RDKit NP-likeness, truth vs decoys, on the
250 Tier 0 Enveda lists. Descriptive; aggregates only are written to git."""
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
HOME = Path.home() / "casmi26-data"
MODEL_SHA = "34db5b02d762e05a0243e640aee24202a5303b7ec810ced7ff929a233e082ab6"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def auc(x, t):
    others = np.delete(x, t)
    return float(np.mean((x[t] > others) + 0.5 * (x[t] == others)))


def main():
    import pandas as pd
    import sys
    from rdkit import Chem, RDConfig
    sys.path.insert(0, str(Path(RDConfig.RDContribDir) / "NP_Score"))
    import npscorer  # RDKit Contrib NP_Score (this environment does not expose it as rdkit.Contrib)
    mp = Path(npscorer.__file__).parent / "publicnp.model.gz"
    assert sha(mp) == MODEL_SHA, "NP model differs from Buoyancy D0's pinned model"
    w = npscorer.readNPModel()
    lists = json.loads((HOME / "tier0/np_lists.json").read_text())
    assert sha(HOME / "tier0/np_lists.json").startswith("d6bbb34c")
    b = np.load(HOME / "tier0/np_b0.npz")
    assert list(b["molecule_ids"]) == list(lists)
    off = b["offsets"]
    pool = pd.read_parquet(HOME / "workspace/cache/baseline/assets/casmi26-v2-pool/pool_meta.parquet", columns=["smiles"])
    cache = {}
    a_np, a_b0, above, excluded = [], [], [], 0
    for q, (mid, L) in enumerate(lists.items()):
        if len(L["pids"]) < 2:
            excluded += 1
            continue
        phi = []
        for p in L["pids"]:
            if p not in cache:
                cache[p] = float(npscorer.scoreMolWConfidence(Chem.MolFromSmiles(pool.smiles.iloc[p]), w).nplikeness)
            phi.append(cache[p])
        phi = np.array(phi)
        t = L["truth_pos"]
        a_np.append(auc(phi, t))
        a_b0.append(auc(b["b0"][off[q]:off[q + 1]], t))
        above.append(float(phi[t] > np.median(phi)))
    a_np, a_b0 = np.array(a_np), np.array(a_b0)
    rng = np.random.default_rng(20261210)
    bs = np.array([a_np[rng.integers(0, len(a_np), len(a_np))].mean() for _ in range(10000)])
    lo, hi = float(np.quantile(bs, .025)), float(np.quantile(bs, .975))
    reading = "B1 survives (needle floats)" if lo > .5 else "B1 dies" if hi <= .5 else "inconclusive"
    out = dict(queries=len(lists), scored=len(a_np), excluded_short_lists=excluded, candidates_scored=len(cache),
               np_auc_mean=float(a_np.mean()), np_auc_ci95=[lo, hi], truth_above_median=float(np.mean(above)),
               b0_auc_mean_reference=float(a_b0.mean()), development_np_auc_buoyancy_d0=0.4070,
               np_model_sha256=MODEL_SHA, npscorer_sha256=sha(npscorer.__file__),
               control_200_vs_buoyancy_d0="not run: Buoyancy D0 descriptors are on the Windows machine; npscorer.py hash differs (unverified version difference)",
               reading=reading)
    (HERE / "density-np-enveda.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
