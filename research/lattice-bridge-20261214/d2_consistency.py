"""D2 (registered: docs/research/lattice-D2-consistency-registration-2026-12-15.md): strong and weak consistency residuals
of the transported smooth 3x3 doublet (eigenvalue 6 at s = 1/2) on level 0, level 1, V2 and V2w, and the observed orders.
Everything is computed in the 3x3 w-weight subspace (Frobenius basis) and its gauge slice, where by equivariance the
residual of the whole isotypic image is represented exactly. Floating point; a measurement, not a certificate.
usage: python3.11 d2_consistency.py OUT.json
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
import stageB_measure as SB                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402
import stageD_square1_supplement as SUP     # noqa: E402
import sweep_frob as F                      # noqa: E402
import identify as ID                       # noqa: E402

S = 0.5
K_WEAK = 20


def mesh(name):
    if name in ("0", "1"):
        C = SB.Complex(int(name))
    else:
        C = L2.ComplexV2(L2.ALPHA_V2W if name == "2w" else None)
    E = np.array(C.edges)
    h = float(np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E[:, 0]], C.P[E[:, 1]]), -1, 1)).max())
    return C, h


def residuals(C, log):
    bg = C.background(S)
    H = C.hessian(bg); G = C.gauge_map(bg); M1 = C.M1
    els = [tuple(q) for q in (C.C1.P if hasattr(C, "C1") else C.P)[:120]]
    Dirr, _, _ = F.irreps_bounded(els)
    Ea, _, _ = F.real_structure(Dirr["3"])
    w = F.j_real_vector(Ea, Ea, 3, 3)
    LT = F.link_transports(C, bg); ST = F.site_transports(C)
    V, _, vi = F.frob_basis(LT, C.nE, Dirr["3"], Dirr["3"], w, 0.0, 0.0)
    W, _, wi = F.frob_basis(ST, C.n, Dirr["3"], Dirr["3"], w, 0.0, 0.0)
    A = V.T @ (H @ V); A = 0.5 * (A + A.T)
    B = V.T @ (M1[:, None] * V); B = 0.5 * (B + B.T)
    Cr = W.T @ (G.T @ (M1[:, None] * V)) if wi["m"] else np.zeros((0, vi["m"]))
    Z = sla.null_space(Cr) if wi["m"] else np.eye(vi["m"])
    Ah, Bh = Z.T @ A @ Z, Z.T @ B @ Z
    # the transported smooth doublet, its weight component, in slice coordinates
    grp = [g for g in ID.smooth_groups(S, (1, 1, 1)) if g["j"] == 2 and abs(g["r"] - 1) < 1e-9][0]
    Mt, _ = SUP.image_fields(C, S, 2, grp["vecs"], bg, nodes=24, how="eig")
    a = V.T @ Mt                                                    # weight components (orthogonal projection onto span V)
    U, sv, _ = np.linalg.svd(a, full_matrices=False)
    a2 = U[:, :2]                                                   # the doublet's weight component: rank 2
    c = Z.T @ a2                                                    # slice coordinates (M1-orthogonal projection below)
    c = sla.solve(Bh, Z.T @ (B @ a2))                               # the B-orthogonal projection onto the slice
    c = c @ sla.inv(sla.sqrtm(c.T @ Bh @ c)).real                    # B-orthonormal
    rho = Ah @ c - 6.0 * (Bh @ c)
    Bm12 = sla.inv(sla.sqrtm(Bh)).real
    eps_s = float(np.linalg.svd(Bm12 @ rho, compute_uv=False)[0])
    rq = np.linalg.eigvalsh(0.5 * (c.T @ Ah @ c + (c.T @ Ah @ c).T)) - 6.0   # amendment 1: Rayleigh-quotient consistency
    lam, Y = sla.eigh(Ah, Bh)                                       # B-orthonormal eigenvectors
    eps_w = float(np.linalg.svd(Y[:, :K_WEAK].T @ rho, compute_uv=False)[0])
    log(f"  weight copies {vi['m']} link / {wi['m']} gauge; doublet weight rank {int((sv > 1e-8 * sv[0]).sum())} "
        f"(sigma {np.round(sv[:3], 6).tolist()}); lowest lines {np.round(lam[:2], 6).tolist()}")
    return eps_s, eps_w, [float(x) for x in lam[:2]], [float(x) for x in rq]


if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    rows = []
    for name in ("0", "1", "2", "2w"):
        C, h = mesh(name)
        es, ew, lines, rq = residuals(C, log)
        rows.append(dict(mesh=name, h=h, strong=es, weak=ew, lines=lines, links=C.nE, rayleigh=rq, rayleigh_max=max(abs(x) for x in rq)))
        log(f"mesh {name}: {C.nE} links, h = {h:.5f}: strong residual {es:.4e}, weak residual {ew:.4e}; "
            f"Rayleigh quotient of the transported doublet minus 6: {[round(x, 6) for x in rq]}")
    by = {r["mesh"]: r for r in rows}
    for a, b in (("0", "1"), ("1", "2w"), ("1", "2"), ("0", "2w")):
        ra, rb = by[a], by[b]
        lh = math.log(ra["h"] / rb["h"])
        ps, pw = math.log(ra["strong"] / rb["strong"]) / lh, math.log(ra["weak"] / rb["weak"]) / lh
        pr = math.log(ra["rayleigh_max"] / rb["rayleigh_max"]) / lh
        log(f"order {a} -> {b}: strong p_s = {ps:.2f}, weak p_w = {pw:.2f}, Rayleigh p_R = {pr:.2f} (h ratio {ra['h'] / rb['h']:.3f})")
        by[f"{a}->{b}"] = dict(p_strong=ps, p_weak=pw, p_rayleigh=pr)
    json.dump(dict(rows=rows, orders={k: v for k, v in by.items() if "->" in k}), open(sys.argv[1], "w"), indent=1)
