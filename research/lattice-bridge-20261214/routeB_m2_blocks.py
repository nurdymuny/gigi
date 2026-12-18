"""Route B, M2 (registration amendment 1): the 41 blocks of the Whitney-Wilson Hessian at s = 1/2 on one mesh, in
floating point (the certified counts are a separate step). For every block alpha (x) beta, on the sweep's Frobenius
weight bases:
  Wilson       H              mass *1    slice G^T *1 X = 0     (reproduces the sweep's lines: the control)
  variant (a)  KW + R         mass M1W   slice G^T M1W X = 0
  variant (b)  KW + CW        mass M1W   slice G^T M1W X = 0    (the scheme of B1)
the lines below 24.5 and the counts at the sweep's sigmas against the smooth prediction; for the lowest line of each
scheme, its Rayleigh quotient split into curl-curl and curvature coupling under both quadratures.
usage: python3.11 routeB_m2_blocks.py OUT.json LEVEL      (LEVEL 1 or 2w)
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_m2 as M2                      # noqa: E402
import stageD_level2 as L2                  # noqa: E402
import stageD_sweep as SW                   # noqa: E402
import sweep_frob as F                      # noqa: E402
import sweep_irreps as IR                   # noqa: E402

TOP = 24.5


def red(Op, V):
    return (V.T @ (Op @ V)).toarray()


def slice_lines(A, B, Cr):
    Z = sla.null_space(Cr) if Cr.shape[0] else np.eye(A.shape[0])
    if Z.shape[1] == 0:
        return np.array([]), Z, np.zeros((0, 0))
    lam, Y = sla.eigh(Z.T @ A @ Z, Z.T @ B @ Z)
    return lam, Z, Y


def main(out, level):
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    C, pts, dev_P, _, _ = L2.build(level)
    bg = C.background(L2.S)
    O = M2.build(C, bg)
    G = C.gauge_map(bg)
    M1d = sp.diags(C.M1).tocsr()
    log(f"level {level}: {C.n} points, {C.nE} links, {len(O['T'])} tetrahedra; operators built")
    els = [tuple(q) for q in C.C1.P[:120]] if hasattr(C, "C1") else [tuple(q) for q in C.P[:120]]
    Dirr, eD, _ = F.irreps_bounded(els)
    LT = F.link_transports(C, bg); ST = F.site_transports(C)
    pred, sig = SW.smooth_predictions()
    names = IR.NAMES
    blocks = [(a, b) for a in names for b in names if (a in IR.SPINORIAL) == (b in IR.SPINORIAL)]
    res = []
    for al, be in blocks:
        tb = time.time()
        Ea, _, _ = F.real_structure(Dirr[al]); Eb, _, _ = F.real_structure(Dirr[be])
        w = F.j_real_vector(Ea, Eb, Dirr[al].shape[1], Dirr[be].shape[1])
        V, _, vi = SW.frob_sparse(LT, C.nE, Dirr[al], Dirr[be], w, 0.0, 0.0)
        W, _, wi = SW.frob_sparse(ST, C.n, Dirr[al], Dirr[be], w, 0.0, 0.0)
        p_ = sorted(pred.get((al, be), []))
        row = dict(block=f"{al}x{be}", copies=vi["m"], gauge_copies=wi["m"], smooth=p_)
        if vi["m"] == 0:
            res.append(row)
            continue
        V = V.tocsr(); W = W.tocsr()
        R_ = {k: red(O[k], V) for k in ("H", "HW", "HWb", "M1W", "KW", "CW", "KDEC", "R")}
        R_["M1"] = red(M1d, V)
        CrD = (W.T @ (G.T @ (M1d @ V))).toarray() if wi["m"] else np.zeros((0, vi["m"]))
        CrW = (W.T @ (G.T @ (O["M1W"] @ V))).toarray() if wi["m"] else np.zeros((0, vi["m"]))
        schemes = {"wilson": (R_["H"], R_["M1"], CrD), "a": (R_["HW"], R_["M1W"], CrW), "b": (R_["HWb"], R_["M1W"], CrW)}
        for name, (A, B, Cr) in schemes.items():
            lam, Z, Y = slice_lines(A, B, Cr)
            row[f"{name}_lines"] = [float(x) for x in lam[lam < TOP]]
            row[f"{name}_counts"] = [int((lam < s_).sum()) for s_ in sig]
            if len(lam):
                y = Z @ Y[:, 0]; nB = float(y @ B @ y)
                parts = {k: float(y @ R_[k] @ y) / nB for k in ("KW", "CW", "KDEC", "R")}
                row[f"{name}_lowest_parts"] = parts
        pc = [sum(1 for v in p_ if v < s_) for s_ in sig]
        row["predicted_counts"] = pc
        for name in schemes:
            row[f"{name}_match"] = bool(row[f"{name}_counts"] == pc)
        row["seconds"] = time.time() - tb
        res.append(row)
        log(f"{al}x{be}: copies {vi['m']}/{wi['m']}; smooth {p_}; Wilson {[round(x, 5) for x in row['wilson_lines'][:4]]} "
            f"(a) {[round(x, 5) for x in row['a_lines'][:4]]} (b) {[round(x, 5) for x in row['b_lines'][:4]]}; counts match "
            f"W/a/b {row['wilson_match']}/{row['a_match']}/{row['b_match']}; {row['seconds']:.0f}s")
        json.dump(dict(level=str(level), sigma=sig, blocks=res), open(out, "w"), indent=1, default=float)
    summary = {k: all(r.get(f"{k}_match", True) for r in res) for k in ("wilson", "a", "b")}
    log(f"floating counts equal the smooth prediction in every block: Wilson {summary['wilson']}, (a) {summary['a']}, "
        f"(b) {summary['b']}")
    json.dump(dict(level=str(level), sigma=sig, blocks=res, summary=summary, seconds=time.time() - t0), open(out, "w"),
              indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if sys.argv[2] == "2w" else int(sys.argv[2]))
