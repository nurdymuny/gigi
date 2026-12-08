"""Riemannian arm of the geometric ranker: Fisher-Rao distance on mass and loss densities.

Mathematics: docs/research/geometric-ranker-20261208/mathematics.pdf, Section 5 (Lemma 3 and the two theorems).
An object is two Gaussian mixtures on the mass line (Da):
  P = sum_i w_i N_tau(. - x_i)                      (mass density)
  D = sum_k u_k N_{sqrt2 tau}(. - y_k), sum u = 1    (loss density; y_k > 0 are mass differences)
d_FR(p, q) = 2 arccos BC(p, q), BC = int sqrt(p q) (closed form on the sphere of radius 2 in L^2).
d_beta = sqrt((1 - beta) d_FR(P_q, P_c)^2 + beta d_FR(D_q, D_c)^2).
BC is integrated by the trapezoid rule on a grid of step tau/8 restricted to the union of +-7 sigma windows of all
components (outside them both densities are below 1e-10 of their peak). No optimiser; deterministic."""
from dataclasses import dataclass

import numpy as np

TAU = 0.01            # Da, the declared instrument tolerance (registration)
STEP_DIV = 8          # grid step = sigma / STEP_DIV
HALF_WIDTH = 7.0      # window half-width in sigma


@dataclass(frozen=True)
class Mixture:
    centers: np.ndarray   # (k,)
    weights: np.ndarray   # (k,), positive, sums to 1
    sigma: float

    @staticmethod
    def make(centers, weights, sigma):
        c = np.asarray(centers, float); w = np.asarray(weights, float)
        keep = w > 0
        c, w = c[keep], w[keep]
        if len(c) == 0:
            raise ValueError("empty mixture")
        return Mixture(c, w / w.sum(), float(sigma))


def _grid(a: Mixture, b: Mixture, step_div=STEP_DIV):
    s = a.sigma
    h = s / step_div
    cs = np.sort(np.concatenate([a.centers, b.centers]))
    lo, hi = cs - HALF_WIDTH * s, cs + HALF_WIDTH * s
    # merge overlapping windows, then lay a grid on each interval
    starts, ends = [lo[0]], [hi[0]]
    for l, u in zip(lo[1:], hi[1:]):
        if l <= ends[-1]:
            ends[-1] = max(ends[-1], u)
        else:
            starts.append(l); ends.append(u)
    return [np.arange(st, en + h, h) for st, en in zip(starts, ends)], h


def _density(m: Mixture, x):
    out = np.zeros_like(x)
    norm = 1.0 / (np.sqrt(2 * np.pi) * m.sigma)
    # only components within the window contribute
    order = np.argsort(m.centers); c, w = m.centers[order], m.weights[order]
    lo = np.searchsorted(c, x[0] - HALF_WIDTH * m.sigma); hi = np.searchsorted(c, x[-1] + HALF_WIDTH * m.sigma)
    for ci, wi in zip(c[lo:hi], w[lo:hi]):
        out += wi * norm * np.exp(-0.5 * ((x - ci) / m.sigma) ** 2)
    return out


def bhattacharyya(a: Mixture, b: Mixture, step_div=STEP_DIV):
    if abs(a.sigma - b.sigma) > 1e-15:
        raise ValueError("mixtures must share sigma")
    grids, h = _grid(a, b, step_div)
    total = 0.0
    for x in grids:
        f = np.sqrt(_density(a, x) * _density(b, x))
        total += h * (f.sum() - 0.5 * (f[0] + f[-1]))
    return min(1.0, max(0.0, total))


def _lattice_density(m: Mixture, h: float):
    """Exact values of m on the lattice points k*h inside each component's +-HALF_WIDTH*sigma window.
    Returns (sorted unique lattice indices, density values there). No binning: each Gaussian is evaluated at
    its true centre; outside the windows the density is below 1e-10 of its peak and is taken as 0."""
    w = int(np.ceil(HALF_WIDTH * m.sigma / h))
    k0 = np.rint(m.centers / h).astype(np.int64)
    offs = np.arange(-w, w + 1, dtype=np.int64)
    idx = (k0[:, None] + offs[None, :]).ravel()
    x = idx * h
    c = np.repeat(m.centers, len(offs)); wt = np.repeat(m.weights, len(offs))
    val = wt * np.exp(-0.5 * ((x - c) / m.sigma) ** 2) / (np.sqrt(2 * np.pi) * m.sigma)
    u, inv = np.unique(idx, return_inverse=True)
    dens = np.zeros(len(u)); np.add.at(dens, inv, val)
    return u, dens


def hellinger_sq_fast(a: Mixture, b: Mixture, step_div=STEP_DIV):
    """Vectorised H^2 = (1/2) sum_k h (sqrt p_k - sqrt q_k)^2 on the shared lattice of step sigma/step_div."""
    if abs(a.sigma - b.sigma) > 1e-15:
        raise ValueError("mixtures must share sigma")
    h = a.sigma / step_div
    ua, da = _lattice_density(a, h); ub, db = _lattice_density(b, h)
    u = np.union1d(ua, ub)
    pa = np.zeros(len(u)); pb = np.zeros(len(u))
    pa[np.searchsorted(u, ua)] = da; pb[np.searchsorted(u, ub)] = db
    return min(1.0, max(0.0, 0.5 * h * float(np.sum((np.sqrt(pa) - np.sqrt(pb)) ** 2))))


