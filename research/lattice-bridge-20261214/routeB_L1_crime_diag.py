"""Exploratory, not registered: what the worst cell's extreme mode is made of (step 2, routeB_L1_crime.py).

For the cell with the largest certified energy error on each mesh, in floating point:
- the extreme mode v of the pencil (S_t - A_t, N_t), normalised to v^T N_t v = 1;
- how much of v is an untwisted local gradient (X_e = xi_y - xi_x) or a twisted one (X_e = xi_x - Ad(U_e) xi_y);
- the scheme's curl energy on v, the average over the 24 orderings of |d^sigma v|^2 (k_average), split into the
  square of the ordering average (each ordering's face curls carried to vertex 0) and the spread around it;
- the exact |d_A w|^2 and the scheme's and exact curvature terms on v.
And, for a random sample of cells on each mesh (floating point, no certificate): the same pencil extremes when each
stored value is read at its edge's midpoint, w~(X) = sum_e (Ad(sqrt U_e)^T X_e) W_e, the first-order right inverse of
the twisted interpolant (sqrt U_e = the background at s/2). The scheme's blocks are unchanged; the exact blocks become
T^T A T, T^T N T and T^T L T with T = blockdiag(Ad(sqrt U_e)^T).
usage: python3.11 routeB_L1_crime_diag.py worst OUT.json
       python3.11 routeB_L1_crime_diag.py sample OUT.json CELLS
"""
import json
import sys
from pathlib import Path

import numpy as np
import scipy.linalg as sla

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_L1_crime as R                 # noqa: E402
import routeB_m2 as M2                      # noqa: E402
import routeB_m2c as MC                     # noqa: E402
import routeB_m2c_cert as CC                # noqa: E402
import routeB_m2_cert as CE                 # noqa: E402

PAIRS, TRIPLES, PERMS = M2.PAIRS, M2.TRIPLES, M2.PERMS


def ordering_curls(A, sig):
    """Cm (4 faces, 3, 18): the face curls of one ordering at its base vertex, as in k_average, carried to vertex 0."""
    base = sig[0]; r = {v: k for k, v in enumerate(sig)}
    Cm = np.zeros((4, 3, 18))
    for f, tri in enumerate(TRIPLES):
        order = tuple(sorted(tri, key=lambda v: r[v]))
        s_f = M2.perm_sign(order)
        carry = A[0, base, order[0]]
        for (x, y), blk in M2.face_blocks(A, order).items():
            p = PAIRS.index((x, y))
            Cm[f, :, 3 * p:3 * p + 3] = s_f * (carry @ blk[0])
    back = A[0, 0, base]                                       # carry from the ordering's base to vertex 0
    return np.einsum("ij,fjk->fik", back, Cm)


def gradients(tet, A):
    Gu = np.zeros((18, 12)); Gt = np.zeros((18, 12))
    for p, (i, j) in enumerate(PAIRS):
        for c in range(3):
            Gu[3 * p + c, 3 * j + c] += 1; Gu[3 * p + c, 3 * i + c] -= 1
        Gt[3 * p:3 * p + 3, 3 * i:3 * i + 3] += np.eye(3)
        Gt[3 * p:3 * p + 3, 3 * j:3 * j + 3] -= A[0, i, j]
    return Gu, Gt


def frac(Gm, v, Nm):
    """Fraction of v (in the N_t norm) in the column space of Gm."""
    P = Gm @ np.linalg.solve(Gm.T @ Nm @ Gm, Gm.T @ Nm)
    pv = P @ v
    return float(np.sqrt(pv @ Nm @ pv / (v @ Nm @ v)))


