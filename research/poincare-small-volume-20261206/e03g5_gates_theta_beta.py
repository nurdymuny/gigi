"""Pass to beta, pair 2 (theta -> beta*), Amendment 2: gates G2 and G3 (derived from e03g3_gates.py).
Ends must be 0 and 49/120 mod 1. Writes e03g5_gates_theta_beta.json.
Pass to beta, Amendment 1: registered gates G2 (index of the climbing image) and G3 (CS of the end images).
G2: full 540 x 540 Hessian at neb2_saddle.npy by central differences of the exact gradient (method of
e03c_fullhess.py), symmetrised; count eigenvalues below -1e-6 beyond the six symmetry zero modes.
G3: CS (e03f_cs.py) of every image of neb2_alpha_beta_path.npy; ends must be 1/120 and 49/120 mod 1 to 1e-5.
Writes e03g3_gates.json."""
import json
import os
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H = 1e-5
_S = _Y = None


def _init():
    global _S, _Y
    import e03b_sectors as B
    _S = B.Sectors(ROOT)
    _Y = np.load(HERE / "neb_theta_beta_saddle.npy")


def _col(cols):
    out = np.zeros((_S.n, len(cols)))
    for k, i in enumerate(cols):
        e = np.zeros(_S.n); e[i] = H
        out[:, k] = (_S.energy_grad(_Y + e)[1] - _S.energy_grad(_Y - e)[1]) / (2 * H)
    return cols, out


def modd(x):
    return abs(((x + 0.5) % 1.0) - 0.5)


def main():
    import e03b_sectors as B
    import e03f_cs as C
    n = 540
    blocks = [list(range(a, min(n, a + 20))) for a in range(0, n, 20)]
    Hm = np.zeros((n, n))
    with Pool(4, initializer=_init) as pool:
        for cols, out in pool.imap_unordered(_col, blocks):
            Hm[:, cols] = out
    asym = float(np.abs(Hm - Hm.T).max())
    ev = np.linalg.eigvalsh(0.5 * (Hm + Hm.T))
    # The registered count is "beyond the six symmetry zero modes": set aside the six smallest |eigenvalues| first.
    # (As first run, this line counted every eigenvalue below -1e-6 and reported 2: one of the six zero modes sat at
    # -1.08e-6. Both counts are recorded in the results note.)
    zero6 = np.argsort(np.abs(ev))[:6]
    rest = np.delete(ev, zero6)
    neg = int((rest < -1e-6).sum())
    neg_literal = int((ev < -1e-6).sum())
    S = B.Sectors(ROOT)
    path = np.load(HERE / "neb_theta_beta_path.npy")
    cs120 = [120 * C.cs(S, y) for y in path]
    E_saddle, g = S.energy_grad(np.load(HERE / "neb_theta_beta_saddle.npy"))
    g3 = modd(cs120[0] / 120 - 0.0) < 1e-5 and modd(cs120[-1] / 120 - 49 / 120) < 1e-5
    out = dict(G2=dict(asymmetry=asym, negative_below_1e6=neg, negative_literal_count=neg_literal,
                       six_zero_modes=np.sort(ev[zero6]).tolist(), next_after_zero_modes=float(np.sort(np.abs(rest))[0]), lowest_10=ev[:10].tolist(),
                       near_zero=int((np.abs(ev) < 1e-6).sum()), pass_=bool(neg == 1)),
               G3=dict(cs120_images=cs120, pass_=bool(g3)),
               saddle=dict(energy=float(E_saddle), grad_norm=float(np.linalg.norm(g))))
    (HERE / "e03g5_gates_theta_beta.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
