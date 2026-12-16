"""Stage D, the all-blocks sweep (registration: docs/research/lattice-stageD-sweep-registration-2026-12-15.md).
Every admissible block alpha (x) beta of Gamma = 2I x 2I on one mesh, at the restricted midpoint s = 1/2:
  weight bases by Frobenius reciprocity (sweep_frob), orthonormal per orbit (disjoint supports, so a sparse basis);
  reduced A = V^T H V, B = V^T M1 V, C = W^T G^T M1 V with the level-2 error terms (rounding, operator, basis);
  certified bordered-inertia counts at the floor -3, at the smooth gap midpoints below the cutoff, and at 19.5;
  each against the smooth prediction (one line per cluster in each block of its content).
usage: python3.11 stageD_sweep.py OUT LEVEL      (LEVEL 1 or 2w)
"""
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageD_level2 as L2                 # noqa: E402
import stageD_square1 as D                 # noqa: E402
import stageD_square1b as Q                # noqa: E402
import stageD_square1_supplement as SUP    # noqa: E402
import sweep_frob as F                     # noqa: E402
import sweep_irreps as IR                  # noqa: E402

LAMBDA = 19.5
FLOOR = -3.0
gam, nb, UR = D.gam, D.norm2_bound, D.UR


def smooth_predictions():
    sm = json.load(open(HERE / "smooth_round.json"))["spectra"]["0.50"]
    lines = {}
    for c in sm:
        L_, R_ = re.match(r"\[(.*)\] x \[(.*)\]", c["content"]).groups()
        for a in [x.strip() for x in L_.split("+")]:
            for b in [x.strip() for x in R_.split("+")]:
                lines.setdefault((a, b), []).append(round(float(c["value"]), 9))
    vals = sorted({round(float(c["value"]), 9) for c in sm})                # distinct levels: gaps between distinct values
    sig = [FLOOR] + [0.5 * (x + y) for x, y in zip(vals, vals[1:]) if 0.5 * (x + y) < LAMBDA] + [LAMBDA]
    return lines, sorted(set(sig))


def frob_sparse(orbits, N, Da, Db, w, eps_B, eD, tol=1e-9):
    """As sweep_frob.frob_basis, orthonormalised per orbit; returns a sparse V (N3 x m), the per-entry bound, and info."""
    da, db = Da.shape[1], Db.shape[1]; d = da * db
    blocks, dmax, mult = [], 0.0, []
    for orb in orbits:
        rows = [np.kron(np.kron(Da[a], Db[b]).T, np.eye(3)) - np.kron(np.eye(d), B) for a, b, B in orb["stab"]]
        Mx = np.vstack(rows)
        _, s, Vh = np.linalg.svd(Mx)
        k = int((s < tol * max(1.0, s[0])).sum())
        chi = sum(np.conj(np.trace(np.kron(Da[a], Db[b]))) * np.trace(B) for a, b, B in orb["stab"]) / len(orb["stab"])
        assert abs(chi - round(chi.real)) < 1e-6 and k == int(round(chi.real)), (k, chi)
        mult.append(k)
        if k == 0:
            continue
        Ts = [Vh[-1 - i].conj().reshape(3, d, order="F") for i in range(k)]
        res = max(float(np.abs(T @ np.kron(Da[a], Db[b]) - B @ T).max()) for T in Ts for a, b, B in orb["stab"])
        links = np.array(sorted(orb["trans"]))
        Xc = np.zeros((3 * len(links), k), complex)
        for r, e in enumerate(links):
            a, b, B = orb["trans"][int(e)]
            v = np.kron(Da[a], Db[b]).conj().T @ w
            for i, T in enumerate(Ts):
                Xc[3 * r:3 * r + 3, i] = B @ (T @ v)
        X = np.hstack([Xc.real, Xc.imag])
        U_, sv, Wt = np.linalg.svd(X, full_matrices=False)
        assert sv[k - 1] > 1e-8 * sv[0] and (len(sv) == k or sv[k] < 1e-8 * sv[0]), (k, sv[k - 1:k + 1])
        T2 = Wt[:k].T / sv[:k]
        Vo = X @ T2
        dT = res + math.sqrt(3) * eps_B + 2 * d * eD
        dent = math.sqrt(3) * (dT + eps_B + 2 * d * eD) * math.sqrt(d) + gam(6 * d)
        dmax = max(dmax, float(np.abs(T2).sum(0).max()) * dent + gam(X.shape[1] + 2) * float((np.abs(X) @ np.abs(T2)).max()))
        rows_idx = (3 * links[:, None] + np.arange(3)[None]).ravel()
        blocks.append((rows_idx, Vo))
    m = sum(mult)
    if m == 0:
        return sp.csc_matrix((3 * N, 0)), 0.0, dict(mult=mult, m=0, nnz=0)
    data, ri, ci, col = [], [], [], 0
    for rows_idx, Vo in blocks:
        kk = Vo.shape[1]
        ri.append(np.repeat(rows_idx, kk)); ci.append(np.tile(np.arange(col, col + kk), len(rows_idx))); data.append(Vo.ravel())
        col += kk
    V = sp.csc_matrix((np.concatenate(data), (np.concatenate(ri), np.concatenate(ci))), shape=(3 * N, m))
    return V, dmax, dict(mult=mult, m=m, nnz=int(V.nnz))