def diagnose(name, cell, prep):
    C, T = R.mesh_for(name)
    Tc = T[cell:cell + 1]
    pr = prep[name]
    bg = C.background(0.5)
    S, M, eidx = R.scheme_blocks(C, bg, C.P, pr["dev_P"], pr["dev_U"], Tc, CC.exact_forms())
    pts = R.rule_points(R.N_RULE[name], R.gauss_rule(R.N_RULE[name]))
    ref = R.reference_blocks(C.P, pr["dev_P"], Tc, 0.5, R.N_RULE[name], pts)
    Nm, Am, Km = ref["N"].m[0], ref["A"].m[0], ref["K"].m[0]
    ev, V = sla.eigh(S.m[0] - Am, Nm)
    k = int(np.argmax(np.abs(ev))); v = V[:, k] / np.sqrt(V[:, k] @ Nm @ V[:, k])
    _, A = M2.local_frames(C, bg["adU"], Tc)
    M1t, M2t, It, _ = MC.metric_masses(C.P, Tc)
    m2 = M2t[0]
    curls = [ordering_curls(A, sig) @ v for sig in PERMS]                   # (4, 3) each, at vertex 0
    sq = np.mean([np.einsum("fi,fg,gi->", c, m2, c) for c in curls])
    avg = np.mean(curls, axis=0)
    sq_avg = float(np.einsum("fi,fg,gi->", avg, m2, avg))
    BK = M2.k_average(M2t, A)[0]
    SK = np.transpose(BK, (0, 2, 1, 3)).reshape(18, 18); SK = 0.5 * (SK + SK.T)
    BC = M2.cw_average(It, A, M2.local_U(bg["U"], eidx))[0]
    SC = np.transpose(BC, (0, 2, 1, 3)).reshape(18, 18); SC = 0.5 * (SC + SC.T)
    Gu, Gt = gradients(Tc[0], A)
    out = dict(mesh=name, cell=int(cell), extreme_value=float(ev[k]),
               untwisted_gradient_fraction=frac(Gu, v, Nm), twisted_gradient_fraction=frac(Gt, v, Nm),
               scheme_curl=float(v @ SK @ v), scheme_curl_from_orderings=float(sq), square_of_ordering_average=sq_avg,
               spread=float(sq - sq_avg), exact_curl=float(v @ Km @ v), scheme_curvature=float(v @ SC @ v),
               exact_curvature=float(v @ (Am - Km) @ v), mass_L=float(v @ ref["L"].m[0] @ v))
    print(json.dumps(out), flush=True)
    return out


def pencil_max(Dm, Nm):
    ev = sla.eigh(Dm, Nm, eigvals_only=True)
    return float(np.abs(ev).max())


def sample(name, n, prep, seed=7):
    """Floating pencil extremes for the pinned reconstruction and the midpoint reading, on n random cells."""
    C, T = R.mesh_for(name)
    pr = prep[name]
    rng = np.random.default_rng(seed + R.MESHES.index(name))
    cells = np.sort(rng.choice(len(T), size=min(n, len(T)), replace=False))
    Tc = T[cells]
    bg = C.background(0.5)
    half = C.background(0.25)["adU"]
    S, M, eidx = R.scheme_blocks(C, bg, C.P, pr["dev_P"], pr["dev_U"], Tc, CC.exact_forms())
    pts = R.rule_points(R.N_RULE[name], R.gauss_rule(R.N_RULE[name]))
    ref = R.reference_blocks(C.P, pr["dev_P"], Tc, 0.5, R.N_RULE[name], pts)
    E_ = np.array(C.edges)
    harc = np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E_[:, 0]], C.P[E_[:, 1]]), -1, 1))
    rows = []
    for k in range(len(cells)):
        Tm = np.zeros((18, 18))
        for p in range(6):
            Tm[3 * p:3 * p + 3, 3 * p:3 * p + 3] = half[eidx[k, p]].T
        A, Nn, Lm = ref["A"].m[k], ref["N"].m[k], ref["L"].m[k]
        At, Nt, Lt = Tm.T @ A @ Tm, Tm.T @ Nn @ Tm, Tm.T @ Lm @ Tm
        rows.append(dict(cell=int(cells[k]), h=float(harc[eidx[k]].max()),
                         eps_pinned=pencil_max(S.m[k] - A, Nn), mu_pinned=pencil_max(M.m[k] - Lm, Lm),
                         eps_midpoint=pencil_max(S.m[k] - At, Nt), mu_midpoint=pencil_max(M.m[k] - Lt, Lt)))
    summ = {key: dict(max=max(r[key] for r in rows), median=float(np.median([r[key] for r in rows])),
                      max_over_h=max(r[key] / r["h"] for r in rows))
            for key in ("eps_pinned", "mu_pinned", "eps_midpoint", "mu_midpoint")}
    print(name, json.dumps(summ), flush=True)
    return dict(mesh=name, cells=len(rows), summary=summ, rows=rows)


if __name__ == "__main__":
    prep = json.load(open(HERE / "routeB_L1_crime_parts" / "prep.json"))
    if sys.argv[1] == "worst":
        res = json.load(open(HERE / "routeB_L1_crime.json"))["runs"]
        out = [diagnose(m, res[f"{m}_sh"]["argmax_eps"], prep) for m in ("0", "1", "2w", "1m", "2wm")]
        json.dump(dict(note="exploratory, not registered", cells=out), open(sys.argv[2], "w"), indent=1)
    else:
        n = int(sys.argv[3])
        out = [sample(m, n, prep) for m in ("0", "1", "2w", "1m", "2wm")]
        json.dump(dict(note="exploratory, not registered; floating point, no certificate", meshes=out), open(sys.argv[2], "w"), indent=1)
