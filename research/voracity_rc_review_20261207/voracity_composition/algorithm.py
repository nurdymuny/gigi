"""Geometry-guided block search. No fixture labels or truth are accepted here.

All vectors use the declared Euclidean metric. Inputs should be calibrated/
whitened externally if the application needs a different measurement metric.
"""
from dataclasses import dataclass, field
from itertools import combinations
import numpy as np

RCOND = 1e-12
TOL = 1e-12


@dataclass
class Problem:
    dictionary: np.ndarray
    observation: np.ndarray
    budget: int
    noise_bound: float = 0.0

    def __post_init__(self):
        self.dictionary = np.array(self.dictionary, dtype=float, copy=True)
        self.observation = np.array(self.observation, dtype=float, copy=True)
        d, y = self.dictionary, self.observation
        if d.ndim != 2 or y.shape != (d.shape[0],):
            raise ValueError("dictionary must be 2D and observation match its rows")
        if not (1 <= d.shape[0] <= 4096 and 1 <= d.shape[1] <= 64):
            raise ValueError("require 1..4096 measurements and 1..64 atoms")
        if not np.isfinite(d).all() or not np.isfinite(y).all():
            raise ValueError("dictionary and observation must be finite")
        if not np.allclose(np.linalg.norm(d, axis=0), 1., rtol=1e-10, atol=1e-12):
            raise ValueError("dictionary columns must have unit norm in the declared metric")
        if type(self.budget) is not int or not 0 <= self.budget <= min(4, d.shape[1]):
            raise ValueError("budget must be an integer in 0..min(4, atoms)")
        if not np.isfinite(self.noise_bound) or self.noise_bound < 0:
            raise ValueError("noise_bound must be finite and nonnegative")


@dataclass
class Fit:
    support: tuple
    coefficients: np.ndarray
    prediction: np.ndarray
    residual: np.ndarray
    loss: float


@dataclass
class Result:
    fit: Fit
    work: dict
    route: str
    structure: list = field(default_factory=list)
    trace: list = field(default_factory=list)
    used_greedy_safeguard: bool = False
    baseline_loss: float | None = None
    ambiguity: list = field(default_factory=list)


def basis(matrix):
    if matrix.shape[1] == 0:
        return matrix.copy(), np.empty(0)
    u, s, _ = np.linalg.svd(matrix, full_matrices=False)
    rank = int(np.sum(s > max(s[0] * RCOND, RCOND)))
    return u[:, :rank], s


class Solver:
    def __init__(self, problem):
        self.p = problem
        self.cache = {}
        self.work = dict(least_squares=0, svd=0, projections=0)

    def fit(self, support):
        support = tuple(sorted(support))
        if support not in self.cache:
            a = self.p.dictionary[:, support]
            coef = np.linalg.lstsq(a, self.p.observation, rcond=RCOND)[0]
            self.work["least_squares"] += 1
            pred = a @ coef
            residual = self.p.observation - pred
            self.cache[support] = Fit(support, coef, pred, residual, float(residual @ residual))
        return self.cache[support]

    def better(self, candidate, current):
        tol = TOL * max(1., float(self.p.observation @ self.p.observation))
        if candidate.loss < current.loss - tol:
            return True
        if abs(candidate.loss - current.loss) <= tol:
            return (len(candidate.support), candidate.support) < (len(current.support), current.support)
        return False

    def greedy(self, seed=()):
        current = self.fit(seed)
        while len(current.support) < self.p.budget:
            best = current
            for j in range(self.p.dictionary.shape[1]):
                if j not in current.support:
                    trial = self.fit((*current.support, j))
                    if self.better(trial, best):
                        best = trial
            if best.support == current.support:
                break
            current = best
        return current

    def result(self, fit, **kwargs):
        residual_norm = float(np.linalg.norm(fit.residual))
        route = "unresolved_residual" if residual_norm > self.p.noise_bound + 1e-9 else "within_declared_noise_bound"
        # This detects exact signed aliases, not all possible sparse ambiguities.
        gram = self.p.dictionary.T @ self.p.dictionary
        aliases = [[i, j] for i in fit.support for j in range(gram.shape[0])
                   if j != i and abs(gram[i, j]) >= 1 - 1e-12]
        return Result(fit, dict(self.work), route, ambiguity=aliases, **kwargs)


def discover(dictionary, threshold=0.90):
    """Organize from atom geometry alone, never from the planted support."""
    if not np.isfinite(threshold) or not 0 < threshold <= 1:
        raise ValueError("cosine threshold must be in (0, 1]")
    gram = np.abs(dictionary.T @ dictionary)
    edges = [(i, j) for i, j in combinations(range(gram.shape[0]), 2)
             if gram[i, j] >= threshold]
    adjacency = {i: set() for i in range(gram.shape[0])}
    for i, j in edges:
        adjacency[i].add(j)
        adjacency[j].add(i)
    unseen = set(adjacency)
    components = []
    while unseen:
        stack = [min(unseen)]
        component = set()
        while stack:
            i = stack.pop()
            if i not in component:
                component.add(i)
                stack.extend(sorted(adjacency[i] - component))
        unseen -= component
        components.append(tuple(sorted(component)))
    return edges, components


def choose_completed(solver, baseline, structural):
    # A complete baseline, not just its next action, remains in the candidate set.
    return structural if solver.better(structural, baseline) else baseline


