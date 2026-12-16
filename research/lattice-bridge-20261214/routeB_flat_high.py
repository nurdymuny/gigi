"""Route B, an exploratory diagnostic (not registered): the flat (s = 0) Maxwell spectrum beyond the lowest line, for the
Whitney and the DEC (Wilson) schemes on level 0, level 1 and V2w. Question: do the higher clusters (9, 16, 25) converge
like h^2 when there is no twist? If they do, the slow convergence of the Whitney lines at 13, 14 and 17 at s = 1/2 comes
from the twist; if they do not, level 1 is simply pre-asymptotic for those modes.
Smooth: coexact 1-forms on the unit S^3, eigenvalues (k+1)^2 with multiplicity 2k(k+2): 4 (6), 9 (16), 16 (30), 25 (48).
usage: python3.11 routeB_flat_high.py OUT.json
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import eigsh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_m2 as M2                      # noqa: E402
import stageB_measure as SB                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402

SMOOTH = [(4, 6), (9, 16), (16, 30), (25, 48)]


def scalar_ops(C):
    T = M2.tets_of(C)
    eidx = np.array([[C.eid[(int(t[i]), int(t[j]))] for i, j in M2.PAIRS] for t in T])
    tri = {tuple(int(v) for v in f): k for k, f in enumerate(C.tris)}
    fids = np.array([[tri[(int(t[i]), int(t[j]), int(t[k]))] for i, j, k in M2.TRIPLES] for t in T])
    M1t, M2t = M2.whitney_batch(C.P, T)

    def asm(B, idx, n):
        k = idx.shape[1]
        r = np.repeat(idx, k, axis=1).ravel(); c = np.tile(idx, (1, k)).ravel()
        M = sp.csr_matrix((B.ravel(), (r, c)), shape=(n, n))
        return 0.5 * (M + M.T)
    nE, nF = C.nE, len(C.tris)
    M1 = asm(M1t, eidx, nE); M2_ = asm(M2t, fids, nF)
    r_, c_, v_ = [], [], []
    for k, (i, j, l) in enumerate(C.tris):
        for e, s in (((j, l), 1), ((i, l), -1), ((i, j), 1)):
            r_.append(k); c_.append(C.eid[e]); v_.append(s)
    D1 = sp.csr_matrix((v_, (r_, c_)), shape=(nF, nE))
    return (D1.T @ M2_ @ D1).tocsr(), M1.tocsr(), (D1.T @ sp.diags(C.star2) @ D1).tocsr(), sp.diags(C.star1).tocsr()


def clusters(vals):
    vals = np.sort(vals[vals > 1e-6])
    out, i = [], 0
    for lam, m in SMOOTH:
        if i + m > len(vals):
            break
        grp = vals[i:i + m]
        out.append(dict(smooth=lam, mult=m, mean=float(grp.mean()), lo=float(grp[0]), hi=float(grp[-1]),
                        mean_error=float(grp.mean() - lam)))
        i += m
    return out


if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    out = {}
    for name in ("0", "1", "2w"):
        C = SB.Complex(int(name)) if name in ("0", "1") else L2.ComplexV2(L2.ALPHA_V2W)
        Kw, Mw, Kd, Md = scalar_ops(C)
        E = np.array(C.edges)
        h = float(np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E[:, 0]], C.P[E[:, 1]]), -1, 1)).max())
        row = dict(h=h)
        for tag, K, M in (("whitney", Kw, Mw), ("dec", Kd, Md)):
            k = min(110, K.shape[0] - 2)
            vals = eigsh(K, k=k, M=M, sigma=14.0, which="LM", return_eigenvectors=False)
            row[tag] = clusters(np.array(vals))
        out[name] = row
        log(f"mesh {name} (h {h:.5f}): " + "; ".join(
            f"{tag}: " + ", ".join(f"{c['smooth']} -> {c['mean']:.5f} ({c['mean_error']:+.5f}) [{c['lo']:.4f}, {c['hi']:.4f}]" for c in row[tag])
            for tag in ("whitney", "dec")))
        json.dump(out, open(sys.argv[1], "w"), indent=1)
    for a, b in (("0", "1"), ("1", "2w")):
        for tag in ("whitney", "dec"):
            ca = {c["smooth"]: c for c in out[a][tag]}; cb = {c["smooth"]: c for c in out[b][tag]}
            s = []
            for lam in ca:
                if lam in cb:
                    r = ca[lam]["mean_error"] / cb[lam]["mean_error"]
                    p = math.log(abs(r)) / math.log(out[a]["h"] / out[b]["h"]) if r > 0 else float("nan")
                    s.append(f"{lam}: ratio {r:.2f} (p {p:.2f})")
            log(f"{a} -> {b}, {tag}: " + "; ".join(s))
