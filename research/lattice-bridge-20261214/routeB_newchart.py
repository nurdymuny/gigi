"""Route B certification in the replacement chart (route-B registration, section "16 December, later: certification
moves to the replacement chart"). The chart and its basis bounds are those of the reduced-basis review
(research/lattice-reduced-basis-20261216/: SPEC.md and the verifier basis_budget.py, copied unchanged from
docs/lattice-bridge-paper at 5c469506). For one mesh and one scheme (wilson, b or c):

  1. the replacement chart for every block, recomputed here with the verifier's own functions and gates (the proposals
     are SVDs and can differ across libraries): character ranks, Gram defects, and basis distances between the exact
     lift and the comparison lift;
  2. the comparison lift evaluated in floating point, with a bound on that evaluation (per orbit, in Frobenius norm;
     orbits have disjoint supports, so the chart bound is the largest orbit bound);
  3. the scheme's operators with their bounds: the sweep's for Wilson; midpoint-radius for (b) and (c);
  4. the reduced pencils A = V^T H V, B = V^T M V, C = W^T G^T M V, with every error term: rounding of the reduction,
     the operators, and the basis distance;
  5. a verified bordered inertia at each count cutoff and at each line-enclosure endpoint. Q are the floating
     eigenvectors of K. The congruence Q^T K Q is bounded rigorously, rounding included. Then Sylvester's law (Q is
     nonsingular) and Weyl give the signs. A nonsingular K also proves that the gauge constraint has full rank, so the
     count is #neg(K) - rank C. The reduced mass B is checked positive definite the same way.

Conditional, like the chart, on the exact group action on the prescribed mesh incidence.
usage: python3.11 routeB_newchart.py OUT.json LEVEL SCHEME      (LEVEL 1 or 2w; SCHEME wilson, b or c)
"""
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from flint import ctx

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "lattice-reduced-basis-20261216"))
import basis_budget as BB                   # noqa: E402
import routeB_m2_cert as CE                 # noqa: E402
import routeB_m2c_cert as CC                # noqa: E402
import stageD_level2 as L2                  # noqa: E402
import stageD_square1 as D                  # noqa: E402
import stageD_square1b as Q                 # noqa: E402
import stageD_sweep as SW                   # noqa: E402
import sweep_frob as F                      # noqa: E402
import sweep_irreps as IR                   # noqa: E402
from mpmath import iv                       # noqa: E402

UR = 2.0 ** -53
LAMBDA = 19.5
DELTAS = (1e-6, 1e-5, 1e-4, 1e-3)
nb = D.norm2_bound
gam = CE.gam


# ------------------------------------------------------------------ 1-2. the replacement chart and its floating lift
def chart_with_templates(orbits, Da, Db, E, dD, dB, archived):
    """basis_budget.chart, keeping each orbit's template so that the lift can be evaluated."""
    BB.require(len(orbits) == len(archived), "orbit count differs from archive")
    out = []
    for i, (o, expected) in enumerate(zip(orbits, archived, strict=True)):
        Dst = np.array([np.kron(Da[a], Db[b]) for a, b, _ in o["stab"]])
        Bst = np.array([B_ for _, _, B_ in o["stab"]])
        rank = BB.character_rank(Dst, Bst, dD, dB)
        BB.require(rank == expected, f"orbit {i}: rank {rank} differs from archive {expected}")
        T = BB.propose(Dst, Bst, E, rank)
        out.append((o, T, BB.check_orbit(T, Dst, Bst, E, len(o["trans"]), dD, dB)))
    return out


def lift(orbit_list, N, Da, Db, E):
    """Floating comparison lift (sparse, 3N x copies), its evaluation bound (operator norm), and the copy count."""
    w, _ = BB.seed(E)
    d = len(w)
    rows, cols, vals = [], [], []
    col, eps = 0, 0.0
    g = gam(8 * d + 40)
    for o, T, _ in orbit_list:
        r = T.shape[0]
        if r == 0:
            continue
        n = len(o["trans"])
        s = math.sqrt(d / n)
        aT = np.abs(T)
        err2 = 0.0
        for e in sorted(o["trans"]):
            a, b, Bm = o["trans"][e]
            Dg = np.kron(Da[a], Db[b])
            x = np.einsum("ab,ib->ia", Bm, T @ (Dg.conj().T @ w)) * s          # (r, 3)
            P = np.einsum("ab,ib->ia", np.abs(Bm), aT @ (np.abs(Dg).T @ np.abs(w))) * s
            err2 += float(((g * P * (1 + 1e-12)) ** 2).sum())
            for i in range(r):
                for k in range(3):
                    rows.append(3 * int(e) + k); cols.append(col + i); vals.append(float(x[i, k].real))
        eps = max(eps, math.sqrt(err2) * (1 + 1e-12))
        col += r
    V = sp.csr_matrix((vals, (rows, cols)), shape=(3 * N, col))
    return V, eps, col


