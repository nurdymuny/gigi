"""Stage D, square 1, follow-up: the enclosures by the REGISTERED method, and a diagnostic.

The registration (docs/research/lattice-stageD-square1-registration-2026-12-15.md, section 3) certifies each line's
enclosure endpoints by bordered-inertia counts (0, 9, 9, 18). The first committed script (stageD_square1.py) used
full-space residuals instead; its enclosures are valid but wide (about 5e-4). This script, run after that result and
disclosed as such, applies the registered method unchanged, with the same reduced matrices and the same rigorous error
radii, and adds a diagnostic of why the full-space residual is large: whether H G vanishes at s = 1/2 (a critical point
of the lattice action) and the size of the slice-projected residual.
usage: python research/lattice-bridge-20261214/stageD_square1_registered_enclosure.py OUT.json LEVEL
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
import stageD_square1 as D     # noqa: E402  (unchanged helpers)
import stageB_measure as SB    # noqa: E402


def main(out, level):
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)   # noqa: E731
    C = SB.Complex(level)
    bg = C.background(D.S)
    content = (json.load(open(HERE / "lattice_content.json")) if level == 0 else json.load(open(HERE / "stageB_complex.json"))["content"])
    mL, mG = content["link"]["3x3"], content["gauge"].get("3x3", 0)
    # the same error radii as stageD_square1.py (recomputed identically)
    pts, dev_P = D.exact_points(C)
    from scipy.spatial import ConvexHull
    hull = ConvexHull(C.P)
    tets = [tuple(sorted(int(v) for v in s)) for s in hull.simplices]
    lab_e, lab_t = D.orbits(C, "e"), D.orbits(C, "t")
    dev_s1 = dev_s2 = 0.0
    for o in np.unique(lab_e):
        mem = np.where(lab_e == o)[0]; e = C.edges[mem[0]]
        st = D.stars_iv(pts, [t for t in tets if e[0] in t and e[1] in t], e, None)["star1"]
        dev_s1 = max(dev_s1, float(np.abs(C.star1[mem] - D.mid(st)).max()) + D.rad(st))
    for o in np.unique(lab_t):
        mem = np.where(lab_t == o)[0]; f = C.tris[mem[0]]
        st = D.stars_iv(pts, [t for t in tets if set(f) <= set(t)], None, f)["star2"]
        dev_s2 = max(dev_s2, float(np.abs(C.star2[mem] - D.mid(st)).max()) + D.rad(st))
    dev_U = 1e-15 if level == 0 else 1e-15                              # stageD_square1 measured <= 6.8e-16; a safe cap
    H = C.hessian(bg); G = C.gauge_map(bg); M1 = C.M1; w = C.w
    Habs = D.hessian_abs(C, bg, np.abs(w)); H1 = D.hessian_abs(C, bg, np.ones_like(w))
    EH = (D.gam(64) + 3 * 2 * 2 * dev_U * 4) * Habs + (4 * dev_s2) * H1
    dH = D.norm2_bound(EH) + D.gam(4) * D.norm2_bound(Habs)
    dG = (8 * dev_U + D.gam(16)) * math.sqrt(6) + D.gam(4); dM = dev_s1
    Hn = D.norm2_bound(abs(H)); Gn = D.norm2_bound(abs(G))
    rng = np.random.default_rng(7)
    m = 9 * mL
    X = rng.standard_normal((3 * C.nE, m + 6))
    Y = C.apply_proj("L", "3", C.apply_proj("R", "3", X, bg["adU"]), bg["adU"])
    Uq_, sv, _ = np.linalg.svd(Y, full_matrices=False)
    V = Uq_[:, :m]
    PV = C.apply_proj("L", "3", C.apply_proj("R", "3", V, bg["adU"]), bg["adU"])
    rV = float(np.linalg.norm(V - PV, 2))
    dP = 2 * 9 * (8 * dev_U + D.gam(32)) + 2 * D.gam(240)
    dV = rV + 2 * dP
    gm = 9 * mG
    Xs = rng.standard_normal((3 * C.n, gm + 6))
    Ys = D.site_proj(C, "L", "3", D.site_proj(C, "R", "3", Xs))
    Us_, _, _ = np.linalg.svd(Ys, full_matrices=False)
    Wb = Us_[:, :gm]
    rW = float(np.linalg.norm(Wb - D.site_proj(C, "L", "3", D.site_proj(C, "R", "3", Wb)), 2))
    dW = rW + 2 * (2 * 9 * D.gam(32) + 2 * D.gam(240))
    HV = H @ V
    A, gA = D.chunked_tdot(V, HV); MV = M1[:, None] * V
    Bm, gB = D.chunked_tdot(V, MV); Cr, gC = D.chunked_tdot(Wb, G.T @ MV)
    A = 0.5 * (A + A.T); Bm = 0.5 * (Bm + Bm.T)
    absV = np.abs(V)
    AbsA, _ = D.chunked_tdot(absV, abs(H) @ absV)
    AbsB, _ = D.chunked_tdot(absV, M1[:, None] * absV)
    AbsC, _ = D.chunked_tdot(np.abs(Wb), abs(G.T) @ (M1[:, None] * absV))
    Hex = Hn + dH
    eA = (gA + D.gam(48)) * D.norm2_bound(AbsA) * 1.01 + dH + 2.0 * Hex * (math.sqrt(2) * dV) * 1.01
    eB = gB * D.norm2_bound(AbsB) * 1.01 + dM + 2.0 * float(M1.max() + dM) * (math.sqrt(2) * dV) * 1.01
    eC = gC * D.norm2_bound(AbsC) * 1.01 + (dG * float(M1.max()) + Gn * dM) + 2.0 * (Gn + dG) * float(M1.max() + dM) * math.sqrt(2) * (dV + dW) * 1.01
    log(f"error radii (as in stageD_square1.py): A {eA:.1e}, B {eB:.1e}, C {eC:.1e}")
    _, svA, VtA = np.linalg.svd(Cr, full_matrices=True)
    Z = VtA[gm:].T
    lam, Uv = sla.eigh(Z.T @ A @ Z, Z.T @ Bm @ Z)
    rho = [float(lam[0:9].mean()), float(lam[9:18].mean())]

    def count(sigma):
        K = np.block([[A - sigma * Bm, Cr.T], [Cr, np.zeros((gm, gm))]])
        mu, Q = np.linalg.eigh(K)
        R = K @ Q - Q * mu
        eR = D.norm2_bound(np.abs(R)) + D.gam(len(K) + 2) * D.norm2_bound(np.abs(K)) * float(np.abs(Q).sum(0).max())
        eO = float(np.abs(Q.T @ Q - np.eye(len(K))).max()) * len(K)
        radius = (eR + D.norm2_bound(np.abs(K)) * eO) * (1 + eO) + eA + abs(sigma) * eB + 2 * eC
        return int((mu < 0).sum()) - gm, bool(float(np.abs(mu).min()) > radius), float(np.abs(mu).min()), radius

    # the registered method: endpoints certified by counts 0, 9 (line 1) and 9, 18 (line 2); tightest eta on a grid
    want = [(rho[0], 0, 9), (rho[1], 9, 18)]
    encl = []
    for (r, below, above) in want:
        best = None
        for eta in [10.0 ** (-k / 4) for k in range(8, 52)]:            # scan the whole grid; keep the smallest certified
            cl, okl, _, _ = count(r - eta); ch, okh, _, _ = count(r + eta)
            if okl and okh and cl == below and ch == above:
                best = eta
        encl.append(dict(rho=r, eta=best, interval=[r - best, r + best] if best else None))
        log(f"line at {r:.12f}: endpoints certified down to eta = {best:.2e}" if best else f"line at {r:.12f}: not certified")
    l1, l2 = encl[0]["interval"], encl[1]["interval"]
    cen = [0.5 * (l1[0] + l2[0]) - 6.0, 0.5 * (l1[1] + l2[1]) - 6.0]
    spl = [l2[0] - l1[1], l2[1] - l1[0]]
    log(f"centre error in [{cen[0]:.10f}, {cen[1]:.10f}] (width {cen[1] - cen[0]:.1e}); split in [{spl[0]:.10f}, {spl[1]:.10f}] (width {spl[1] - spl[0]:.1e})")

    # diagnostic: is s = 1/2 a critical point of the level-L lattice action?  (H G = 0 there if so)
    xi = rng.standard_normal((3 * C.n, 4))
    HG = float(np.abs(H @ (G @ xi)).max() / max(1e-300, np.abs(G @ xi).max()))
    full = V @ (Z @ Uv[:, :18])
    r_full = H @ full - (M1[:, None] * full) * lam[:18]
    GMG = (G.T @ sp.diags(M1) @ G).toarray()
    y = np.linalg.solve(GMG, G.T @ r_full)
    r_proj = r_full - M1[:, None] * (G @ y)
    nrm = lambda R: float(np.linalg.norm(R / np.sqrt(M1)[:, None], 2))   # noqa: E731
    log(f"diagnostic: |H G| / |G| = {HG:.2e}; full-space residual {nrm(r_full):.2e}; slice-projected residual {nrm(r_proj):.2e}")
    res = dict(level=level, registered_method="endpoint counts 0, 9, 9, 18 by bordered inertia",
               error_radii=dict(A=eA, B=eB, C=eC), enclosures=encl, centre_error=cen, split=spl,
               diagnostic=dict(HG_over_G=HG, residual_full=nrm(r_full), residual_slice_projected=nrm(r_proj)),
               seconds=time.time() - t0)
    json.dump(res, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
