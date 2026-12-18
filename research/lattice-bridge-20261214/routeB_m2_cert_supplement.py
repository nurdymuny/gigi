"""Route B, M3 supplement: the Wilson pair at 13 on V2w (block 4s x 4s, lines 0.0015 apart) could not be enclosed
one line at a time in routeB_m2_cert (half-width capped at a third of the gap; margin 0.33 at 1e-4). Here the pair is
enclosed with three certified counts, at l1 - 1e-3, at the midpoint between the two lines, and at l2 + 1e-3, with the
same error terms as routeB_m2_cert (the sweep's, for the Wilson scheme). Counts 0, 1, 2 put l1 in [l1 - 1e-3, mid] and
l2 in [mid, l2 + 1e-3].
usage: python3.11 routeB_m2_cert_supplement.py OUT.json
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_m2_cert as CE                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402
import stageD_square1 as D                  # noqa: E402
import stageD_square1b as Q                 # noqa: E402
import stageD_square1_supplement as SUP     # noqa: E402
import stageD_sweep as SW                   # noqa: E402
import sweep_frob as F                      # noqa: E402

if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    level, (al, be) = "2w", ("4s", "4s")
    C, pts, dev_P, _, _ = L2.build(level)
    bg = C.background(L2.S)
    dev_U = Q.dev_from_intervals(bg["U"], Q.u0_intervals(C, pts))
    dev_s1, dev_s2, _, _ = L2.weight_devs(C, pts)
    H = C.hessian(bg); G = C.gauge_map(bg); M1 = C.M1
    dH, _, _ = Q.hess_error(C, bg, dev_U, dev_s2)
    dG, _ = Q.gauge_error(C, dev_U)
    _, _, eps_B, eps_Bs, _ = Q.rep_errors(dev_U, dev_P)
    nb = D.norm2_bound
    Habs, Gabs = abs(H), abs(G); Hn, Gn = nb(Habs), nb(Gabs)
    els = [tuple(q) for q in C.C1.P[:120]] if hasattr(C, "C1") else [tuple(q) for q in C.P[:120]]
    Dirr, eD, _ = F.irreps_bounded(els)
    LT = F.link_transports(C, bg); ST = F.site_transports(C)
    Ea, _, _ = F.real_structure(Dirr[al]); Eb, _, _ = F.real_structure(Dirr[be])
    w = F.j_real_vector(Ea, Eb, Dirr[al].shape[1], Dirr[be].shape[1])
    e2 = max(eD[al], eD[be])
    V, dVe, vi = SW.frob_sparse(LT, C.nE, Dirr[al], Dirr[be], w, eps_B, e2)
    W, dWe, wi = SW.frob_sparse(ST, C.n, Dirr[al], Dirr[be], w, eps_Bs, e2)
    g = wi["m"]
    dV = math.sqrt(vi["nnz"]) * dVe; dW = math.sqrt(max(wi["nnz"], 1)) * dWe
    A, Bm, Cr, aA, aB, aC = SW.reduced(H, Habs, M1, G, Gabs, V, W)
    kA = 3 * int(max(np.diff(V.tocsc().indptr).max(), 1)) + 64
    eA = (CE.gam(kA) * nb(aA) + dH + 2.0 * (Hn + dH) * math.sqrt(2) * dV) * 1.01
    eB = (CE.gam(kA) * nb(aB) + dev_s1 + 2.0 * float(M1.max() + dev_s1) * math.sqrt(2) * dV) * 1.01
    eC = ((CE.gam(kA) * nb(aC) if g else 0.0) + dG * float(M1.max()) + Gn * dev_s1
          + 2.0 * (Gn + dG) * float(M1.max() + dev_s1) * math.sqrt(2) * (dV + dW)) * 1.01
    P = CE.problem(A, Bm, Cr, g, eA, eB, eC)
    lam = CE.lines_of(P)
    l1, l2 = float(lam[0]), float(lam[1])
    mid = 0.5 * (l1 + l2)
    pts_ = [l1 - 1e-3, mid, l2 + 1e-3]
    cs = [SUP.count_detail(P, s_) for s_ in pts_]
    ok = all(c["certified"] for c in cs) and [c["count"] for c in cs] == [0, 1, 2]
    out = dict(level=level, block=f"{al}x{be}", scheme="wilson", lines=[l1, l2], points=pts_,
               counts=[c["count"] for c in cs], certified=[c["certified"] for c in cs],
               margins=[c["min_abs_eig"] / c["radius"] for c in cs], enclosures_certified=bool(ok),
               enclosures=[dict(line=l1, lo=l1 - 1e-3, hi=mid), dict(line=l2, lo=mid, hi=l2 + 1e-3)],
               errors=dict(eA=eA, eB=eB, eC=eC, dV=dV, dW=dW), seconds=time.time() - t0)
    log(f"Wilson {al}x{be} on V2w: lines {l1:.6f}, {l2:.6f}; counts at {[round(x, 6) for x in pts_]}: {out['counts']}, "
        f"certified {out['certified']}, margins {[round(x, 2) for x in out['margins']]} -> enclosures certified {ok}")
    json.dump(out, open(sys.argv[1], "w"), indent=1, default=float)
