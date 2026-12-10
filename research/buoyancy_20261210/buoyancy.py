"""Bounded equilibrium reranker. No data access or model fitting."""
import numpy as np
from scipy.special import softmax

BETAS = (0., -.5, .5, -1., 1.)
LAMBDAS = (0., -.75, .75, -1.5, 1.5)
GRID = tuple((b, l) for b in BETAS for l in LAMBDAS)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def kernel(binary):
    x = np.asarray(binary)
    require(x.ndim == 2 and len(x) > 0 and np.isin(x, [0, 1]).all(), 'binary fingerprint matrix required')
    require((x.sum(axis=1) > 0).all(), 'empty fingerprint refused')
    # Integer dot products <=10,226 are exact in float32; divide in float64.
    f = x.astype(np.float32)
    intersection = (f @ f.T).astype(np.float64)
    sizes = x.sum(axis=1).astype(float)
    k = intersection / (sizes[:, None]+sizes[None, :]-intersection)
    return k


def solve_many(scores, phi, k, parameters=GRID):
    s, phi, k = np.asarray(scores, float), np.asarray(phi, float), np.asarray(k, float)
    n = len(s)
    require(s.shape == phi.shape == (n,) and n > 0 and k.shape == (n, n), 'aligned nonempty inputs required')
    require(np.isfinite(s).all() and np.isfinite(phi).all() and np.isfinite(k).all(), 'finite inputs required')
    require((k >= 0).all() and (k <= 1).all() and np.allclose(k, k.T, atol=1e-14, rtol=0), 'symmetric [0,1] kernel required')
    beta = np.array([p[0] for p in parameters]); lam = np.array([p[1] for p in parameters])
    require(len(lam) and np.isfinite(beta).all() and np.isfinite(lam).all() and (np.abs(lam) < 2).all(), 'contraction requires |lambda| < 2')
    a = s[:, None] + phi[:, None]*beta
    p = softmax(a, axis=0)
    if not np.any(lam != 0):
        return dict(logits=a, p=p, iterations=0, residual=0.)
    for iteration in range(1, 501):
        next_p = softmax(a - (k @ p)*lam, axis=0)
        change = np.max(np.sum(np.abs(next_p-p), axis=0))
        p = next_p
        if change <= 1e-11:
            logits = a - (k @ p)*lam
            residual = float(np.max(np.sum(np.abs(softmax(logits, axis=0)-p), axis=0)))
            require(residual <= 1e-11, 'equilibrium residual above tolerance')
            return dict(logits=logits, p=p, iterations=iteration, residual=residual)
    raise ValueError('equilibrium failed to converge within 500 iterations')


def solve(scores, phi, k, beta, lam):
    result = solve_many(scores, phi, k, [(beta, lam)])
    return dict(logits=result['logits'][:, 0], p=result['p'][:, 0],
                iterations=result['iterations'], residual=result['residual'])


def choose(loss, calibration, evaluation, eligible):
    require(not set(calibration) & set(evaluation), 'calibration/evaluation overlap')
    require(len(calibration) == len(set(calibration)) and len(evaluation) == len(set(evaluation)), 'duplicate split ids')
    a = np.asarray(loss)[np.asarray(calibration)][:, eligible]
    keep = np.isfinite(a).all(axis=1)
    require(keep.any() and (keep | np.isnan(a).all(axis=1)).all(), 'invalid calibration losses')
    means = a[keep].mean(axis=0)
    return int(eligible[int(np.argmin(means))])


def check_order(expected_ids, expected_pids, actual_ids, actual_pids):
    require(list(expected_ids) == list(actual_ids) and list(expected_pids) == list(actual_pids), 'candidate order mismatch')
    require(len(expected_ids) == len(expected_pids) and len(set(expected_ids)) == len(expected_ids), 'duplicate or misaligned identities')