def block_charts(C, Dirr, LT, ST, archive, a, b, dBlink, dBsite):
    da, db = Dirr[a].shape[1], Dirr[b].shape[1]
    d = da * db
    e1, e2 = 2 * da * BB.arb(BB.ENTRY), 2 * db * BB.arb(BB.ENTRY)
    dD = e1 + e2 + e1 * e2 + d * (64 * BB.U + BB.TINY)
    E = np.kron(IR.real_structure(a), IR.real_structure(b))
    key = f"{a}x{b}"
    link = chart_with_templates(LT, Dirr[a], Dirr[b], E, dD, dBlink, archive[key]["link_mult"])
    site = chart_with_templates(ST, Dirr[a], Dirr[b], E, dD, dBsite, archive[key]["gauge_mult"])
    V, epsV, m = lift(link, C.nE, Dirr[a], Dirr[b], E)
    W, epsW, g = lift(site, C.n, Dirr[a], Dirr[b], E)
    BB.require(m == archive[key]["link_copies"] and g == archive[key]["gauge_copies"], f"{key}: copies differ from archive")
    dV = max((s["distance"] for _, _, s in link), default=0.0)
    dW = max((s["distance"] for _, _, s in site), default=0.0)
    gV = max((s["gram"] for _, _, s in link), default=0.0)
    gW = max((s["gram"] for _, _, s in site), default=0.0)
    return dict(V=V, W=W, m=m, g=g, d=d, epsV=epsV, epsW=epsW, deltaV=dV, deltaW=dW, gramV=gV, gramW=gW)


# ------------------------------------------------------------------ 3. operators
def operators(C, pts, bg, dev_P, dev_U, scheme, cache, log):
    """(H, M, G) floating, with norm bounds and operator-error bounds in 2-norm."""
    G = C.gauge_map(bg)
    dG, _ = Q.gauge_error(C, dev_U)
    if scheme == "wilson":
        dev_s1, dev_s2, _, _ = L2.weight_devs(C, pts)
        H = C.hessian(bg)
        dH, _, _ = Q.hess_error(C, bg, dev_U, dev_s2)
        M = sp.diags(C.M1).tocsr()
        dM = dev_s1
    else:
        if cache.exists():
            z = np.load(cache, allow_pickle=False)
            H = sp.csr_matrix((z["H_data"], z["H_indices"], z["H_indptr"]), shape=tuple(z["shape"]))
            Hr = sp.csr_matrix((z["Hr_data"], z["Hr_indices"], z["Hr_indptr"]), shape=tuple(z["shape"]))
            M = sp.csr_matrix((z["M_data"], z["M_indices"], z["M_indptr"]), shape=tuple(z["shape"]))
            Mr = sp.csr_matrix((z["Mr_data"], z["Mr_indices"], z["Mr_indptr"]), shape=tuple(z["shape"]))
            log(f"operators read from {cache.name}")
        else:
            if scheme == "b":
                O = CE.mr_build(C, bg, dev_P, dev_U, log=log); H, Hr = O["HWb"], O["HWbr"]
            else:
                O = CC.mr_build_c(C, bg, dev_P, dev_U, log=log); H, Hr = O["HWc"], O["HWcr"]
            M, Mr = O["M1W"], O["M1Wr"]
            arrs = {"shape": np.array(H.shape)}
            for nm, X in (("H", H), ("Hr", Hr), ("M", M), ("Mr", Mr)):
                X = X.tocsr()
                arrs[nm + "_data"], arrs[nm + "_indices"], arrs[nm + "_indptr"] = X.data, X.indices, X.indptr
            np.savez(cache, **arrs)
            log(f"operators saved to {cache.name}")
        dH, dM = nb(Hr), nb(Mr)
    return dict(H=H.tocsr(), M=M.tocsr(), G=G.tocsr(), dH=float(dH), dM=float(dM), dG=float(dG),
                nH=nb(abs(H)), nM=nb(abs(M)), nG=nb(abs(G)))


