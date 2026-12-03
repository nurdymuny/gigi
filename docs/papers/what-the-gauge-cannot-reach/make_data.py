"""Data for Figure 1 (illustration, not a registered test): the low spectrum of A(alpha) = H + alpha G G* on the
600-cell at the symmetric background s = 0.35, over a log grid of penalty weights, with each eigenvector classified by
its weight in the gauge-blind components and in the gauge range. Uses the operators of the registered Square 3 script
unchanged (research/gauge-observer-20261202/lattice.py).
Run: python docs/papers/what-the-gauge-cannot-reach/make_data.py  ->  data/alpha_sweep.json"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research" / "gauge-observer-20261202"))
import lattice as LT  # noqa: E402

S_BG = 0.35
ALPHAS = np.logspace(-1.5, 3, 46)
NLOW = 60


def main():
    L = LT.Lattice()
    U = L.background(S_BG)
    _, H = LT.grad_hess(L, U)
    G = LT.gauge_map(L, U)
    comps, _ = LT.isotypic(L, U, np.random.default_rng(20261202))
    B = np.hstack([c["vecs"] for c in comps if c["blind"]])
    Uu, sv, _ = np.linalg.svd(G, full_matrices=True)
    r = int(np.sum(sv > 1e-10 * sv.max()))
    Q, P = Uu[:, :r], Uu[:, r:]
    ws, vs = np.linalg.eigh(P.T @ H @ P)
    lift = P @ vs
    slice_blind = (np.linalg.norm(B.T @ lift, axis=0) ** 2 > 0.5).tolist()
    rows = []
    for al in ALPHAS:
        ev, evec = np.linalg.eigh(H + al * G @ G.T)
        ev, evec = ev[:NLOW], evec[:, :NLOW]
        rows.append(dict(alpha=float(al), eig=ev.tolist(),
                         blind=(np.linalg.norm(B.T @ evec, axis=0) ** 2).tolist(),
                         gauge=(np.linalg.norm(Q.T @ evec, axis=0) ** 2).tolist()))
        print(f"alpha {al:9.3g}  lowest {ev[0]: .5f}", flush=True)
    out = dict(source="research/gauge-observer-20261202/lattice.py (operators unchanged)", s=S_BG,
               slice=ws[:NLOW].tolist(), slice_blind=slice_blind[:NLOW], sigma_min=float(sv[r - 1]),
               sigma_max=float(sv[0]), rows=rows)
    (HERE / "data").mkdir(exist_ok=True)
    (HERE / "data" / "alpha_sweep.json").write_text(json.dumps(out) + "\n")


if __name__ == "__main__":
    main()
