"""Geometry-only primitives. No encoder, fitting, truth labels or candidate search."""
import hashlib

import numpy as np

CH2_MASS = 14.01565006446
PERIOD = CH2_MASS / 14.
NULL_SEEDS = (20261210, 20261211, 20261212)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def angles(masses):
    return np.remainder(np.asarray(masses, float) / PERIOD, 1.)


def probability(x, weights):
    x, weights = np.asarray(x, float), np.asarray(weights, float)
    require(x.ndim == weights.ndim == 1 and len(x) == len(weights) and len(x) > 0,
            'nonempty aligned vectors required')
    require(np.isfinite(x).all() and np.isfinite(weights).all() and (weights >= 0).all()
            and np.isfinite(weights.sum()) and weights.sum() > 0, 'finite positive measure required')
    weights = weights / weights.sum()
    order = np.argsort(x, kind='stable')
    return x[order], weights[order]


def cdf_difference(x, wx, y, wy, circular=False):
    x, wx = probability(x, wx); y, wy = probability(y, wy)
    if circular:
        require((x >= 0).all() and (x < 1).all() and (y >= 0).all() and (y < 1).all(),
                'circle coordinates must lie in [0,1)')
    knots = np.unique(np.r_[x, y, [0., 1.] if circular else []])
    lengths = np.diff(knots)
    cx, cy = np.r_[0., np.cumsum(wx)], np.r_[0., np.cumsum(wy)]
    difference = cx[np.searchsorted(x, knots[:-1], side='right')] - cy[np.searchsorted(y, knots[:-1], side='right')]
    return lengths, difference


def line_w1(x, wx, y, wy):
    lengths, difference = cdf_difference(x, wx, y, wy)
    return float(lengths @ np.abs(difference))


def circle_w1(x, wx, y, wy):
    lengths, difference = cdf_difference(x, wx, y, wy, circular=True)
    order = np.argsort(difference, kind='stable')
    ix = np.searchsorted(np.cumsum(lengths[order]), .5 * lengths.sum(), side='left')
    median = difference[order[min(ix, len(order)-1)]]
    return float(lengths @ np.abs(difference - median))


def joint_distance(line, circular):
    return .5 * (line / 1000.) + circular


def scramble(masses, namespace, seed):
    """Independent uniform locations, same support multiplicities and original weights."""
    m, inv = np.unique(np.asarray(masses, float), return_inverse=True)
    key = hashlib.sha256(f'{seed}:{namespace}'.encode()).digest()
    rng = np.random.default_rng(int.from_bytes(key[:8], 'little'))
    return rng.random(len(m))[inv]


def peak_weights(intensity):
    a = np.asarray(intensity, float)
    require(a.ndim == 1 and np.isfinite(a).all() and (a >= 0).all(), 'invalid intensity')
    w = np.sqrt(a)
    return w / w.sum() if len(w) and w.sum() > 0 else None


def spectrum_mean(values):
    return float(np.mean(values)) if len(values) else None


def ion_masses(neutral, deltas, hydrogen):
    return np.sort(np.concatenate([np.asarray(neutral, float) + d + k*hydrogen
                                   for d in deltas for k in range(-2, 3)]))


def coverage_mask(ions, mz):
    ions, mz = np.asarray(ions, float), np.asarray(mz, float)
    if not len(ions):
        return np.zeros(len(mz), bool)
    ix = np.searchsorted(ions, mz)
    d = np.minimum(np.abs(ions[np.clip(ix, 0, len(ions)-1)]-mz),
                   np.abs(ions[np.clip(ix-1, 0, len(ions)-1)]-mz))
    return d <= np.maximum(.01, 15e-6*mz)


def validate_membership(keys, sealed, opened):
    require(len(keys) == len(set(keys)), 'duplicate development identities')
    require(not set(keys) & set(sealed), 'sealed reservation overlap')
    require(set(keys) <= set(opened), 'query outside opened development')


def validate_alignment(group, header):
    require(group['key'] == header['key'] and group['pids'] == header['pids'], 'candidate alignment differs')
    require(len(group['pids']) == len(group['candidates']), 'candidate count differs')
    require(len(set(group['candidates'])) == len(group['candidates']), 'duplicate identities')


def rank_metrics(distance, identities, truth, round_distance=True):
    result = dict(rr=0., expected_rr=0., top1=0, auc=None, ties_with_truth=0, rank=None)
    if distance is None or truth is None:
        return result
    d = np.asarray(distance, float)
    require(d.shape == (len(identities),) and not np.isnan(d).any(), 'misaligned or NaN ranking scores')
    if not np.isfinite(d[truth]):
        return result
    if round_distance:
        d = np.round(d, 12)
    order = np.lexsort((np.asarray(identities), d))
    rank = int(np.flatnonzero(order == truth)[0]) + 1
    better, tied = int((d < d[truth]).sum()), int((d == d[truth]).sum())
    ranks = np.arange(better+1, better+tied+1)
    expected = float(np.sum(1./ranks[ranks <= 25])/tied)
    auc = float(((d > d[truth]).sum() + .5*(tied-1))/(len(d)-1)) if len(d) > 1 else None
    return dict(rr=1./rank if rank <= 25 else 0., expected_rr=expected, top1=int(rank == 1),
                auc=auc, ties_with_truth=tied-1, rank=rank)