# ------------------------------------------------------------------ 5. verified inertia
def verified_inertia(K, epsK):
    """Signs of the eigenvalues of every symmetric K_exact with ||K_exact - K||_2 <= epsK, when certified."""
    n = K.shape[0]
    mu, Qm = np.linalg.eigh(K)
    aQ = np.abs(Qm)
    Fm = Qm.T @ (K @ Qm)
    rF = gam(2 * n + 4) * nb(aQ.T @ (np.abs(K) @ aQ))                     # rounding of the two products
    Em = Fm - np.diag(mu)
    rE = nb(np.abs(Em)) + 2 * UR * (float(np.abs(np.diag(Fm)).max()) + float(np.abs(mu).max()))
    N = Qm.T @ Qm - np.eye(n)
    rN = nb(np.abs(N)) + gam(n + 4) * nb(aQ.T @ aQ) + UR
    if not rN < 0.5:
        return dict(certified=False, reason="eigenvectors not certified nonsingular", neg=int((mu < 0).sum()))
    radius = (rF + rE + (1 + rN) * epsK) * (1 + 1e-10)
    mabs = float(np.abs(mu).min())
    return dict(certified=bool(mabs > radius), neg=int((mu < 0).sum()), pos=int((mu > 0).sum()), min_abs=mabs,
                radius=radius, margin=mabs / radius)


def bordered(Pn, sigma):
    """Verified count of pencil eigenvalues below sigma on the slice: #neg(K) - g, with K certified nonsingular."""
    A, Bm, Cr, g = Pn["A"], Pn["B"], Pn["C"], Pn["g"]
    S = A - sigma * Bm
    K = np.block([[S, Cr.T], [Cr, np.zeros((g, g))]]) if g else S
    form = UR * nb(np.abs(S) + 2 * abs(sigma) * np.abs(Bm))                   # rounding of A - sigma B
    epsK = (Pn["eA"] + abs(sigma) * Pn["eB"] + 2 * Pn["eC"] + form) * (1 + 1e-10)
    r = verified_inertia(K, epsK)
    r.update(sigma=float(sigma), count=r["neg"] - g, epsK=epsK)
    return r


def enclose(Pn, lam):
    out = []
    for k, l in enumerate(lam):
        if l >= LAMBDA:
            break
        prev_mid = 0.5 * (lam[k - 1] + l) if k > 0 else -math.inf
        next_mid = 0.5 * (l + lam[k + 1]) if k + 1 < len(lam) else math.inf
        best = None
        for d in DELTAS:
            lo_pt, hi_pt = max(l - d, prev_mid), min(l + d, next_mid)
            lo, hi = bordered(Pn, lo_pt), bordered(Pn, hi_pt)
            ok = lo["certified"] and hi["certified"] and lo["count"] <= k and hi["count"] >= k + 1
            best = dict(line=float(l), lo=float(lo_pt), hi=float(hi_pt), half_width=d, certified=bool(ok),
                        counts=[lo["count"], hi["count"]], margins=[lo.get("margin"), hi.get("margin")])
            if ok:
                break
        out.append(best)
    return out


