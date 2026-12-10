"""G+N decision fusion (registered in docs/research/geometric-ranker-20261208/REGISTRATION-GN-FUSION.md, 6aa61eb9,
before this code). One module for both the development analysis and the Kaggle notebook, so they cannot drift.

p_G(c|q) ~ exp(-D_G/T_G), p_N(c|q) ~ exp(s_N/T_N); p_mix = w_G p_G + (1 - w_G) p_N, evaluated in log space
(log p_mix = logaddexp(log w + log p_G, log(1-w) + log p_N)) so that far candidates do not underflow into ties.
Order: descending log p_mix rounded to KEY_DECIMALS, then descending s_N, then canonical identity.
Where G is unavailable (no finite distances), the order is N's: descending s_N, then canonical identity.
"""
import numpy as np

KEY_DECIMALS = 10
POLICY = "gn-logmix-decimal10-b0-canonical-v1"


def _logsoftmax(z):
    z = np.asarray(z, dtype=np.float64)
    m = z.max()
    return z - (m + np.log(np.exp(z - m).sum()))


def log_probs(D, s_N, T_G, T_N):
    return _logsoftmax(-np.asarray(D, float) / T_G), _logsoftmax(np.asarray(s_N, float) / T_N)


def log_mix(D, s_N, T_G, T_N, w_G):
    lG, lN = log_probs(D, s_N, T_G, T_N)
    with np.errstate(divide="ignore"):
        a = np.log(w_G) + lG if w_G > 0 else np.full_like(lG, -np.inf)
        b = np.log(1 - w_G) + lN if w_G < 1 else np.full_like(lN, -np.inf)
    return np.logaddexp(a, b)


def order(D, s_N, identities, T_G, T_N, w_G):
    """Complete candidate order (indices), and whether G was available."""
    s_N = np.asarray(s_N, float)
    ids = np.asarray(identities)
    if len(ids) != len(s_N) or len(set(identities)) != len(ids):
        raise ValueError("unique aligned identities required")
    D = None if D is None else np.asarray(D, float)
    if D is None or not len(D) or not np.isfinite(D).all():
        return np.lexsort((ids, -s_N)), False
    key = np.round(log_mix(D, s_N, T_G, T_N, w_G), KEY_DECIMALS)
    return np.lexsort((ids, -s_N, -key)), True


def fit_temperature(logit_lists, truths, sign):
    """Temperature scaling: minimise the NLL of the true candidate. logit_lists: raw scores per query
    (sign=+1 for 'larger is better', -1 for distances); truths: index of the truth in each list."""
    from scipy.optimize import minimize_scalar

    def nll(logT):
        T = np.exp(logT)
        return -sum(_logsoftmax(sign * np.asarray(z, float) / T)[t] for z, t in zip(logit_lists, truths))
    r = minimize_scalar(nll, bounds=(-12, 12), method="bounded", options=dict(xatol=1e-10))
    return float(np.exp(r.x)), float(r.fun), float(nll(0.0))
