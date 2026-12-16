"""Route B, M2: name every Whitney-Wilson line (variant (b)) below 19.5 by overlap with its transported smooth cluster,
exactly as the sweep's S2 named the Wilson lines (stageD_sweep_naming), with the Whitney operators: principal angles in
the M1W geometry of the slice G^T M1W X = 0, within the block's w-weight subspace; criterion sin theta_max <= 0.05.
Floating point.
usage: python3.11 routeB_m2_naming.py OUT.json
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_m2 as M2                      # noqa: E402
import routeB_m2_cert as CE                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402
import stageD_square1_supplement as SUP     # noqa: E402
import stageD_sweep as SW                   # noqa: E402
import stageD_sweep_naming as NM            # noqa: E402
import sweep_frob as F                      # noqa: E402

S, LAMBDA = 0.5, 19.5


def name_mesh(level, log):
    C, pts, dev_P, _, _ = L2.build(level)
    bg = C.background(S)
    O = M2.build(C, bg)
    HWb, M1W = O["HWb"], O["M1W"]
    G = C.gauge_map(bg)
    els = [tuple(q) for q in (C.C1.P if hasattr(C, "C1") else C.P)[:120]]
    Dirr, eD, _ = F.irreps_bounded(els)
    LT = F.link_transports(C, bg); ST = F.site_transports(C)
    groups = NM.all_groups(S, (1, 1, 1))
    byblock = {}
    for g in groups:
        byblock.setdefault(NM.content_of(g["j"], g["r"], g["value"]), []).append(g)
    rows = []
    for (al, be), gs in byblock.items():
        t0 = time.time()
        Ea, _, _ = F.real_structure(Dirr[al]); Eb, _, _ = F.real_structure(Dirr[be])
        w = F.j_real_vector(Ea, Eb, Dirr[al].shape[1], Dirr[be].shape[1])
        V, _, vi = SW.frob_sparse(LT, C.nE, Dirr[al], Dirr[be], w, 0.0, 0.0)
        W, _, wi = SW.frob_sparse(ST, C.n, Dirr[al], Dirr[be], w, 0.0, 0.0)
        A, B, Cr, _, _, _ = CE.reduced_mass(HWb, abs(HWb), M1W, abs(M1W), G, abs(G), V, W)
        Z = sla.null_space(Cr) if wi["m"] else np.eye(vi["m"])
        Ah, Bh = Z.T @ A @ Z, Z.T @ B @ Z
        lam, Y = sla.eigh(Ah, Bh)
        L = sum(g["m"] for g in gs)
        YL = Y[:, :L]
        fields = np.hstack([SUP.image_fields(C, S, g["j"], g["vecs"], bg, nodes=24, how="eig")[0] for g in gs])
        a = V.T @ fields
        Ua, sa, _ = np.linalg.svd(a, full_matrices=False)
        rank = int((sa > 1e-8 * sa[0]).sum())
        c = sla.solve(Bh, Z.T @ (B @ Ua[:, :L]))
        c = c @ sla.inv(sla.sqrtm(c.T @ Bh @ c)).real
        cos = np.linalg.svd(YL.T @ Bh @ c, compute_uv=False)
        sin_max = float(math.sqrt(max(0.0, 1 - float(cos.min()) ** 2)))
        row = dict(block=f"{al}x{be}", smooth=[g["value"] for g in gs], lines=[float(x) for x in lam[:L]], weight_rank=rank,
                   expected_rank=L, sin_max=sin_max, named=bool(sin_max <= 0.05 and rank == L))
        rows.append(row)
        log(f"  {al}x{be}: smooth {[round(v, 4) for v in row['smooth']]}; Whitney lines {[round(x, 6) for x in row['lines']]}; "
            f"weight rank {rank} (expected {L}); sin theta_max {sin_max:.6f} -> {'named' if row['named'] else 'NOT named'}; "
            f"{time.time() - t0:.0f}s")
    return rows


if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    out = {}
    for level in (1, "2w"):
        log(f"level {level}")
        out[str(level)] = name_mesh(level, log)
        json.dump(out, open(sys.argv[1], "w"), indent=1, default=float)
    allnamed = all(r["named"] for rows in out.values() for r in rows)
    log(f"M2 naming (variant (b)): every line below {LAMBDA} named by overlap (sin <= 0.05, floating point): {allnamed}")