def main(out_path, level, scheme):
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    ctx.prec = 128
    C, pts, dev_P, _, _ = L2.build(level)
    bg = C.background(L2.S)
    dev_U = Q.dev_from_intervals(bg["U"], Q.u0_intervals(C, pts))
    Dirr = BB.inspect_inputs(C, pts, bg, F, IR, Q, iv)                       # the review's input gates
    LT, ST = F.link_transports(C, bg), F.site_transports(C)
    BB.validate_partition(LT, C.nE); BB.validate_partition(ST, C.n)
    eta = 4 * BB.arb(BB.ENTRY)
    dBsite = 2 * eta + eta ** 2 + 4096 * BB.U
    dBlink = (1 + dBsite) ** 3 - 1 + 4096 * BB.U
    archive = {r["block"]: r for r in json.load(open(HERE / f"stageD_sweep_level{level}.json"))["blocks"]}
    cache = Path.home() / "kaggle-qcc" / "runs" / f"routeB_ops_{scheme}_level{level}.npz"
    O = operators(C, pts, bg, dev_P, dev_U, scheme, cache, log)
    log(f"level {level}, scheme {scheme}: inputs points {dev_P:.1e}, U {dev_U:.1e}; ||H|| <= {O['nH']:.3e}, ||dH|| <= {O['dH']:.2e}; "
        f"||M|| <= {O['nM']:.3e}, ||dM|| <= {O['dM']:.2e}; ||G|| <= {O['nG']:.3e}, ||dG|| <= {O['dG']:.2e}")
    pred, sig = SW.smooth_predictions()
    kOp = CE.nnz_rows(O["H"]) + CE.nnz_rows(O["M"]) + CE.nnz_rows(O["G"].T) + 64
    Ha, Ma, Ga = abs(O["H"]), abs(O["M"]), abs(O["G"])
    res, weighted = [], {"link": 0, "site": 0}
    for a in IR.NAMES:
        for b in IR.NAMES:
            if (a in IR.SPINORIAL) != (b in IR.SPINORIAL):
                continue
            tb = time.time()
            ch = block_charts(C, Dirr, LT, ST, archive, a, b, dBlink, dBsite)
            weighted["link"] += ch["d"] * ch["m"]; weighted["site"] += ch["d"] * ch["g"]
            p_ = sorted(pred.get((a, b), []))
            pc = [sum(1 for v in p_ if v < s_) for s_ in sig]
            row = dict(block=f"{a}x{b}", copies=ch["m"], gauge_copies=ch["g"], smooth=p_, predicted_counts=pc,
                       chart={k: ch[k] for k in ("epsV", "epsW", "deltaV", "deltaW", "gramV", "gramW")})
            if ch["m"] == 0:
                row.update(counts=[0] * len(sig), certified=True, match=all(c == 0 for c in pc), enclosures=[])
                res.append(row)
                continue
            V, W = ch["V"], ch["W"]
            DV, DW = ch["deltaV"] + ch["epsV"], ch["deltaW"] + ch["epsW"]
            v, w = math.sqrt(1 + ch["gramV"]), math.sqrt(1 + ch["gramW"])
            vb, wb = v + DV, w + DW
            A, Bm, Cr, aA, aB, aC = CE.reduced_mass(O["H"], Ha, O["M"], Ma, O["G"], Ga, V, W)
            k1 = CE.nnz_cols(V) + CE.nnz_cols(W) + kOp
            nH, nM, nG, dH, dM, dG = O["nH"], O["nM"], O["nG"], O["dH"], O["dM"], O["dG"]
            eA = (gam(k1) * nb(aA) + UR * nb(np.abs(A)) + vb ** 2 * dH + (nH + dH) * (2 * v + DV) * DV) * (1 + 1e-9)
            eB = (gam(k1) * nb(aB) + UR * nb(np.abs(Bm)) + vb ** 2 * dM + (nM + dM) * (2 * v + DV) * DV) * (1 + 1e-9)
            eC = ((gam(k1) * nb(aC) if ch["g"] else 0.0) + wb * vb * (dG * nM + nG * dM + dG * dM)
                  + (nG + dG) * (nM + dM) * (DW * v + (w + DW) * DV)) * (1 + 1e-9)
            Pn = dict(A=A, B=Bm, C=Cr, g=ch["g"], eA=eA, eB=eB, eC=eC)
            mass = verified_inertia(Bm, eB)
            lam = CE.lines_of(dict(A=A, Bm=Bm, Cr=Cr, gm=ch["g"]))
            cs = [bordered(Pn, s_) for s_ in sig]
            row.update(errors=dict(eA=eA, eB=eB, eC=eC, DV=DV, DW=DW),
                       mass_positive=bool(mass["certified"] and mass["neg"] == 0),
                       lines=[float(x) for x in lam[lam < LAMBDA + 5]], counts=[c["count"] for c in cs],
                       certified=bool(all(c["certified"] for c in cs) and mass["certified"] and mass["neg"] == 0),
                       match=[c["count"] for c in cs] == pc,
                       min_margin=min(c.get("margin", 0.0) for c in cs), enclosures=enclose(Pn, lam),
                       seconds=time.time() - tb)
            res.append(row)
            log(f"{a}x{b}: copies {ch['m']}/{ch['g']}; chart dV {ch['deltaV']:.1e} + eval {ch['epsV']:.1e}; eA {eA:.1e}; counts "
                f"{row['counts']} vs {pc}, certified {row['certified']} (min margin {row['min_margin']:.1e}); enclosures "
                f"{[(round(e['line'], 6), e['half_width'], e['certified']) for e in row['enclosures']]}; {row['seconds']:.0f}s")
            json.dump(dict(level=str(level), scheme=scheme, sigma=sig, blocks=res), open(out_path, "w"), indent=1, default=float)
    BB.require(len(res) == 41, "not 41 blocks")
    BB.require(weighted == {"link": 3 * C.nE, "site": 3 * C.n}, f"weighted dimensions {weighted}")
    gate = all(r["match"] and r["certified"] for r in res)
    encl = all(e["certified"] for r in res for e in r["enclosures"])
    log(f"{scheme} on level {level}, replacement chart: certified counts equal the smooth counts in every block: {gate}; "
        f"every line below {LAMBDA} enclosed: {encl}; weighted dimensions {weighted}")
    json.dump(dict(level=str(level), scheme=scheme, sigma=sig, blocks=res, gate=gate, enclosures_certified=encl,
                   weighted_dimensions=weighted, verifier_sha256=hashlib.sha256((HERE.parent / "lattice-reduced-basis-20261216" /
                                                                                  "basis_budget.py").read_bytes()).hexdigest(),
                   operators={k: O[k] for k in ("nH", "dH", "nM", "dM", "nG", "dG")},
                   scope="conditional on the exact group action on the prescribed mesh incidence",
                   seconds=time.time() - t0), open(out_path, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if sys.argv[2] == "2w" else int(sys.argv[2]), sys.argv[3])
