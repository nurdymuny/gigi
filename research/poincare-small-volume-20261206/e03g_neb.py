"""E0.3: the pass between alpha and beta, by climbing-image NEB in the 540-dim truncation (sectors 0, 12, 20, 24; t = 1).

Registered in docs/research/poincare-pass-to-beta-prereg-2026-12-07.md before this script was run.
Endpoints (fixed): alpha = homogeneous M_theta = I (A_i = 2 e_i; E = 0, CS = 1/120 by the e03f calibration);
beta* = y540_end.npy (E = 0.15556, CS = -71/120 = 49/120 mod 1 to 3.3e-6). Optional second pair: theta (y = 0) -> beta*.
Band: 11 images (9 movable), linear interpolation in y. Improved tangent (Henkelman-Jonsson 2000), spring k = 1,
FIRE (Bitzek et al. 2006: dt 0.01 -> max 0.05, N_min 5, f_inc 1.1, f_dec 0.5, alpha 0.1, f_alpha 0.99).
Climbing image switched on once max |F_NEB| < 0.05. Converged when max |F_NEB| < 1e-3 with the climbing image on.
Energies and gradients are the exact ones of e03b_sectors.py, evaluated in parallel. Checkpoint every 100 iterations.
Writes e03g_neb_<pair>.json (energy and CS profile, climbing image, iterations) and neb_<pair>_path.npy."""
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N_IMG, K_SPRING, MAX_IT = 11, 1.0, 6000
CI_ON, F_TOL = 0.05, 1e-3
_S = None


def _init():
    global _S
    import e03b_sectors as B
    _S = B.Sectors(ROOT)


def _eg(y):
    return _S.energy_grad(y)


def tangent(R, E, i):
    tp, tm = R[i + 1] - R[i], R[i] - R[i - 1]
    if E[i + 1] > E[i] > E[i - 1]:
        t = tp
    elif E[i + 1] < E[i] < E[i - 1]:
        t = tm
    else:
        dmax = max(abs(E[i + 1] - E[i]), abs(E[i - 1] - E[i]))
        dmin = min(abs(E[i + 1] - E[i]), abs(E[i - 1] - E[i]))
        t = tp * dmax + tm * dmin if E[i + 1] > E[i - 1] else tp * dmin + tm * dmax
    return t / np.linalg.norm(t)


def main(pair="alpha_beta"):
    import e03b_sectors as B  # noqa: F401  (for n)
    t0 = time.time()
    yb = np.load(HERE / "y540_end.npy")
    ya = np.zeros_like(yb)
    if pair == "alpha_beta":
        ya[:9] = np.eye(3).ravel()
    ck = HERE / f"neb_{pair}_ckpt.npz"
    if ck.exists():
        d = np.load(ck); R, V, dt, a, npos, it0, ci = d["R"], d["V"], float(d["dt"]), float(d["a"]), int(d["npos"]), int(d["it"]), bool(d["ci"])
        print("resumed at", it0, flush=True)
    else:
        R = np.array([ya + (yb - ya) * s for s in np.linspace(0, 1, N_IMG)])
        V = np.zeros_like(R); dt, a, npos, it0, ci = 0.01, 0.1, 0, 0, False
    log = []
    with Pool(N_IMG - 2, initializer=_init) as pool:
        end = pool.map(_eg, [R[0], R[-1]])
        E_ends = [end[0][0], end[1][0]]
        print("endpoint energies", E_ends, flush=True)
        for it in range(it0, MAX_IT):
            res = pool.map(_eg, list(R[1:-1]))
            E = np.array([E_ends[0]] + [r[0] for r in res] + [E_ends[1]])
            G = np.array([np.zeros_like(R[0])] + [r[1] for r in res] + [np.zeros_like(R[0])])
            F = np.zeros_like(R)
            imax = int(np.argmax(E[1:-1])) + 1
            for i in range(1, N_IMG - 1):
                tau = tangent(R, E, i)
                if ci and i == imax:
                    F[i] = -G[i] + 2 * (G[i] @ tau) * tau
                else:
                    gperp = -G[i] + (G[i] @ tau) * tau
                    spring = K_SPRING * (np.linalg.norm(R[i + 1] - R[i]) - np.linalg.norm(R[i] - R[i - 1])) * tau
                    F[i] = gperp + spring
            fmax = float(np.max(np.linalg.norm(F[1:-1], axis=1)))
            if not ci and fmax < CI_ON:
                ci = True
                print(f"it {it}: climbing image on (image {imax})", flush=True)
            if ci and fmax < F_TOL:
                break
            # FIRE
            P = float((F * V).sum())
            if P > 0:
                vn, fn = np.linalg.norm(V), np.linalg.norm(F)
                V = (1 - a) * V + a * F / fn * vn
                npos += 1
                if npos > 5:
                    dt, a = min(dt * 1.1, 0.05), a * 0.99
            else:
                V[:] = 0; dt, a, npos = dt * 0.5, 0.1, 0
            V += dt * F
            R[1:-1] += dt * V[1:-1]
            if it % 50 == 0:
                log.append(dict(it=it, fmax=fmax, Emax=float(E[imax]), imax=imax, dt=dt, ci=ci))
                print(log[-1], f"{round(time.time() - t0)} s", flush=True)
            if it % 100 == 0:
                np.savez(ck, R=R, V=V, dt=dt, a=a, npos=npos, it=it, ci=ci)
    np.save(HERE / f"neb_{pair}_path.npy", R)
    out = dict(pair=pair, converged=bool(ci and fmax < F_TOL), iterations=it, fmax=fmax, energies=E.tolist(),
               climbing_image=imax, barrier=float(E[imax] - E[0]), E_saddle=float(E[imax]), log=log,
               seconds=round(time.time() - t0))
    (HERE / f"e03g_neb_{pair}.json").write_text(json.dumps(out, indent=1) + "\n")
    print({k: v for k, v in out.items() if k != "log"}, flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "alpha_beta")
