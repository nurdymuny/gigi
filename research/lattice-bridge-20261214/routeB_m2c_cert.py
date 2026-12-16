"""Route B, variant (c) certification (registration amendment 2; (c) adopted 16 December): rigorous operator bounds for
variant (c)'s M1W, KW and CW by midpoint-radius arithmetic through the whole quadrature, then certified bordered-inertia
counts at the sweep's sigmas in every block and certified enclosures of every line below 19.5.

The rule's binary64 points and weights are part of the scheme, so they are exact. The Whitney forms' values at the rule's
points are computed exactly in rational arithmetic from those binary64 points and rounded, with the rounding as their
radius. Everything else (the inputs within dev_P and dev_U, every floating operation) is carried as in routeB_m2_cert.
Enclosures: half-widths 1e-6, 1e-5, 1e-4, 1e-3 (the smallest that certifies); neighbouring lines share the midpoint
between them, so close pairs are enclosed one line at a time.
usage: python3.11 routeB_m2c_cert.py OUT.json LEVEL
"""
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_m2c as MC                     # noqa: E402
import routeB_m2_cert as CE                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402
import stageD_square1 as D                  # noqa: E402
import stageD_square1b as Q                 # noqa: E402
import stageD_square1_supplement as SUP     # noqa: E402
import stageD_sweep as SW                   # noqa: E402
import sweep_frob as F                      # noqa: E402
import sweep_irreps as IR                   # noqa: E402

from routeB_m2_cert import MR, ein, div, sqrt, stack, gam, UR, SAFE  # noqa: E402

PAIRS, TRIPLES = MC.PAIRS, MC.TRIPLES
LAMBDA = 19.5
DELTAS = (1e-6, 1e-5, 1e-4, 1e-3)


def up(fr):
    """A float >= |fr| for a nonnegative Fraction."""
    f = float(fr)
    return f if Fraction(f) >= fr else math.nextafter(f, math.inf)


def mr_const(exact):
    """An MR constant from an array of Fractions: midpoint the correctly rounded float, radius the rounding (rounded up)."""
    ex = np.asarray(exact, dtype=object)
    m = np.vectorize(float, otypes=[float])(ex)
    r = np.vectorize(lambda e, mm: up(abs(Fraction(mm) - e)), otypes=[float])(ex, m)
    return MR(m, r)


def exact_forms():
    DLx = [[Fraction(int(v)) for v in row] for row in MC.DL]

    def cross(a, b):
        return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    out = []
    for lam_f in MC.RULE[0]:
        lam = [Fraction(float(v)) for v in lam_f]
        Wp = [[lam[i] * DLx[j][a] - lam[j] * DLx[i][a] for a in range(3)] for i, j in PAIRS]
        Wf = []
        for i, j, k in TRIPLES:
            t1, t2, t3 = cross(DLx[j], DLx[k]), cross(DLx[k], DLx[i]), cross(DLx[i], DLx[j])
            Wf.append([2 * (lam[i] * t1[a] + lam[j] * t2[a] + lam[k] * t3[a]) for a in range(3)])
        Cx = [[cross(Wp[p], Wp[q]) for q in range(6)] for p in range(6)]
        out.append((mr_const(Wp), mr_const(Wf), mr_const(Cx)))
    return out


def inv3(G):
    """Adjugate over determinant of a batch of 3x3 MR matrices; returns (inverse, determinant)."""
    def g(i, j):
        return G[:, i, j]
    cof = {}
    for i in range(3):
        for j in range(3):
            r1, r2 = [k for k in range(3) if k != i]
            c1, c2 = [k for k in range(3) if k != j]
            mn = CE.mul(g(r1, c1), g(r2, c2)) - CE.mul(g(r1, c2), g(r2, c1))
            cof[(i, j)] = mn if (i + j) % 2 == 0 else -mn
    det = CE.mul(g(0, 0), cof[(0, 0)]) + CE.mul(g(0, 1), cof[(0, 1)]) + CE.mul(g(0, 2), cof[(0, 2)])
    inv = stack([stack([div(cof[(j, i)], det) for j in range(3)], 1) for i in range(3)], 1)
    return inv, det


