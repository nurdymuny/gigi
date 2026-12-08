"""Exact structural arm: fused local-profile transport (q = 1), computed exactly by network simplex.

Objects are those of fgw_arm.py (features, weights, structure metric). Each node i of an object gets its local
profile h(i): the distribution of C(i, .) under the object's weights, a probability measure on [0, CAP].
Ground cost between a spectrum node x and a candidate node y:
    c_alpha(x, y) = (1 - alpha) d_Omega(phi(x), phi(y)) + alpha W1(h_q(x), h_c(y)).
Score = min over couplings of <c_alpha, pi> (exact LP).
Why it is a pseudometric: send every node to (phi(i), h(i)) in Omega x P([0, CAP]) with the metric
(1 - alpha) d_Omega + alpha W1 (a sum of metrics). The cost depends only on these images, so the score equals the
Wasserstein-1 distance between the two objects' pushed-forward measures on that metric space, which is symmetric and
satisfies the triangle inequality with constant 1. (Proof in mathematics.pdf, the amended Section 3.)
alpha = 0 is exactly the structure-free assignment problem of Theorem 2.
Candidate profiles are supported on the integers 0..CAP (Hausdorff and shift distances are integers), so W1 is computed
exactly interval by interval on [k, k+1)."""
import numpy as np
import ot

import fgw_arm as G

CAP = G.CAP


def _profiles(obj):
    """Each node's sorted distances and cumulative weights (its local profile's CDF)."""
    order = np.argsort(obj.C, axis=1, kind="stable")
    vals = np.take_along_axis(obj.C, order, axis=1)
    cum = np.cumsum(obj.w[order], axis=1)
    return vals, cum


def _cdf_at(vals, cum, t):
    """F(t) = total weight with distance <= t, for every node (rows), at the scalar t."""
    k = (vals <= t + 1e-12).sum(1)
    out = np.zeros(len(vals))
    has = k > 0
    out[has] = cum[has, k[has] - 1]
    return out


def _w1_general(q, c):
    """Exact W1 for arbitrary supports: CDFs on the union of all distance values, integrated piecewise."""
    grid = np.unique(np.concatenate([q.C.ravel(), c.C.ravel()]))
    qv, qc = _profiles(q); cv, cc = _profiles(c)
    Fq = np.stack([_cdf_at(qv, qc, float(t)) for t in grid[:-1]], 1)
    Fc = np.stack([_cdf_at(cv, cc, float(t)) for t in grid[:-1]], 1)
    dt = np.diff(grid)
    return np.einsum("xyg,g->xy", np.abs(Fq[:, None, :] - Fc[None, :, :]), dt)


def w1_matrix(q, c):
    """W1(h_q(x), h_c(y)) for all x, y, exactly. Fast path when c's distances are integers (candidates): c's CDFs
    are then constant on each [k, k+1). Otherwise the general exact path."""
    if not np.allclose(c.C, np.round(c.C), atol=0, rtol=0):
        return _w1_general(q, c)
    qv, qc = _profiles(q)
    cv, cc = _profiles(c)
    K = int(np.ceil(CAP))
    n, m = len(q.x), len(c.x)
    W = np.zeros((n, m))
    for k in range(K):
        g = _cdf_at(cv, cc, float(k))                       # candidate level on [k, k+1), shape (m,)
        for x in range(n):
            v = qv[x]
            inside = (v > k + 1e-12) & (v < k + 1 - 1e-12)
            br = np.concatenate([[k], v[inside], [k + 1]])
            lev = np.concatenate([[_cdf_at(qv[x:x + 1], qc[x:x + 1], float(k))[0]],
                                  qc[x][inside]])          # level on [br_i, br_{i+1})
            ln = np.diff(br)
            # integral over [k, k+1) of |F_x(t) - g_y| for every y: sum_i ln_i |lev_i - g_y|
            W[x] += np.abs(lev[None, :] - g[:, None]) @ ln
    return W


def feature_dist(q, c):
    return np.sqrt(G.feature_cost(q.x, c.x))                 # d_Omega (not squared)


def score(q, c, alpha, W=None, D=None):
    """Exact fused local-profile transport cost."""
    D = feature_dist(q, c) if D is None else D
    if alpha > 0 and W is None:
        W = w1_matrix(q, c)
    cost = (1 - alpha) * D + (alpha * W if alpha > 0 else 0.0)
    return float(ot.emd2(q.w, c.w, cost, numItermax=10_000_000))


def scores(q, c, alphas):
    """All alphas at once, sharing the feature and profile matrices."""
    D = feature_dist(q, c)
    W = w1_matrix(q, c) if any(a > 0 for a in alphas) else None
    return [score(q, c, a, W=W, D=D) for a in alphas]