def reduced(H, Habs, M1, G, Gabs, V, W, chunk=64):
    """V^T H V, V^T M1 V, W^T G^T M1 V and the matching products of absolute values, in column chunks."""
    m = V.shape[1]; g = W.shape[1]
    A = np.zeros((m, m)); Bm = np.zeros((m, m)); Cr = np.zeros((g, m))
    aA = np.zeros((m, m)); aB = np.zeros((m, m)); aC = np.zeros((g, m))
    aV, aW = abs(V), abs(W)
    Vt, aVt = V.T.tocsr(), aV.T.tocsr()
    for c0 in range(0, m, chunk):
        Vc = V[:, c0:c0 + chunk].toarray(); aVc = np.abs(Vc)
        HVc = H @ Vc; MVc = M1[:, None] * Vc
        A[:, c0:c0 + chunk] = Vt @ HVc; Bm[:, c0:c0 + chunk] = Vt @ MVc
        aA[:, c0:c0 + chunk] = aVt @ (Habs @ aVc); aB[:, c0:c0 + chunk] = aVt @ (M1[:, None] * aVc)
        if g:
            GtMV = G.T @ MVc
            Cr[:, c0:c0 + chunk] = W.T @ GtMV
            aC[:, c0:c0 + chunk] = aW.T @ (Gabs.T @ (M1[:, None] * aVc))
    return 0.5 * (A + A.T), 0.5 * (Bm + Bm.T), Cr, aA, aB, aC


def block(C, H, Habs, Hn, dH, M1, dM, G, Gabs, Gn, dG, LT, ST, Dirr, eD, al, be, eps_B, eps_Bs, sig, pred, log):
    t0 = time.time()
    Ea, _, _ = F.real_structure(Dirr[al]); Eb, _, _ = F.real_structure(Dirr[be])
    w = F.j_real_vector(Ea, Eb, Dirr[al].shape[1], Dirr[be].shape[1])
    e2 = max(eD[al], eD[be])
    V, dVe, vi = frob_sparse(LT, C.nE, Dirr[al], Dirr[be], w, eps_B, e2)
    W, dWe, wi = frob_sparse(ST, C.n, Dirr[al], Dirr[be], w, eps_Bs, e2)
    m, g = vi["m"], wi["m"]
    out = dict(block=f"{al}x{be}", link_copies=m, gauge_copies=g, link_mult=vi["mult"], gauge_mult=wi["mult"])
    if m == 0:
        out.update(counts=[dict(sigma=s_, count=0, certified=True, radius=0.0) for s_ in sig], lines=[], note="no link copies")
        return out
    dV = math.sqrt(vi["nnz"]) * dVe                                   # a 2-norm bound from the per-entry bound
    dW = math.sqrt(max(wi["nnz"], 1)) * dWe
    A, Bm, Cr, aA, aB, aC = reduced(H, Habs, M1, G, Gabs, V, W)
    kA = 3 * int(max(np.diff(V.indptr).max(), 1)) + 64                  # dot-product lengths, generously
    Hex = Hn + dH
    eA = (gam(kA) * nb(aA) + dH + 2.0 * Hex * math.sqrt(2) * dV) * 1.01
    eB = (gam(kA) * nb(aB) + dM + 2.0 * float(M1.max() + dM) * math.sqrt(2) * dV) * 1.01
    eC = ((gam(kA) * nb(aC) if g else 0.0) + dG * float(M1.max()) + Gn * dM
          + 2.0 * (Gn + dG) * float(M1.max() + dM) * math.sqrt(2) * (dV + dW)) * 1.01
    # invariance controls (floating): the reduced space must be (numerically) invariant
    Vd = V[:, :min(m, 8)].toarray()
    HVd = H @ Vd
    inv = float(np.linalg.norm(HVd - V @ (V.T @ HVd)) / max(np.linalg.norm(HVd), 1e-300))
    if g:
        sC = np.linalg.svd(Cr, compute_uv=False)
        indep = bool(len(sC) == g and sC[-1] > 10 * eC)
        Z = sla.null_space(Cr) if g < m else np.zeros((m, 0))
    else:
        sC, indep, Z = np.array([]), True, np.eye(m)
    lam = sla.eigh(Z.T @ A @ Z, Z.T @ Bm @ Z, eigvals_only=True) if Z.shape[1] else np.array([])
    P = dict(A=A, Bm=Bm, Cr=Cr, gm=g, eA=eA, eB=eB, eC=eC)
    counts = [SUP.count_detail(P, s_) for s_ in sig]
    pc = [sum(1 for v in pred if v < s_) for s_ in sig]
    ok = all(c["certified"] and c["count"] == p for c, p in zip(counts, pc))
    out.update(dV=dV, dW=dW, eA=eA, eB=eB, eC=eC, invariance=inv, constraints_independent=indep,
               constraint_smin=float(sC[-1]) if len(sC) else None,
               lines=[float(x) for x in lam[lam < LAMBDA + 5]], predicted_lines=sorted(pred),
               counts=[dict(sigma=c["sigma"], count=c["count"], certified=c["certified"], min_abs_eig=c["min_abs_eig"],
                            radius=c["radius"], predicted=p) for c, p in zip(counts, pc)],
               counts_match=ok, seconds=time.time() - t0)
    log(f"{al}x{be}: copies {m} link / {g} gauge; invariance {inv:.1e}; eA {eA:.1e}; lines below {LAMBDA + 5:g}: "
        f"{[round(x, 5) for x in out['lines']]} (smooth {sorted(pred)}); counts "
        f"{[c['count'] for c in counts]} vs predicted {pc}, all certified {all(c['certified'] for c in counts)} -> "
        f"{'MATCH' if ok else 'MISMATCH'}; {time.time() - t0:.0f}s")
    return out


