"""Counterexamples and a minimal blind-retrieval boundary; no empirical ranking."""
import numpy as np
from scipy.linalg import expm
from scipy.stats import kendalltau

TIME = .01
THRESHOLD = .0001
THETA = np.array([.25, .5, 1., 2., 4.])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def generator(theta, hard_barriers=(10., 12.)):
    # States: precursor, hard shallow A, hard shallow B, easy parent P, deep C.
    rates = np.exp(-np.array([*hard_barriers, 1., 1.])/theta)
    q = np.zeros((5, 5))
    for (parent, child), rate in zip([(0, 1), (0, 2), (0, 3), (3, 4)], rates):
        q[child, parent] += rate
        q[parent, parent] -= rate
    return q


def population(theta, hard_barriers=(10., 12.)):
    return expm(TIME*generator(theta, hard_barriers))[:, 0]


def depth_counterexample(hard_barriers=(10., 12.)):
    populations = np.array([population(t, hard_barriers) for t in THETA])
    fragments = populations[:, 1:]
    relative = fragments / fragments.max(axis=1, keepdims=True)
    onset = []
    for j in range(4):
        hit = np.flatnonzero(relative[:, j] > THRESHOLD)
        require(len(hit) > 0, 'fixture needs every fragment detected')
        onset.append(float(THETA[hit[0]]))
    return dict(theta=THETA.tolist(), effective_time=TIME, threshold=THRESHOLD,
                states=['hard_A', 'hard_B', 'easy_parent', 'deep_child'], depths=[1, 1, 1, 2],
                onset=onset, onset_deep=onset[3], onset_hard_shallow=onset[0],
                kendall_tau=float(kendalltau(onset, [1, 1, 1, 2]).statistic),
                max_time_generator_norm=float(max(TIME*np.linalg.norm(generator(t, hard_barriers), 1) for t in THETA)),
                populations=populations.tolist(), relative_fragment_intensities=relative.tolist())


def unobserved_parent():
    q = np.array([[-.1, 0., 0.], [.1, -1000., 0.], [0., 1000., 0.]])
    p = expm(q)[:, 0]
    return dict(parent=float(p[1]), child=float(p[2]), threshold=.001, effective_time=1.,
                regime='fast intermediate depletion; outside uniform small-time expansion')


def blind_scores(query, library_bits):
    allowed = {'opaque_id', 'neutral_masses', 'fingerprint_logits'}
    require(set(query) == allowed, 'forbidden or missing query fields: no true structure, formula or fingerprint')
    z = np.asarray(query['fingerprint_logits'], float)
    f = np.asarray(library_bits)
    require(z.ndim == 1 and f.ndim == 2 and f.shape[1] == len(z) and np.isfinite(z).all(), 'fingerprint dimensions differ')
    require(np.isin(f, [0, 1]).all(), 'binary library fingerprints required')
    return f @ z


def mass_pool(library_masses, observed_neutral_masses, shifts, ppm=10.):
    a = np.asarray(library_masses, float)
    measured = np.asarray(observed_neutral_masses, float)
    shifts = np.asarray(shifts, float)
    require(a.ndim == measured.ndim == shifts.ndim == 1 and np.isfinite(a).all()
            and np.isfinite(measured).all() and np.isfinite(shifts).all()
            and (np.diff(a) >= 0).all() and (measured > 0).all() and ppm > 0, 'invalid masses')
    found = set()
    for mass in measured:
        tolerance = ppm*1e-6*mass
        for shift in shifts:
            target = mass-shift
            lo, hi = np.searchsorted(a, [target-tolerance, target+tolerance], side='left')
            hi = np.searchsorted(a, target+tolerance, side='right')
            found.update(range(int(lo), int(hi)))
    return np.array(sorted(found), dtype=int)
