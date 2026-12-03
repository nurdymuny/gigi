"""The lattice hand-off. Registration: docs/research/the-lattice-hand-off-prereg-2026-12-02.md (committed first).
Scan of the symmetric circle h^s, s in (0,10); hand-offs of the slice floor between gauge-blind and non-blind
components; gauge-fixed edges s(alpha) against the predicted -c/(alpha Delta_S'). Writes handoff.json."""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lattice as LT  # noqa: E402

ALPHAS = [1, 4, 16, 64, 128]
EDGE_ALPHAS = [16, 32, 64, 128]
GRID = [round(0.05 * k, 10) for k in range(1, 200)]
_L = None


def lat():
    global _L
    if _L is None:
        _L = LT.Lattice()
    return _L


def blocks(s):
    L = lat(); U = L.background(s)
    g, H = LT.grad_hess(L, U); G = LT.gauge_map(L, U)
    comps, _ = LT.isotypic(L, U, np.random.default_rng(20261202))
    B = np.hstack([c["vecs"] for c in comps if c["blind"]])
    Bc = np.hstack([c["vecs"] for c in comps if not c["blind"]])
    return dict(s=s, g=g, H=H, G=G, B=B, Bc=Bc, comps=comps)


def blind_floor(d):
    M = d["B"].T @ d["H"] @ d["B"]
    w, v = np.linalg.eigh(0.5 * (M + M.T))
    return w[0], d["B"] @ v[:, 0]


def safe_svd(M):
    """full SVD; falls back to the slower gesvd driver if gesdd fails to converge"""
    import scipy.linalg as sl
    try:
        return np.linalg.svd(M, full_matrices=True)
    except np.linalg.LinAlgError:
        return sl.svd(M, full_matrices=True, lapack_driver="gesvd")


def kerGstar(d):
    if "P" not in d:
        Uu, sv, _ = safe_svd(d["G"])
        r = int(np.sum(sv > 1e-10 * sv.max()))
        d["P"], d["Q"] = Uu[:, r:], Uu[:, :r]
    return d["P"], d["Q"]


def nonblind_slice(d):
    """slice on the non-blind components: span(Bc) meets ker G*. Because G* is equivariant, ker G* splits over the
    components, so the intersection is the eigenvalue-1 space of Bc^T P P^T Bc (a symmetric eigenproblem)."""
    assert np.isfinite(d["H"]).all() and np.isfinite(d["G"]).all(), d["s"]
    P, _ = kerGstar(d)
    W = d["Bc"].T @ P
    ev, ec = np.linalg.eigh(W @ W.T)
    keep = ev > 0.5
    d["split_dev"] = float(max(np.abs(ev[keep] - 1).max(initial=0), np.abs(ev[~keep]).max(initial=0)))
    Pnb = d["Bc"] @ ec[:, keep]
    Sn = Pnb.T @ d["H"] @ Pnb
    w, v = np.linalg.eigh(0.5 * (Sn + Sn.T))
    return w, Pnb @ v


def nonblind_A(d, al):
    A = d["H"] + al * d["G"] @ d["G"].T
    M = d["Bc"].T @ A @ d["Bc"]
    return float(np.linalg.eigvalsh(0.5 * (M + M.T))[0])


def comp_dim_of(d, v):
    best = max(d["comps"], key=lambda c: np.linalg.norm(c["vecs"].T @ v))
    return best["dim"], best["blind"]


def grid_point(s):
    d = blocks(s)
    lb, vb = blind_floor(d)
    w, V = nonblind_slice(d)
    rec = dict(s=s, grad=float(np.linalg.norm(d["g"])), lam_B=float(lb), lam_R=float(w[0]),
               blind_dim=comp_dim_of(d, vb)[0], rival_dim=comp_dim_of(d, V[:, 0])[0], split_dev=d["split_dev"],
               n_blind=int(d["B"].shape[1]))
    for al in ALPHAS:
        rec[f"nbA_{al}"] = nonblind_A(d, al)
    return rec


def delta_S(s):
    d = blocks(s); lb, _ = blind_floor(d); w, _ = nonblind_slice(d)
    return float(w[0] - lb)


def delta_A(s, al):
    d = blocks(s); lb, _ = blind_floor(d)
    return nonblind_A(d, al) - float(lb)