def bcast(a, shape_tail):
    """Give an MR of shape (nT,) trailing singleton axes."""
    ext = (slice(None),) + (None,) * shape_tail
    return MR(a.m[ext], a.r[ext])


def mr_metric_masses(Pm, dev_P, T, forms):
    X = MR(Pm[T], dev_P)
    nT = len(T)
    E = X[:, 1:] - MR(np.broadcast_to(X.m[:, :1], X.m[:, 1:].shape), np.broadcast_to(X.r[:, :1], X.m[:, 1:].shape))   # (nT,3,4)
    Gam = ein("tka,tla->tkl", E, E)
    M1 = MR(np.zeros((nT, 6, 6))); M2_ = MR(np.zeros((nT, 4, 4))); I = MR(np.zeros((nT, 4, 6, 6))); vol = MR(np.zeros(nT))
    one = MR(np.ones(nT))
    for (lam_f, wq), (Wp, Wf, Cx) in zip(zip(*MC.RULE), forms):
        x = ein("v,tva->ta", MR(np.asarray(lam_f, float)), X)
        r2 = ein("ta,ta->t", x, x)
        r = sqrt(r2)
        xh = div(x, bcast(r, 1))
        c = ein("tka,ta->tk", E, xh)
        G = div(Gam - ein("tk,tl->tkl", c, c), bcast(r2, 2))
        Gi, det = inv3(G)
        sd = sqrt(det)
        w = MR(np.array(float(wq)))
        sdw = ein("t,->t", sd, w)
        isdw = ein("t,->t", div(one, sd), w)
        M1 = M1 + ein("pa,tab,qb,t->tpq", Wp, Gi, Wp, sdw)
        GW = ein("tab,fb->tfa", G, Wf)
        M2_ = M2_ + ein("tfa,ha,t->tfh", GW, Wf, isdw)
        I = I + ein("tfa,pqa,t->tfpq", GW, Cx, isdw)
        vol = vol + sdw
    return M1.div_int(6), M2_.div_int(6), I.div_int(6), vol.div_int(6)


def mr_build_c(C, bg, dev_P, dev_U, chunk=6000, log=print):
    rA = (4 * dev_U + 2 * dev_U ** 2 + 2 * gam(20) * (1 + 4 * dev_U)) * SAFE
    forms = exact_forms()
    T = MC.M2.tets_of(C)
    n3 = 3 * C.nE
    out = {k: sp.csr_matrix((n3, n3)) for k in ("M1W", "KW", "CW", "M1Wr", "KWr", "CWr")}
    vol_m = vol_r = 0.0
    trmin = 1.0
    nch = 0
    for c0 in range(0, len(T), chunk):
        Tc = T[c0:c0 + chunk]
        M1t, M2t, It, vol = mr_metric_masses(C.P, dev_P, Tc, forms)
        vol_m += float(vol.m.sum()); vol_r += float(vol.r.sum())
        eidx, A = CE.mr_frames(C, bg["adU"], rA, Tc)
        Ul = MC.M2.local_U(bg["U"], eidx)
        for a, b, c in TRIPLES:
            trmin = min(trmin, float((0.5 * np.einsum("taa->t", Ul[:, a, b] @ Ul[:, b, c] @ Ul[:, c, a]).real).min()))
        B1, BK, BC_ = CE.mr_averages(M1t, M2t, It, A)
        for name, B in (("M1W", B1), ("KW", BK), ("CW", BC_)):
            Mm, Mr = CE.mr_assemble(B, eidx, C.nE)
            out[name] = out[name] + Mm; out[name + "r"] = out[name + "r"] + Mr
        nch += 1
        log(f"  midpoint-radius build (c): tetrahedra {c0 + len(Tc)} of {len(T)}")
    assert trmin > 0.5, trmin
    for name in ("M1W", "KW", "CW"):
        out[name + "r"] = (out[name + "r"] + (nch * UR) * abs(out[name])) * SAFE
    out["HWc"] = (out["KW"] + out["CW"]).tocsr()
    out["HWcr"] = ((out["KWr"] + out["CWr"]) * SAFE + UR * abs(out["HWc"])).tocsr()
    out.update(rA=rA, half_trace_min=trmin, volume=vol_m, volume_radius=vol_r * (1 + 1e-9))
    return out


