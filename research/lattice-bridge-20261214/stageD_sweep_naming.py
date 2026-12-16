"""The sweep's S2: name every lattice line below 19.5 by overlap with its transported smooth cluster (floating point;
the 3x3 doublet is the check, against its certified angles). Registration: lattice-stageD-sweep-registration, S2:
sin theta_max <= 0.05 per block (principal angles in the M1 geometry of the gauge slice, within the block's w-weight
subspace, where by equivariance one vector stands for each copy).
usage: python3.11 stageD_sweep_naming.py OUT.json
"""
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import identify as ID                       # noqa: E402
import stageB_measure as SB                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402
import stageD_square1_supplement as SUP     # noqa: E402
import stageD_sweep as SW                   # noqa: E402
import sweep_frob as F                      # noqa: E402

S, LAMBDA = 0.5, 19.5


def all_groups(s, signs, jmax=5, vmax=LAMBDA):
    """identify.smooth_groups without the cut to the lowest eight clusters: every group below vmax."""
    bg = ID.SR.background_family(1.0, 2 * s, 2 * s)
    out = []
    for j in range(jmax + 1):
        H, G = ID.SR.hessian_and_gauge(bg, j)
        T, _ = ID.SR.right_generators(j, signs)
        cw, cv = np.linalg.eigh(sum(Ta @ Ta for Ta in T))
        for rr in sorted({round(float(v), 6) for v in cw}):
            r = (-1 + math.sqrt(1 + 4 * rr)) / 2
            n = int(round(2 * r + 1))
            Q = cv[:, np.abs(cw - rr) < 1e-6]
            U_, sv, _ = np.linalg.svd(Q.conj().T @ G, full_matrices=True)
            rank = int((sv > 1e-10 * max(1.0, sv[0] if len(sv) else 1.0)).sum())
            P = U_[:, rank:]
            if P.shape[1] == 0:
                continue
            ev, vec = np.linalg.eigh(P.conj().T @ Q.conj().T @ H @ Q @ P)
            full = Q @ P @ vec
            i = 0
            while i < len(ev):
                k = i
                while k < len(ev) and abs(ev[k] - ev[i]) <= ID.TOL_DEG * max(1.0, abs(ev[i])):
                    k += 1
                if ev[i] < vmax:
                    out.append(dict(j=j, r=r, value=float(ev[i:k].mean()), m=(k - i) // n, vecs=full[:, i:k]))
                i = k
    return sorted(out, key=lambda g: g["value"])


def content_of(j, r, value):
    sm = json.load(open(HERE / "smooth_round.json"))["spectra"]["0.50"]
    c = [x for x in sm if x["j"] == j and abs(x["r"] - r) < 1e-9 and abs(x["value"] - value) < 1e-6][0]["content"]
    a, b = re.match(r"\[(.*)\] x \[(.*)\]", c).groups()
    return a.strip(), b.strip()


def name_mesh(level, log):
    C, pts, dev_P, _, _ = L2.build(level)
    bg = C.background(S)
    H = C.hessian(bg); G = C.gauge_map(bg); M1 = C.M1
    els = [tuple(q) for q in (C.C1.P if hasattr(C, "C1") else C.P)[:120]]
    Dirr, eD, _ = F.irreps_bounded(els)
    LT = F.link_transports(C, bg); ST = F.site_transports(C)
    groups = all_groups(S, (1, 1, 1))
    byblock = {}
    for g in groups:
        byblock.setdefault(content_of(g["j"], g["r"], g["value"]), []).append(g)
    rows = []
    for (al, be), gs in byblock.items():
        t0 = time.time()
        Ea, _, _ = F.real_structure(Dirr[al]); Eb, _, _ = F.real_structure(Dirr[be])
        w = F.j_real_vector(Ea, Eb, Dirr[al].shape[1], Dirr[be].shape[1])
        V, _, vi = SW.frob_sparse(LT, C.nE, Dirr[al], Dirr[be], w, 0.0, 0.0)
        W, _, wi = SW.frob_sparse(ST, C.n, Dirr[al], Dirr[be], w, 0.0, 0.0)
        A, B, Cr, _, _, _ = SW.reduced(H, abs(H), M1, G, abs(G), V, W)
        Z = sla.null_space(Cr) if wi["m"] else np.eye(vi["m"])
        Ah, Bh = Z.T @ A @ Z, Z.T @ B @ Z
        lam, Y = sla.eigh(Ah, Bh)
        L = sum(g["m"] for g in gs)                                  # lines expected in this block below the cutoff
        YL = Y[:, :L]
        fields = np.hstack([SUP.image_fields(C, S, g["j"], g["vecs"], bg, nodes=24, how="eig")[0] for g in gs])
        a = V.T @ fields                                              # weight components
        Ua, sa, _ = np.linalg.svd(a, full_matrices=False)
        rank = int((sa > 1e-8 * sa[0]).sum())
        c = sla.solve(Bh, Z.T @ (B @ Ua[:, :L]))                      # B-orthogonal projection onto the slice
        c = c @ sla.inv(sla.sqrtm(c.T @ Bh @ c)).real
        cos = np.linalg.svd(YL.T @ Bh @ c, compute_uv=False)
        sin_max = float(math.sqrt(max(0.0, 1 - float(cos.min()) ** 2)))
        row = dict(block=f"{al}x{be}", smooth=[g["value"] for g in gs], groups=[(g["j"], g["r"]) for g in gs], lines=[float(x) for x in lam[:L]],
                   weight_rank=rank, expected_rank=L, sin_max=sin_max, named=bool(sin_max <= 0.05 and rank == L))
        rows.append(row)
        log(f"  {al}x{be}: smooth {[round(v, 4) for v in row['smooth']]} ({row['groups']}); lattice lines {[round(x, 6) for x in row['lines']]}; "
            f"weight rank {rank} (expected {L}); sin theta_max {sin_max:.6f} -> {'named' if row['named'] else 'NOT named'}; {time.time() - t0:.0f}s")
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
    log(f"S2: every line below {LAMBDA} named by overlap (sin <= 0.05, floating point): {allnamed}")