def predict(sh):
    d = blocks(sh)
    w, V = nonblind_slice(d)
    lam = w[0]; mult = [i for i in range(len(w)) if abs(w[i] - lam) < 1e-7 * max(1, abs(lam))]
    Vm = V[:, mult]
    _, Q = kerGstar(d)
    K = Q.T @ d["G"] @ d["G"].T @ Q
    C = Vm.T @ d["H"] @ Q
    Mc = -C @ np.linalg.solve(K, C.T)
    c = float(np.linalg.eigvalsh(0.5 * (Mc + Mc.T)).min())
    h = 1e-5
    dD = (delta_S(sh + h) - delta_S(sh - h)) / (2 * h)
    return dict(c=c, dDelta=dD, multiplicity=len(mult), grad=float(np.linalg.norm(d["g"])),
                predicted_shift_coeff=-c / dD if dD != 0 else None)


def main():
    os.environ.setdefault("OMP_NUM_THREADS", "2")
    with Pool(int(os.environ.get("NPROC", "5"))) as pool:
        rows = pool.map(grid_point, GRID)
    out = dict(registration="docs/research/the-lattice-hand-off-prereg-2026-12-02.md", grid=rows)
    print("scan done", flush=True)
    # H1 nesting on the grid
    def blind_floor_set(key):
        return {r["s"] for r in rows if r[key] >= r["lam_B"] - 1e-8 * max(1, abs(r["lam_B"]))}
    sets = {al: blind_floor_set(f"nbA_{al}") for al in ALPHAS}
    sets["S"] = blind_floor_set("lam_R")
    order = ALPHAS + ["S"]
    viol = []
    for a, b in zip(order, order[1:]):
        extra = sets[a] - sets[b]
        viol += [(a, b, s) for s in extra]
    out["H1"] = dict(violations=viol, pass_=not viol,
                     sizes={str(k): len(v) for k, v in sets.items()})
    print("H1", out["H1"]["pass_"], out["H1"]["sizes"], flush=True)
    # hand-offs
    D = [r["lam_R"] - r["lam_B"] for r in rows]
    brackets = [(rows[i]["s"], rows[i + 1]["s"]) for i in range(len(rows) - 1) if D[i] * D[i + 1] < 0]
    out["H0"] = dict(n=len(brackets), brackets=brackets, min_Delta=float(min(D)), pass_=bool(brackets))
    print("H0", out["H0"], flush=True)
    hos = []
    for (a, b) in brackets:
        sh = brentq(delta_S, a, b, xtol=1e-10)
        pr = predict(sh)
        rec = dict(s_h=sh, **pr, edges={})
        print("hand-off", sh, pr, flush=True)
        for al in EDGE_ALPHAS + [1, 4]:
            lo, hi = sh - 0.05, sh + 0.05
            fl, fh = delta_A(lo, al), delta_A(hi, al)
            if fl * fh >= 0:
                rec["edges"][str(al)] = None; continue
            se = brentq(lambda s: delta_A(s, al), lo, hi, xtol=1e-11)
            d = blocks(se); lb, _ = blind_floor(d)
            Afloor = float(np.linalg.eigvalsh(d["H"] + al * d["G"] @ d["G"].T)[0])
            rec["edges"][str(al)] = dict(s=se, shift=se - sh, floor_A=Afloor, lam_B=float(lb),
                                         H4_rel=abs(Afloor - lb) / max(1, abs(lb)))
            print("  alpha", al, rec["edges"][str(al)], flush=True)
        e64, e128 = rec["edges"].get("64"), rec["edges"].get("128")
        if e64 and e128:
            rich = 2 * 128 * e128["shift"] - 64 * e64["shift"]
            rec["richardson"] = rich
            crit = pr["grad"] <= 1e-8
            if crit:
                rec["H3"] = bool(abs(e128["shift"]) <= 1e-8)
            else:
                pc = pr["predicted_shift_coeff"]
                # inward: the edge moves toward where Delta_S > 0 (the blind band)
                inward = np.sign(e128["shift"]) == np.sign(pr["dDelta"])
                rec["H2"] = bool(abs(rich - pc) <= 0.02 * abs(pc) and inward)
                rec["H2_rel"] = abs(rich - pc) / abs(pc)
        rec["H4"] = all(e is None or e["H4_rel"] <= 1e-10 for e in rec["edges"].values())
        hos.append(rec)
    out["handoffs"] = hos
    out["summary"] = dict(H0=out["H0"]["pass_"], H1=out["H1"]["pass_"],
                          H2=all(h.get("H2", True) for h in hos), H3=all(h.get("H3", True) for h in hos),
                          H4=all(h["H4"] for h in hos))
    print("SUMMARY", out["summary"], flush=True)
    (HERE / "handoff.json").write_text(json.dumps(out, indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
