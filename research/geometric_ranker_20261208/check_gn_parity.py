"""X6 (REGISTRATION-GN-FUSION.md): recompute the gn ranking from a run's exported raw scores and compare it with the
notebook's audit CSV, molecule by molecule.
usage: python check_gn_parity.py RUN_DIR POOL_META.parquet [PARAMS.json]
RUN_DIR holds m5-score-audit.npz and audit/gn/submission.csv (the Kaggle /kaggle/working output).
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import gn_fusion as GF

run = Path(sys.argv[1])
pool = pd.read_parquet(sys.argv[2], columns=["smiles"])
params = json.loads(Path(sys.argv[3] if len(sys.argv) > 3 else Path(__file__).with_name("gn-fusion-params.json")).read_text())
z = np.load(run / "m5-score-audit.npz", allow_pickle=False)
csv_rows = {r["molecule_id"]: r["smiles"].split(";") for r in csv.DictReader(open(run / "audit/gn/submission.csv"))}
off = z["offsets"]
bad, n_avail = [], 0
for q, mid in enumerate(z["molecule_ids"]):
    lo, hi = int(off[q]), int(off[q + 1])
    S = z["distances"][lo:hi]
    D = S[:, 1] if S.ndim == 2 and len(S) and np.isfinite(S[:, 1]).all() else None
    o, used = GF.order(D, z["b0"][lo:hi], list(z["identities"][lo:hi]), params["T_G"], params["T_N"], params["w_G"])
    n_avail += used
    mine = [str(pool.iloc[int(p)].smiles) for p in z["pids"][lo:hi][o][:25]]
    if mine != csv_rows[str(mid)]:
        bad.append(str(mid))
out = dict(molecules=len(z["molecule_ids"]), G_available=int(n_avail), mismatched=len(bad), examples=bad[:5],
           pass_=not bad, params=params)
print(json.dumps(out, indent=1))
(run / "gn-parity.json").write_text(json.dumps(out, indent=1) + "\n")