def block_path(solver, threshold):
    d = solver.p.dictionary
    edges, components = discover(d, threshold)
    groups = {(i,) for i in range(d.shape[1])}
    groups.update(edges)
    groups.update(c for c in components if len(c) <= solver.p.budget)
    prepared, audit = {}, []
    for group in sorted(groups):
        if len(group) > solver.p.budget:
            continue
        q, s = basis(d[:, group])
        solver.work["svd"] += 1
        prepared[group] = q
        if len(group) > 1:
            audit.append(dict(atoms=list(group), singular_values=s.tolist(), rank=q.shape[1],
                reconstruction_error=float(np.linalg.norm(d[:, group] - q @ (q.T @ d[:, group]))),
                route="joint_component", native_basis=q.tolist(),
                atom_coordinates=(q.T @ d[:, group]).tolist()))
    current = solver.fit(())
    trace = []
    while len(current.support) < solver.p.budget:
        q_selected, _ = basis(d[:, current.support])
        solver.work["svd"] += 1
        proposals = []
        for group, q in prepared.items():
            added = tuple(i for i in group if i not in current.support)
            if not added or len(current.support) + len(added) > solver.p.budget:
                continue
            conditional = q - q_selected @ (q_selected.T @ q)
            q_new, _ = basis(conditional)
            solver.work["svd"] += 1
            coordinates = q_new.T @ current.residual
            solver.work["projections"] += 1
            gain = float(coordinates @ coordinates)
            proposals.append((gain / len(added), added, gain, coordinates.tolist()))
        if not proposals:
            break
        # Stable tie rule. SVD signs do not enter the comparison.
        top = max(x[0] for x in proposals)
        _, added, gain, coordinates = min((x for x in proposals if top - x[0] <= TOL), key=lambda x: x[1])
        if gain <= TOL * max(1., float(solver.p.observation @ solver.p.observation)):
            break
        trial = solver.fit((*current.support, *added))
        trace.append(dict(added=list(added), predicted_gain=gain,
                          actual_gain=current.loss-trial.loss, native_coordinates=coordinates))
        current = trial
    return current, audit, trace


def structural_completions(solver, threshold):
    """Route complementary decomposed groups to joint-seed completion.

    Projection excess is a proposal heuristic, not the final objective or a
    statistical independence test. Coefficients are always fitted jointly.
    """
    d, y = solver.p.dictionary, solver.p.observation
    edges, components = discover(d, threshold)
    groups = set(edges)
    groups.update(c for c in components if 1 < len(c) <= solver.p.budget)
    best, audit, trace = solver.fit(()), [], []
    for group in sorted(groups):
        if len(group) > solver.p.budget:
            continue
        q, singular = basis(d[:, group])
        solver.work["svd"] += 1
        coordinates = q.T @ y
        joint_energy = float(coordinates @ coordinates)
        marginal = d[:, group].T @ y
        marginal_energy = float(marginal @ marginal)
        solver.work["projections"] += 1
        complementary = joint_energy > marginal_energy + TOL*max(1., float(y @ y))
        audit.append(dict(atoms=list(group), singular_values=singular.tolist(), rank=q.shape[1],
            reconstruction_error=float(np.linalg.norm(d[:, group]-q @ (q.T @ d[:, group]))),
            route="joint_component" if complementary else "ordinary_search",
            native_basis=q.tolist(), atom_coordinates=(q.T @ d[:, group]).tolist(),
            observation_coordinates=coordinates.tolist(), joint_energy=joint_energy,
            summed_marginal_energy=marginal_energy))
        if complementary:
            completed = solver.greedy(group)
            trace.append(dict(seed=list(group), completed=list(completed.support), loss=completed.loss))
            if solver.better(completed, best):
                best = completed
    return best, audit, trace


def solve(problem, method="voracity", structural=True, threshold=0.90):
    solver = Solver(problem)
    if method == "greedy" or (method == "voracity" and not structural):
        return solver.result(solver.greedy())
    if method == "omp":
        current = solver.fit(())
        while len(current.support) < problem.budget:
            correlations = np.abs(problem.dictionary.T @ current.residual)
            correlations[list(current.support)] = -np.inf
            j = int(np.flatnonzero(correlations >= np.max(correlations)-TOL)[0])
            if correlations[j] <= TOL:
                break
            current = solver.fit((*current.support, j))
        return solver.result(current)
    if method == "pair_seeded":
        best = solver.greedy()
        for size in range(1, min(2, problem.budget) + 1):
            for seed in combinations(range(problem.dictionary.shape[1]), size):
                candidate = solver.greedy(seed)
                if solver.better(candidate, best):
                    best = candidate
        return solver.result(best)
    if method not in ("voracity", "block_pursuit"):
        raise ValueError("unknown search method")
    # Run independently so the baseline cannot benefit from a structural cache.
    baseline = solver.greedy() if method == "voracity" else None
    structural_fit, audit, trace = (structural_completions(solver, threshold) if method == "voracity"
                                  else block_path(solver, threshold))
    selected = choose_completed(solver, baseline, structural_fit) if baseline is not None else structural_fit
    return solver.result(selected, structure=audit, trace=trace,
        used_greedy_safeguard=baseline is not None and selected is baseline,
        baseline_loss=baseline.loss if baseline is not None else None)
