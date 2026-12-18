"""Route B, variant (c) (registration amendment 2): the 41 blocks at s = 1/2 on one mesh, in floating point, for the
Wilson scheme (the control: it must reproduce the sweep) and variant (c) (KW + CW with the sphere's metric, mass M1W,
slice G^T M1W X = 0); lines below 24.5, counts at the sweep's sigmas against the smooth prediction, and the naming of
variant (c)'s lines below 19.5 by overlap with the transported smooth clusters (as stageD_sweep_naming, in the M1W
geometry; criterion sin theta_max <= 0.05).
usage: python3.11 routeB_m2c_blocks.py OUT.json LEVEL     (LEVEL 1 or 2w)
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_m2c as MC                     # noqa: E402
import routeB_m2_cert as CE                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402
import stageD_square1_supplement as SUP     # noqa: E402
import stageD_sweep as SW                   # noqa: E402
import stageD_sweep_naming as NM            # noqa: E402
import sweep_frob as F                      # noqa: E402
import sweep_irreps as IR                   # noqa: E402

TOP, LAMBDA = 24.5, 19.5


def main(out, level):
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    C, pts, dev_P, _, _ = L2.build(level)
    bg = C.background(L2.S)
    O = MC.build_c(C, bg)
    G = C.gauge_map(bg); H = C.hessian(bg)
    M1d = sp.diags(C.M1).tocsr()
    log(f"level {level}: {C.n} points, {C.nE} links; variant (c) built; pulled-back volume {O['volume']:.10f}")
    els = [tuple(q) for q in C.C1.P[:120]] if hasattr(C, "C1") else [tuple(q) for q in C.P[:120]]
    Dirr, eD, _ = F.irreps_bounded(els)
    LT = F.link_transports(C, bg); ST = F.site_transports(C)
    pred, sig = SW.smooth_predictions()
    groups = NM.all_groups(L2.S, (1, 1, 1))
    byblock = {}
    for g in groups:
        byblock.setdefault(NM.content_of(g["j"], g["r"], g["value"]), []).append(g)
    blocks = [(a, b) for a in IR.NAMES for b in IR.NAMES if (a in IR.SPINORIAL) == (b in IR.SPINORIAL)]
    res = []
    for al, be in blocks:
        tb = time.time()
        Ea, _, _ = F.real_structure(Dirr[al]); Eb, _, _ = F.real_structure(Dirr[be])
        w = F.j_real_vector(Ea, Eb, Dirr[al].shape[1], Dirr[be].shape[1])
        V, _, vi = SW.frob_sparse(LT, C.nE, Dirr[al], Dirr[be], w, 0.0, 0.0)
        W, _, wi = SW.frob_sparse(ST, C.n, Dirr[al], Dirr[be], w, 0.0, 0.0)
        p_ = sorted(pred.get((al, be), []))
        pc = [sum(1 for v in p_ if v < s_) for s_ in sig]
        row = dict(block=f"{al}x{be}", copies=vi["m"], gauge_copies=wi["m"], smooth=p_, predicted_counts=pc)
        if vi["m"] == 0:
            row.update(wilson_match=all(c == 0 for c in pc), c_match=all(c == 0 for c in pc))
            res.append(row)
            continue
        Ac, Bc, Crc, _, _, _ = CE.reduced_mass(O["HWc"], abs(O["HWc"]), O["M1W"], abs(O["M1W"]), G, abs(G), V, W)
        Aw, Bw, Crw, _, _, _ = CE.reduced_mass(H, abs(H), M1d, M1d, G, abs(G), V, W)
        for name, (A, B, Cr) in (("wilson", (Aw, Bw, Crw)), ("c", (Ac, Bc, Crc))):
            Z = sla.null_space(Cr) if wi["m"] else np.eye(vi["m"])
            lam, Y = sla.eigh(Z.T @ A @ Z, Z.T @ B @ Z)
            row[f"{name}_lines"] = [float(x) for x in lam[lam < TOP]]
            row[f"{name}_counts"] = [int((lam < s_).sum()) for s_ in sig]
            row[f"{name}_match"] = bool(row[f"{name}_counts"] == pc)
            if name == "c" and (al, be) in byblock:
                gs = byblock[(al, be)]
                Lc = sum(g["m"] for g in gs)
                Ah, Bh = Z.T @ A @ Z, Z.T @ B @ Z
                fields = np.hstack([SUP.image_fields(C, L2.S, g["j"], g["vecs"], bg, nodes=24, how="eig")[0] for g in gs])
                a = V.T @ fields
                Ua, sa, _ = np.linalg.svd(a, full_matrices=False)
                rank = int((sa > 1e-8 * sa[0]).sum())
                cc = sla.solve(Bh, Z.T @ (B @ Ua[:, :Lc]))
                cc = cc @ sla.inv(sla.sqrtm(cc.T @ Bh @ cc)).real
                cos = np.linalg.svd(Y[:, :Lc].T @ Bh @ cc, compute_uv=False)
                sin_max = float(math.sqrt(max(0.0, 1 - float(cos.min()) ** 2)))
                row["c_naming"] = dict(smooth=[g["value"] for g in gs], weight_rank=rank, expected_rank=Lc, sin_max=sin_max,
                                       named=bool(sin_max <= 0.05 and rank == Lc))
        row["seconds"] = time.time() - tb
        res.append(row)
        nm = row.get("c_naming")
        log(f"{al}x{be}: copies {vi['m']}/{wi['m']}; smooth {p_}; Wilson {[round(x, 6) for x in row['wilson_lines'][:4]]} "
            f"(c) {[round(x, 6) for x in row['c_lines'][:4]]}; counts match W/c {row['wilson_match']}/{row['c_match']}"
            + (f"; (c) naming sin {nm['sin_max']:.6f} rank {nm['weight_rank']}/{nm['expected_rank']}" if nm else "")
            + f"; {row['seconds']:.0f}s")
        json.dump(dict(level=str(level), sigma=sig, blocks=res, volume=O["volume"]), open(out, "w"), indent=1, default=float)
    summary = dict(wilson=all(r.get("wilson_match", True) for r in res), c=all(r.get("c_match", True) for r in res),
                   c_named=all(r["c_naming"]["named"] for r in res if "c_naming" in r))
    log(f"floating counts equal the smooth prediction in every block: Wilson {summary['wilson']}, (c) {summary['c']}; "
        f"(c) every line below {LAMBDA} named: {summary['c_named']}")
    json.dump(dict(level=str(level), sigma=sig, blocks=res, volume=O["volume"], summary=summary, seconds=time.time() - t0),
              open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if sys.argv[2] == "2w" else int(sys.argv[2]))
