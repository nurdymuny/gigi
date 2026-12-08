"""G0-F mechanism gates and G1 exactness gate for the FGW arm, on synthetic objects only (no competition data).
1 metrics: d_Omega, the spectrum structure C_q and the candidate structure C_c satisfy the metric axioms on random
  instances built by the same code paths used for real data.
2 relaxed triangle (q = 2): score(x, z) <= 2 (score(x, y) + score(y, z)) on random triples.
3 invariance: permuting nodes leaves the score unchanged (to 1e-9).
4 planted structure: a decoy with the true candidate's masses and weights but permuted class structure ties at
  alpha = 0 and ranks below the true candidate at alpha in {0.25, 0.5, 0.75}, in every trial.
5 planted mass: a decoy with shifted masses ranks below the true candidate at every alpha.
G1 exactness: on 60 small instances, the conditional-gradient value against the global optimum from SCIP (spatial
  branch and bound on the bilinear program): median excess <= 1% and 95th percentile <= 5% of the score spread.
Writes g0f-gates.json; exits non-zero if any gate fails."""
import json
import sys
from pathlib import Path

import numpy as np

import fgw_arm as G

HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(20261208)
ALPHAS = [0.25, 0.5, 0.75]
LIB = [m["mass"] for m in json.loads((HERE / "fgw-loss-library.json").read_text())["losses"]]


def is_metric(C, tol=1e-9):
    n = len(C)
    ok = np.allclose(C, C.T) and np.allclose(np.diag(C), 0) and (C[~np.eye(n, dtype=bool)] > 0).all()
    tri = (C[:, None, :] <= C[:, :, None] + C[None, :, :] + tol).all()
    return bool(ok and tri)


class Frag:
    def __init__(self, cuts, rounded):
        self.cuts, self.rounded = cuts, rounded


def synthetic_molecule(nb=10):
    """Fragments with cut sets over nb bonds and masses consistent with library losses along cuts."""
    root = rng.uniform(250, 420)
    frags = [Frag((), round(root, 3))]
    one = {}
    for b in range(nb):
        m = round(root - LIB[rng.integers(len(LIB))], 3)
        frags.append(Frag((b,), m)); one[b] = m
    for a in range(nb):
        for b in range(a + 1, nb):
            if rng.random() < 0.15:
                frags.append(Frag((a, b), round(one[a] - LIB[rng.integers(len(LIB))], 3)))
    return frags


def cand_from(frags, deltas=(1.007276,)):
    classes, H = G.class_hausdorff(frags)
    root_class = int(np.flatnonzero(classes == frags[0].rounded)[0])
    return G.candidate_object(classes, H, root_class, list(deltas), 1.007825), classes, H


def spectrum_from(frags, keep=0.7, noise=0.002, delta=1.007276):
    sel = [f for f in frags[1:] if rng.random() < keep]
    mz = np.array([f.rounded + delta for f in sel]) + rng.normal(0, noise, len(sel))
    return G.spectrum_object([dict(mz=mz, sqrt_i=rng.uniform(.2, 1, len(sel)))], {"[M+H]+": frags[0].rounded + delta}, LIB)