def main(out_path, level):
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    C, pts, dev_P, _, _ = L2.build(level)
    dev_s1, dev_s2, n_lo, n_to = L2.weight_devs(C, pts)
    bg = C.background(L2.S)
    dev_U = Q.dev_from_intervals(bg["U"], Q.u0_intervals(C, pts))
    H = C.hessian(bg); G = C.gauge_map(bg); M1 = C.M1
    dH, Habs, _ = Q.hess_error(C, bg, dev_U, dev_s2)
    dG, _ = Q.gauge_error(C, dev_U)
    _, _, eps_B, eps_Bs, eps_M = Q.rep_errors(dev_U, dev_P)
    Habs = abs(H); Gabs = abs(G); Hn, Gn = nb(Habs), nb(Gabs)
    log(f"level {level}: {C.n} points, {C.nE} links; inputs: points {dev_P:.1e}, *1 {dev_s1:.1e}, *2 {dev_s2:.1e}, U0 {dev_U:.1e}; "
        f"||H|| <= {Hn:.3e}, ||dH|| {dH:.1e}")
    els = [tuple(q) for q in C.C1.P[:120]] if hasattr(C, "C1") else [tuple(q) for q in C.P[:120]]
    Dirr, eD, _ = F.irreps_bounded(els)
    LT = F.link_transports(C, bg); ST = F.site_transports(C)
    log(f"{len(LT)} link orbits, {len(ST)} site orbits; irreps' largest a priori error {max(eD.values()):.1e}")
    pred, sig = smooth_predictions()
    log(f"counts at sigma = {[round(s_, 3) for s_ in sig]}")
    names = IR.NAMES
    blocks = [(a, b) for a in names for b in names if (a in IR.SPINORIAL) == (b in IR.SPINORIAL)]
    assert len(blocks) == 41
    res = []
    for a, b in blocks:
        r = block(C, H, Habs, Hn, dH, M1, dev_s1, G, Gabs, Gn, dG, LT, ST, Dirr, eD, a, b, eps_B, eps_Bs, sig,
                  pred.get((a, b), []), log)
        res.append(r)
        json.dump(dict(level=str(level), sigma=sig, blocks=res), open(out_path, "w"), indent=1, default=float)
    S1 = all(r.get("counts_match", True) for r in res)
    tot = sum(r["link_copies"] for r in res)
    log(f"S1: counts equal the smooth prediction in every block, all certified: {S1}; link copies over the 41 blocks "
        f"weighted by d_a d_b: {sum(r['link_copies'] * Dirr[r['block'].split('x')[0]].shape[1] * Dirr[r['block'].split('x')[1]].shape[1] for r in res)} "
        f"(link space {3 * C.nE})")
    json.dump(dict(level=str(level), sigma=sig, blocks=res, S1=S1, seconds=time.time() - t0), open(out_path, "w"), indent=1,
              default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if sys.argv[2] == "2w" else int(sys.argv[2]))
