"""The neutral-loss library L for the fused Gromov-Wasserstein arm, fixed before any spectrum is scored.
L = the 50 most frequent single-cut parent->child neutral losses (fragment_graph.valid_loss, shifts 0), rounded to
0.001 Da, over 2,000 molecules drawn uniformly (seed 20261208) from the candidate pool's SMILES (pool_meta.parquet).
Uses candidate structures only: no spectra, no labels, no development identities. Writes fgw-loss-library.json."""
import json
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import fr_casmi as R

HERE = Path(__file__).resolve().parent
_C = None


def _init():
    global _C
    _C = R.Candidates()


def losses(pid):
    try:
        frags, bonds = _C.fragments(int(pid))
    except _C.fg.Refusal:
        return []
    e = _C.edges(frags, bonds, _C.fg, _C.frag.H_MASS)
    return [round(frags[i].mass - frags[j].mass, 3) for i, j in e]


def main():
    import pandas as pd
    n = len(pd.read_parquet(R.POOL / "pool_meta.parquet", columns=["smiles"]))
    pids = np.random.default_rng(20261208).choice(n, 2000, replace=False)
    c = Counter()
    with Pool(12, initializer=_init) as pool:
        for ls in pool.imap_unordered(losses, pids, chunksize=8):
            c.update(ls)
    top = c.most_common(50)
    out = dict(rule=__doc__.split("\n")[1:4], pool_size=int(n), sample=2000, seed=20261208,
               losses=[dict(mass=m, count=k) for m, k in top], total_edges=int(sum(c.values())))
    (HERE / "fgw-loss-library.json").write_text(json.dumps(out, indent=1) + "\n")
    print([m for m, _ in top])


if __name__ == "__main__":
    main()
