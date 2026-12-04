"""Direct and Schur solvers for the finite Gaussian low-pair response."""

from dataclasses import dataclass
import math

import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq


PARITY_TOL = 5e-11


@dataclass(frozen=True)
class Pair:
    j: int
    delta: float
    strength: float


@dataclass(frozen=True)
class Block:
    slow: float
    gamma: float
    coulomb: float
    pairs: tuple[Pair, ...]

    def __post_init__(self):
        if not all(map(math.isfinite, [self.slow, self.gamma, self.coulomb])):
            raise ValueError("nonfinite block input")
        if not (self.slow > 0 and self.gamma > 0 and 0 <= self.gamma*self.coulomb < 1):
            raise ValueError("positive metric, slow frequency and coupling required")
        if not self.pairs or any(not (math.isfinite(p.delta) and p.delta > 0
                                  and math.isfinite(p.strength) and p.strength > 0)
                                 for p in self.pairs):
            raise ValueError("positive residues and pair frequencies required")
        if len({p.delta**2 for p in self.pairs}) != len(self.pairs):
            raise ValueError("distinct poles required")

    @property
    def metric(self):
        return 1-self.gamma*self.coulomb


def control_block(mode, slow, gamma, coulomb, pairs):
    allowed = {"H": [2], "H_perp": [2], "C": [2, 4]}
    if mode not in allowed or sorted(p.j for p in pairs) != allowed[mode]:
        raise ValueError("incorrect charge inventory for the sourced control")
    return Block(slow, gamma, coulomb, pairs)


def neutral_direction(raw, axis):
    quarter = np.eye(3)+axis+axis@axis
    turns = [np.linalg.matrix_power(quarter, k) for k in range(4)]
    projected = sum(R@raw@R.T for R in turns)/4
    removed = float(np.linalg.norm(projected-raw))
    norm = np.linalg.norm(projected)
    if not (removed <= 1e-7 and norm > 0):
        raise ValueError("unregistered neutral contamination")
    return projected/norm, removed


def ordered_strength(derivative, omega, copies):
    return float(copies*np.linalg.norm(derivative, "fro")**2/(8*omega**2))


def symmetric_strength(real_derivative, omega, copies):
    # The left singlet has amplitude 1/sqrt(copies) on each left copy.
    vertices = []
    for a in range(len(real_derivative)):
        for b in range(a, len(real_derivative)):
            vertex = real_derivative[a, b]/(2*omega*math.sqrt(1+(a == b)))
            vertices.append(sum(vertex/math.sqrt(copies) for _ in range(copies)))
    return float(np.vdot(vertices, vertices).real)


def pencil(block):
    delta = np.array([p.delta for p in block.pairs])
    k = np.sqrt([2*block.gamma*p.delta*p.strength for p in block.pairs])
    stiffness = np.diag(np.r_[block.slow**2 + np.dot(k/delta, k/delta), delta**2])
    stiffness[0, 1:] = k
    stiffness[1:, 0] = k
    metric = np.diag(np.r_[block.metric, np.ones(len(delta))])
    return stiffness, metric


def matrix_frequencies(block):
    return np.sqrt(eigh(*pencil(block), eigvals_only=True))


def matrix_modes(block):
    stiffness, metric = pencil(block)
    squared, vectors = eigh(stiffness, metric)
    weights = np.diag(metric)[:, None]*abs(vectors)**2
    return np.sqrt(squared), weights


def bracket_roots(poles, residual, *, pad=0):
    poles = sorted(poles)
    left = [0, *(np.nextafter(p, math.inf)+pad for p in poles)]
    right = [np.nextafter(p, -math.inf)-pad for p in poles]
    upper = 2*max(1, poles[-1])
    for _ in range(32):
        if residual(upper) < 0:
            break
        upper *= 2
    else:
        raise ValueError("failed to bracket upper mode")
    right.append(upper)
    if any(not (a < b and residual(a) > 0 > residual(b)) for a, b in zip(left, right)):
        raise ValueError("failed to bracket one root in each pole interval")
    return np.sqrt([brentq(residual, a, b, xtol=1e-14) for a, b in zip(left, right)])


def frequency_roots(block):
    def residual(x):
        # Subtract at x=0 algebraically to avoid cancellation of nearby values.
        change = sum(2*p.strength*x/(p.delta*(p.delta**2-x)) for p in block.pairs)
        return block.slow**2-block.metric*x-block.gamma*change
    return bracket_roots([p.delta**2 for p in block.pairs], residual)


def constant_mass(block):
    load = sum(2*p.strength/p.delta**3 for p in block.pairs)
    return block.slow/math.sqrt(block.metric+block.gamma*load)


def verify_parity(block, candidate=None):
    expected = matrix_frequencies(block)
    actual = frequency_roots(block) if candidate is None else np.asarray(candidate)
    if actual.shape != expected.shape or not np.allclose(actual, expected, rtol=0, atol=PARITY_TOL):
        raise ValueError("direct/Schur frequency parity failed")
    return actual