def hellinger_sq(a: Mixture, b: Mixture, step_div=STEP_DIV):
    """H^2 = 1 - BC = (1/2) int (sqrt p - sqrt q)^2, integrated directly (no cancellation near p = q)."""
    if abs(a.sigma - b.sigma) > 1e-15:
        raise ValueError("mixtures must share sigma")
    grids, h = _grid(a, b, step_div)
    total = 0.0
    for x in grids:
        f = (np.sqrt(_density(a, x)) - np.sqrt(_density(b, x))) ** 2
        total += h * (f.sum() - 0.5 * (f[0] + f[-1]))
    return min(1.0, max(0.0, 0.5 * total))


def d_fr(a: Mixture, b: Mixture, step_div=STEP_DIV):
    """2 arccos BC, evaluated stably as 4 arcsin(sqrt(H^2 / 2)), since 1 - cos(theta) = 2 sin^2(theta / 2)."""
    return 4.0 * float(np.arcsin(np.sqrt(hellinger_sq_fast(a, b, step_div) / 2.0)))


@dataclass(frozen=True)
class FRObject:
    P: Mixture
    D: Mixture


def spectrum_object(peak_lists, precursor_mz, rho=0.1, tau=TAU):
    """peak_lists: list of (mz array, intensity array) for one query's spectra (one per condition layer).
    Weights: each spectrum normalised to sum sqrt(I) = 1, spectra averaged; precursor node weight rho."""
    xs, ws = [], []
    for mz, inten in peak_lists:
        mz = np.asarray(mz, float); s = np.sqrt(np.clip(np.asarray(inten, float), 0, None))
        if s.sum() <= 0:
            continue
        xs.append(mz); ws.append((1 - rho) * s / s.sum() / len(peak_lists))
    x = np.concatenate(xs + [np.array([precursor_mz])]); w = np.concatenate(ws + [np.array([rho])])
    P = Mixture.make(x, w, tau)
    i, j = np.triu_indices(len(x), 1)
    diff = x[i] - x[j]; pw = w[i] * w[j]
    sign = diff > 0
    y = np.where(sign, diff, -diff); keep = y > 0
    D = Mixture.make(y[keep], pw[keep], np.sqrt(2) * tau)
    return FRObject(P, D)


def candidate_object(ion_masses, root_mass, edges_losses, rho=0.1, tau=TAU):
    """ion_masses: (k,) candidate fragment ion m/z values (all declared ion/H-shift variants, equal weight);
    root_mass: precursor ion m/z of the candidate; edges_losses: (e,) masses lost along parent->child cut edges."""
    x = np.concatenate([np.asarray(ion_masses, float), [root_mass]])
    k = len(x) - 1
    w = np.concatenate([np.full(k, (1 - rho) / max(k, 1)), [rho]]) if k else np.array([1.0])
    P = Mixture.make(x, w, tau)
    y = np.asarray(edges_losses, float); y = y[y > 0]
    D = Mixture.make(y, np.ones(len(y)), np.sqrt(2) * tau)
    return FRObject(P, D)


def d_beta(q: FRObject, c: FRObject, beta, step_div=STEP_DIV):
    a = d_fr(q.P, c.P, step_div)
    b = d_fr(q.D, c.D, step_div) if beta > 0 else 0.0
    return float(np.sqrt((1 - beta) * a * a + beta * b * b))


class Lattice:
    """A mixture's exact lattice density, computed once and reused for every comparison (step sigma/STEP_DIV)."""
    __slots__ = ("idx", "sqrt_dens", "h")

    def __init__(self, m: Mixture, step_div=STEP_DIV):
        self.h = m.sigma / step_div
        u, d = _lattice_density(m, self.h)
        self.idx, self.sqrt_dens = u, np.sqrt(d)


def hellinger_sq_lat(a: Lattice, b: Lattice):
    """Same value as hellinger_sq_fast, from cached lattices: H^2 = 1 - h * sum sqrt(p q) on the overlap,
    written as (1/2) h [sum p + sum q - 2 sum sqrt(pq)] with each sum over its own support."""
    if abs(a.h - b.h) > 1e-18:
        raise ValueError("lattices must share step")
    common, ia, ib = np.intersect1d(a.idx, b.idx, assume_unique=True, return_indices=True)
    cross = float(np.dot(a.sqrt_dens[ia], b.sqrt_dens[ib]))
    sp, sq = float(np.dot(a.sqrt_dens, a.sqrt_dens)), float(np.dot(b.sqrt_dens, b.sqrt_dens))
    return min(1.0, max(0.0, 0.5 * a.h * (sp + sq - 2.0 * cross)))


def d_fr_lat(a: Lattice, b: Lattice):
    return 4.0 * float(np.arcsin(np.sqrt(hellinger_sq_lat(a, b) / 2.0)))


class CachedObject:
    __slots__ = ("P", "D")

    def __init__(self, obj: FRObject):
        self.P, self.D = Lattice(obj.P), Lattice(obj.D)


def d_beta_cached(q: CachedObject, c: CachedObject, beta):
    a = d_fr_lat(q.P, c.P)
    b = d_fr_lat(q.D, c.D) if beta > 0 else 0.0
    return float(np.sqrt((1 - beta) * a * a + beta * b * b))


def d_fr_pair_cached(q: CachedObject, c: CachedObject):
    """Both factor distances, so every beta on the grid is a cheap recombination."""
    return d_fr_lat(q.P, c.P), d_fr_lat(q.D, c.D)
