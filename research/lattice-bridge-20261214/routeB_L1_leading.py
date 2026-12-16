"""Route B, L1, exploratory (not registered): is the leading term of the per-face error the one from the hand
calculation in the radial gauge, E^(x) = kappa [F_t, X_xb + X_xc] + O(h^4) with kappa = -1/3 in my sign convention?
F_t = log of the face holonomy at x (loop x -> b -> c -> x); X_xb, X_xc the Duhamel interpolants of the two edges from x.
kappa is fitted by least squares over the sampled faces and fields; the residual E - kappa P should be O(h^4).
usage: python3.11 routeB_L1_leading.py OUT.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_L1 as L                       # noqa: E402
import routeB_L1_global as LG               # noqa: E402

if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    fields = [L.Field(np.random.default_rng(7 + k)) for k in range(3)]
    out = {}
    for name in ("1", "2w", "1m", "2wm"):
        C, info = L.mesh(name)
        rng = np.random.default_rng(13)
        tris = np.array(C.tris)
        F = tris[rng.choice(len(tris), size=500, replace=False)]
        x, b, c = C.P[F[:, 0]], C.P[F[:, 1]], C.P[F[:, 2]]
        h = np.max([np.arccos(np.clip(np.einsum("ka,ka->k", p, q), -1, 1)) for p, q in ((x, b), (b, c), (c, x))], axis=0)
        Ft = LG.curvature_loop(x, b, c)
        Es, Ps = [], []
        for fld in fields:
            for c0 in range(0, len(F), 250):
                sl = slice(c0, c0 + 250)
                E, _ = L.face_errors(fld, x[sl], b[sl], c[sl])
                Xs = L.duhamel(fld, x[sl], b[sl]) + L.duhamel(fld, x[sl], c[sl])
                Es.append(E["x"]); Ps.append(np.cross(Ft[sl], Xs))
        E, P = np.concatenate(Es), np.concatenate(Ps)
        hh = np.tile(h, len(fields))
        kappa = float((E * P).sum() / (P * P).sum())
        R = E - kappa * P
        nE, nR = np.linalg.norm(E, axis=-1), np.linalg.norm(R, axis=-1)
        out[name] = dict(info=info, kappa=kappa, E_over_h3_rms=float(np.sqrt(((nE / hh ** 3) ** 2).mean())),
                         R_over_h4_rms=float(np.sqrt(((nR / hh ** 4) ** 2).mean())), R_over_E_rms=float(np.sqrt(((nR / nE) ** 2).mean())))
        log(f"mesh {name}: kappa {kappa:+.5f}; |E|/h^3 rms {out[name]['E_over_h3_rms']:.4f}; residual |E - kappa P|/h^4 rms "
            f"{out[name]['R_over_h4_rms']:.4f}; residual / |E| rms {out[name]['R_over_E_rms']:.4f}")
        json.dump(out, open(sys.argv[1], "w"), indent=1)