def main():
    out, ok = {}, True
    # 1 metrics
    mets = []
    for _ in range(10):
        f = synthetic_molecule(); c, _, H = cand_from(f); q = spectrum_from(f)
        mets += [is_metric(H), is_metric(c.C), is_metric(q.C)]
    xs = np.append(rng.uniform(50, 500, 30), np.nan)
    D = np.sqrt(G.feature_cost(xs, xs))
    mets.append(is_metric(D))
    g1 = all(mets)
    out["metrics"] = dict(checked=len(mets), all_metric=g1)
    # 2 relaxed triangle with factor 2 (q = 2)
    worst = 0.0
    objs = []
    for _ in range(6):
        f = synthetic_molecule(6); objs.append(cand_from(f)[0])
    for _ in range(40):
        a, b, c = (objs[i] for i in rng.choice(len(objs), 3, replace=False))
        for al in ALPHAS:
            lhs = G.fgw(a, c, al); rhs = 2 * (G.fgw(a, b, al) + G.fgw(b, c, al))
            worst = max(worst, lhs - rhs)
    g2 = worst <= 1e-9
    out["relaxed_triangle"] = dict(max_violation=worst, pass_=bool(g2))
    # 3 invariance
    inv = 0.0
    for _ in range(8):
        f = synthetic_molecule(); c, _, _ = cand_from(f); q = spectrum_from(f)
        p = rng.permutation(len(q.x) - 1); pp = np.append(p, len(q.x) - 1)
        q2 = G.SObject(q.x[pp], q.w[pp], q.C[np.ix_(pp, pp)])
        for al in [0.0] + ALPHAS:
            inv = max(inv, abs(G.fgw(q, c, al) - G.fgw(q2, c, al)))
    g3 = inv < 1e-9
    out["invariance"] = dict(max_change=inv, pass_=bool(g3))
    # 4 planted structure, 5 planted mass
    s4 = dict(trials=0, alpha0_ties=0, alpha_pos_true_first=0)
    s5 = dict(trials=0, all_alpha_true_first=0)
    for _ in range(30):
        f = synthetic_molecule(); true, classes, H = cand_from(f); q = spectrum_from(f, keep=0.8)
        perm = rng.permutation(len(classes))
        Hd = H[np.ix_(perm, perm)]
        root_class = int(np.flatnonzero(classes == f[0].rounded)[0])
        decoy_s = G.candidate_object(classes, Hd, root_class, [1.007276], 1.007825)
        shifted = [Frag(x.cuts, round(x.rounded + rng.choice([-1, 1]) * rng.uniform(0.05, 2), 3)) if i else x for i, x in enumerate(f)]
        decoy_m = cand_from(shifted)[0]
        s4["trials"] += 1
        s4["alpha0_ties"] += int(abs(G.fgw(q, true, 0) - G.fgw(q, decoy_s, 0)) < 1e-12)
        s4["alpha_pos_true_first"] += int(all(G.fgw(q, true, a) < G.fgw(q, decoy_s, a) for a in ALPHAS))
        s5["trials"] += 1
        s5["all_alpha_true_first"] += int(all(G.fgw(q, true, a) < G.fgw(q, decoy_m, a) for a in [0.0] + ALPHAS))
    g4 = s4["alpha0_ties"] == s4["trials"] and s4["alpha_pos_true_first"] == s4["trials"]
    g5 = s5["all_alpha_true_first"] == s5["trials"]
    out["planted_structure"] = dict(**s4, pass_=bool(g4))
    out["planted_mass"] = dict(**s5, pass_=bool(g5))
    # G1 exactness against SCIP's global optimum
    from pyscipopt import Model, quicksum
    excess, spreads = [], []
    for inst in range(60):
        f = synthetic_molecule(3)
        f = f[:4] if len(f) > 4 else f
        c, _, _ = cand_from(f)
        q = spectrum_from(f, keep=1.0)
        # keep instances small: at most 5 x 5 nodes plus voids
        if len(q.x) > 6:
            idx = np.append(np.arange(5), len(q.x) - 1); w = q.w[idx]; w = w / w.sum()
            q = G.SObject(q.x[idx], w, q.C[np.ix_(idx, idx)])
        if len(c.x) > 8:
            idx = np.append(np.arange(7), len(c.x) - 1); w = c.w[idx]; w = w / w.sum()
            c = G.SObject(c.x[idx], w, c.C[np.ix_(idx, idx)])
        al = ALPHAS[inst % 3]
        M = G.feature_cost(q.x, c.x)
        n, m = len(q.x), len(c.x)
        L = (q.C[:, :, None, None] - c.C[None, None, :, :]) ** 2
        mod = Model(); mod.hideOutput(); mod.setParam("limits/time", 60); mod.setParam("limits/gap", 1e-7)
        T = {(i, j): mod.addVar(lb=0, ub=1) for i in range(n) for j in range(m)}
        for i in range(n):
            mod.addCons(quicksum(T[i, j] for j in range(m)) == q.w[i])
        for j in range(m):
            mod.addCons(quicksum(T[i, j] for i in range(n)) == c.w[j])
        z = mod.addVar(lb=-1e6, ub=1e6)
        mod.addCons(z >= (1 - al) * quicksum(M[i, j] * T[i, j] for i in range(n) for j in range(m))
                    + al * quicksum(L[i, k, j, l] * T[i, j] * T[k, l] for i in range(n) for j in range(m)
                                    for k in range(n) for l in range(m) if L[i, k, j, l] > 0))
        mod.setObjective(z, "minimize"); mod.optimize()
        exact = mod.getObjVal() if mod.getStatus() == "optimal" else None
        fw = G.fgw(q, c, al) ** 2
        if exact is not None:
            excess.append(max(fw - exact, 0.0))
            spreads.append(fw)
    excess = np.array(excess); scale = np.median(spreads) if spreads else 1.0
    g6 = len(excess) >= 40 and np.median(excess) <= 0.01 * scale and np.quantile(excess, 0.95) <= 0.05 * scale
    out["G1_exactness"] = dict(solved_exactly=int(len(excess)), median_excess=float(np.median(excess)) if len(excess) else None,
                               p95_excess=float(np.quantile(excess, 0.95)) if len(excess) else None, scale=float(scale), pass_=bool(g6))
    out["all_pass"] = bool(g1 and g2 and g3 and g4 and g5 and g6)
    (HERE / "g0f-gates.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))
    sys.exit(0 if out["all_pass"] else 1)


if __name__ == "__main__":
    main()
