"""E0.3, after the descent: the full Hessian at y819_descended.npy (e03h_descend819), the check e03h left open.

Same method as e03c_fullhess.py, on the 122 x 122 x 31 rule (exact to degree 120).
H[:, i] = (grad(y + h e_i) - grad(y - h e_i)) / (2h), h = 1e-5, at y = y819_descended.npy, for all 819 coordinates, using
the exact adjoint gradient. Columns are split over worker processes and checkpointed per block. Then H is
symmetrised (the asymmetry is reported as the finite-difference error) and fully diagonalised. Reported: every
eigenvalue, the count near zero (|lambda| < 1e-4 x max), the most negative, and the lowest positive above that band.
Writes hess819_descended.npy and e03i_fullhess819_descended.json. Identical to e03e_fullhess819.py otherwise."""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H_STEP = 1e-5
WORKERS = 8
BLOCK = 20
_S = _Y = None


def _init():
    global _S, _Y
    import e03b_sectors as B
    _S = B.Sectors(ROOT, js=(12, 20, 24, 30), n_xi=122, n_u=31)
    _Y = np.load(HERE / "y819_descended.npy")


def _block(cols):
    out = np.zeros((_S.n, len(cols)))
    for k, i in enumerate(cols):
        e = np.zeros(_S.n); e[i] = H_STEP
        out[:, k] = (_S.energy_grad(_Y + e)[1] - _S.energy_grad(_Y - e)[1]) / (2 * H_STEP)
    return cols, out


def main():
    t0 = time.time()
    ck = HERE / "hess819_descended_cols"
    ck.mkdir(exist_ok=True)
    n = 819
    blocks = [list(range(a, min(n, a + BLOCK))) for a in range(0, n, BLOCK)]
    todo = [b for b in blocks if not (ck / f"{b[0]:03d}.npy").exists()]
    print(f"{len(blocks) - len(todo)} of {len(blocks)} blocks already done", flush=True)
    with Pool(WORKERS, initializer=_init) as pool:
        for cols, out in pool.imap_unordered(_block, todo):
            np.save(ck / f"{cols[0]:03d}.npy", out)
            done = sum(1 for b in blocks if (ck / f"{b[0]:03d}.npy").exists())
            print(f"block {cols[0]:03d} done; {done}/{len(blocks)}; {round(time.time() - t0)} s", flush=True)
    H = np.concatenate([np.load(ck / f"{b[0]:03d}.npy") for b in blocks], axis=1)
    asym = float(np.abs(H - H.T).max())
    H = 0.5 * (H + H.T)
    np.save(HERE / "hess819_descended.npy", H)
    ev = np.linalg.eigvalsh(H)
    scale = float(np.abs(ev).max())
    band = 1e-4 * scale
    near0 = int(np.sum(np.abs(ev) < band))
    out = dict(n=n, h=H_STEP, asymmetry_max=asym, max_abs_eigenvalue=scale, zero_band=band, near_zero=near0,
               negative_beyond_band=int(np.sum(ev < -band)), most_negative=float(ev[0]),
               lowest_20=ev[:20].tolist(), lowest_positive_beyond_band=float(ev[ev > band][0]) if np.any(ev > band) else None,
               all_eigenvalues=ev.tolist(), seconds=round(time.time() - t0))
    (HERE / "e03i_fullhess819_descended.json").write_text(json.dumps(out, indent=1) + "\n")
    print({k: v for k, v in out.items() if k != "all_eigenvalues"}, flush=True)


if __name__ == "__main__":
    main()
