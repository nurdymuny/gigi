"""G0-T mechanism gates for the exact structural arm (tlb_arm.py), on synthetic objects only (no competition data).
1 W1 exactness: the interval W1 equals scipy.stats.wasserstein_distance on every node pair of random objects (1e-10).
2 pseudometric: on computed values, symmetry, score(X, X) = 0 and the triangle inequality with constant 1 (1e-9).
3 LP exactness: ot.emd2 equals scipy.optimize.linprog (HiGHS) on small instances (1e-9).
4 invariance: permuting nodes changes no score (1e-9).
5 planted structure: a decoy with the true masses and weights but permuted class structure ties at alpha = 0 and
  ranks below the true candidate at every alpha in {0.25, 0.5, 0.75}, in every trial.
6 planted mass: a decoy with shifted masses ranks below the true candidate at every alpha, including 0.
7 stability: under random mass shifts |delta| <= d, |score change| <= (1 - alpha) d / TAU + alpha * 2 n d / TAU_S.
Writes g0t-gates.json; exits non-zero if any gate fails."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.stats import wasserstein_distance

import fgw_arm as G
import g0f_mechanism as S       # synthetic molecules and spectra (same generators as the FGW gates)
import tlb_arm as T

HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(20261208)
S.rng = rng
ALPHAS = [0.25, 0.5, 0.75]


_spec = S.spectrum_from


def spectrum_nonempty(f, **kw):
    """The synthetic spectrum generator can keep zero peaks on tiny molecules; redraw until it keeps one."""
    for _ in range(100):
        q = _spec(f, **kw)
        if q is not None and len(q.x) > 2:
            return q
    raise RuntimeError("could not draw a non-empty synthetic spectrum")


S.spectrum_from = spectrum_nonempty


def main():
    out = {}
    # 1 W1 exactness
    err = 0.0
    for _ in range(6):
        f = S.synthetic_molecule(); c = S.cand_from(f)[0]; q = S.spectrum_from(f)
        W = T.w1_matrix(q, c)
        for x in rng.choice(len(q.x), 6, replace=False):
            for y in rng.choice(len(c.x), 6, replace=False):
                ref = wasserstein_distance(q.C[x], c.C[y], q.w, c.w)
                err = max(err, abs(W[x, y] - ref))
    g1 = err < 1e-10
    out["w1_exact"] = dict(max_err=err, pass_=bool(g1))
    # 2 pseudometric on computed values (objects of both kinds share one space)
    objs = []
    for _ in range(4):
        f = S.synthetic_molecule(6); objs.append(S.cand_from(f)[0]); objs.append(S.spectrum_from(f))
    tri = sym = ident = 0.0
    for al in [0.0] + ALPHAS:
        for a in objs:
            ident = max(ident, abs(T.score(a, a, al)))
        for _ in range(60):
            a, b, c = (objs[i] for i in rng.choice(len(objs), 3, replace=False))
            sym = max(sym, abs(T.score(a, b, al) - T.score(b, a, al)))
            tri = max(tri, T.score(a, c, al) - T.score(a, b, al) - T.score(b, c, al))
    g2 = ident < 1e-9 and sym < 1e-9 and tri < 1e-9
    out["pseudometric"] = dict(identity_max=ident, symmetry_max=sym, triangle_max_violation=tri, pass_=bool(g2))
    # 3 LP exactness
    lp = 0.0
    for _ in range(20):
        f = S.synthetic_molecule(3); c = S.cand_from(f)[0]; q = S.spectrum_from(f)
        al = float(rng.choice(ALPHAS))
        cost = (1 - al) * T.feature_dist(q, c) + al * T.w1_matrix(q, c)
        n, m = cost.shape
        Aeq = np.zeros((n + m, n * m)); beq = np.concatenate([q.w, c.w])
        for i in range(n):
            Aeq[i, i * m:(i + 1) * m] = 1
        for j in range(m):
            Aeq[n + j, j::m] = 1
        r = linprog(cost.ravel(), A_eq=Aeq, b_eq=beq, bounds=(0, None), method="highs")
        lp = max(lp, abs(r.fun - T.score(q, c, al)))
    g3 = lp < 1e-9
    out["lp_exact"] = dict(max_diff_vs_highs=lp, pass_=bool(g3))
    # 4 invariance
    inv = 0.0
    for _ in range(8):
        f = S.synthetic_molecule(); c = S.cand_from(f)[0]; q = S.spectrum_from(f)
        p = np.append(rng.permutation(len(q.x) - 1), len(q.x) - 1)
        q2 = G.SObject(q.x[p], q.w[p], q.C[np.ix_(p, p)])
        for al in [0.0] + ALPHAS:
            inv = max(inv, abs(T.score(q, c, al) - T.score(q2, c, al)))
    g4 = inv < 1e-9
    out["invariance"] = dict(max_change=inv, pass_=bool(g4))
    # 5 planted structure, 6 planted mass
    s5 = dict(trials=0, alpha0_ties=0, alpha_pos_true_first=0)
    s6 = dict(trials=0, all_alpha_true_first=0)
    for _ in range(30):
        f = S.synthetic_molecule(); true, classes, H = S.cand_from(f); q = S.spectrum_from(f, keep=0.8)
        perm = rng.permutation(len(classes))
        root_class = int(np.flatnonzero(classes == f[0].rounded)[0])
        decoy_s = G.candidate_object(classes, H[np.ix_(perm, perm)], root_class, [1.007276], 1.007825)
        shifted = [S.Frag(x.cuts, round(x.rounded + rng.choice([-1, 1]) * rng.uniform(0.05, 2), 3)) if i else x
                   for i, x in enumerate(f)]
        decoy_m = S.cand_from(shifted)[0]
        st = T.scores(q, true, [0.0] + ALPHAS); ss = T.scores(q, decoy_s, [0.0] + ALPHAS); sm = T.scores(q, decoy_m, [0.0] + ALPHAS)
        s5["trials"] += 1
        s5["alpha0_ties"] += int(abs(st[0] - ss[0]) < 1e-12)
        s5["alpha_pos_true_first"] += int(all(st[i] < ss[i] for i in range(1, 4)))
        s6["trials"] += 1
        s6["all_alpha_true_first"] += int(all(st[i] < sm[i] for i in range(4)))
    g5 = s5["alpha0_ties"] == s5["trials"] and s5["alpha_pos_true_first"] == s5["trials"]
    g6 = s6["all_alpha_true_first"] == s6["trials"]
    out["planted_structure"] = dict(**s5, pass_=bool(g5))
    out["planted_mass"] = dict(**s6, pass_=bool(g6))
    # 7 stability
    worst = 0.0
    for _ in range(20):
        f = S.synthetic_molecule(); c = S.cand_from(f)[0]
        sel = [x for x in f[1:] if rng.random() < 0.6]
        mz = np.array([x.rounded + 1.007276 for x in sel]); w = rng.uniform(.2, 1, len(sel))
        d = rng.uniform(0.0005, 0.005)
        qa = G.spectrum_object([dict(mz=mz, sqrt_i=w)], {"[M+H]+": f[0].rounded + 1.007276}, S.LIB)
        qb = G.spectrum_object([dict(mz=mz + rng.uniform(-d, d, len(mz)), sqrt_i=w)],
                               {"[M+H]+": f[0].rounded + 1.007276 + rng.uniform(-d, d)}, S.LIB)
        n = len(qa.x)
        for al in [0.0] + ALPHAS:
            bound = (1 - al) * d / G.TAU + al * 2 * n * d / G.TAU_S
            worst = max(worst, abs(T.score(qa, c, al) - T.score(qb, c, al)) / bound)
    g7 = worst <= 1 + 1e-9
    out["stability"] = dict(max_change_over_bound=worst, pass_=bool(g7))
    out["all_pass"] = bool(g1 and g2 and g3 and g4 and g5 and g6 and g7)
    (HERE / "g0t-gates.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))
    sys.exit(0 if out["all_pass"] else 1)


if __name__ == "__main__":
    main()