def enclose(P, lam, below=LAMBDA):
    out = []
    for k, l in enumerate(lam):
        if l >= below:
            break
        prev_mid = 0.5 * (lam[k - 1] + l) if k > 0 else -math.inf
        next_mid = 0.5 * (l + lam[k + 1]) if k + 1 < len(lam) else math.inf
        best = None
        for d in DELTAS:
            a, b = max(l - d, prev_mid), min(l + d, next_mid)
            lo, hi = SUP.count_detail(P, a), SUP.count_detail(P, b)
            ok = lo["certified"] and hi["certified"] and lo["count"] <= k and hi["count"] >= k + 1
            best = dict(line=float(l), lo=float(a), hi=float(b), half_width=d, certified=bool(ok), counts=[lo["count"], hi["count"]],
                        margins=[lo["min_abs_eig"] / lo["radius"], hi["min_abs_eig"] / hi["radius"]])
            if ok:
                break
        out.append(best)
    return out


def main(out_path, level):
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    C, pts, dev_P, _, _ = L2.build(level)
    bg = C.background(L2.S)
    dev_U = Q.dev_from_intervals(bg["U"], Q.u0_intervals(C, pts))
    log(f"level {level}: inputs: points {dev_P:.1e}, U {dev_U:.1e}")
    O = mr_build_c(C, bg, dev_P, dev_U, log=log)
    Of = MC.build_c(C, bg)
    agree = {k: float(abs(O[k] - Of[k]).max() / abs(Of[k]).max()) for k in ("M1W", "KW", "CW")}
    nb = D.norm2_bound
    dM, dH = nb(O["M1Wr"]), nb(O["HWcr"])
    nM, nH = nb(abs(O["M1W"])), nb(abs(O["HWc"]))
    log(f"operators: midpoint vs floating build {agree}; |M1W| <= {nM:.3e}, ||dM1W|| <= {dM:.2e}; |HWc| <= {nH:.3e}, "
        f"||dHWc|| <= {dH:.2e}; pulled-back volume {O['volume']:.10f} +- {O['volume_radius']:.1e}; min 1/2 tr W0 {O['half_trace_min']:.6f}")
    G = C.gauge_map(bg)
    dG, _ = Q.gauge_error(C, dev_U)
    _, _, eps_B, eps_Bs, _ = Q.rep_errors(dev_U, dev_P)
    Gabs = abs(G); Gn = nb(Gabs)
    els = [tuple(q) for q in C.C1.P[:120]] if hasattr(C, "C1") else [tuple(q) for q in C.P[:120]]
    Dirr, eD, _ = F.irreps_bounded(els)
    LT = F.link_transports(C, bg); ST = F.site_transports(C)
    pred, sig = SW.smooth_predictions()
    Ma, HA = abs(O["M1W"]), abs(O["HWc"])
    kOp = CE.nnz_rows(O["HWc"]) + CE.nnz_rows(O["M1W"]) + CE.nnz_rows(G.T) + 64
    blocks = [(a, b) for a in IR.NAMES for b in IR.NAMES if (a in IR.SPINORIAL) == (b in IR.SPINORIAL)]
    res = []
    for al, be in blocks:
        tb = time.time()
        Ea, _, _ = F.real_structure(Dirr[al]); Eb, _, _ = F.real_structure(Dirr[be])
        w = F.j_real_vector(Ea, Eb, Dirr[al].shape[1], Dirr[be].shape[1])
        e2 = max(eD[al], eD[be])
        V, dVe, vi = SW.frob_sparse(LT, C.nE, Dirr[al], Dirr[be], w, eps_B, e2)
        W, dWe, wi = SW.frob_sparse(ST, C.n, Dirr[al], Dirr[be], w, eps_Bs, e2)
        m, g = vi["m"], wi["m"]
        p_ = sorted(pred.get((al, be), []))
        pc = [sum(1 for v in p_ if v < s_) for s_ in sig]
        row = dict(block=f"{al}x{be}", copies=m, gauge_copies=g, smooth=p_, predicted_counts=pc)
        if m == 0:
            row.update(c_counts=[0] * len(sig), c_certified=True, c_match=all(c == 0 for c in pc))
            res.append(row)
            continue
        V = V.tocsr(); W = W.tocsr()
        dV = math.sqrt(vi["nnz"]) * dVe; dW = math.sqrt(max(wi["nnz"], 1)) * dWe
        k1 = CE.nnz_cols(V) + CE.nnz_cols(W) + kOp
        A, Bm, Cr, aA, aB, aC = CE.reduced_mass(O["HWc"], HA, O["M1W"], Ma, G, Gabs, V, W)
        eA = (gam(k1) * nb(aA) + dH + 2.0 * (nH + dH) * math.sqrt(2) * dV) * 1.01
        eB = (gam(k1) * nb(aB) + dM + 2.0 * (nM + dM) * math.sqrt(2) * dV) * 1.01
        eC = ((gam(k1) * nb(aC) if g else 0.0) + dG * nM + Gn * dM + 2.0 * (Gn + dG) * (nM + dM) * math.sqrt(2) * (dV + dW)) * 1.01
        P = CE.problem(A, Bm, Cr, g, eA, eB, eC)
        lam = CE.lines_of(P)
        cs = [SUP.count_detail(P, s_) for s_ in sig]
        row.update(c_lines=[float(x) for x in lam[lam < LAMBDA + 5]], c_counts=[c["count"] for c in cs],
                   c_certified=all(c["certified"] for c in cs), c_match=[c["count"] for c in cs] == pc,
                   c_min_margin=min(c["min_abs_eig"] / c["radius"] for c in cs), c_errors=dict(eA=eA, eB=eB, eC=eC, dV=dV, dW=dW),
                   c_enclosures=enclose(P, lam), seconds=time.time() - tb)
        res.append(row)
        log(f"{al}x{be}: copies {m}/{g}; (c) counts {row['c_counts']} vs {pc}, certified {row['c_certified']}, min margin "
            f"{row['c_min_margin']:.1e}; enclosures {[(round(e['line'], 6), e['half_width'], e['certified']) for e in row['c_enclosures']]}; "
            f"{row['seconds']:.0f}s")
        json.dump(dict(level=str(level), sigma=sig, blocks=res), open(out_path, "w"), indent=1, default=float)
    gate = all(r["c_match"] and r["c_certified"] for r in res)
    encl = all(e["certified"] for r in res for e in r.get("c_enclosures", []))
    log(f"M2 gate (variant (c)): certified counts equal the smooth prediction in every block: {gate}; every line below "
        f"{LAMBDA} enclosed: {encl}")
    json.dump(dict(level=str(level), sigma=sig, blocks=res, M2_gate=gate, enclosures_certified=encl,
                   inputs=dict(dev_P=dev_P, dev_U=dev_U),
                   operators=dict(agree_midpoint_floating=agree, norm_M1W=nM, dM1W=dM, norm_HWc=nH, dHWc=dH, ad_radius=O["rA"],
                                  half_trace_min=O["half_trace_min"], volume=O["volume"], volume_radius=O["volume_radius"]),
                   seconds=time.time() - t0), open(out_path, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if sys.argv[2] == "2w" else int(sys.argv[2]))
