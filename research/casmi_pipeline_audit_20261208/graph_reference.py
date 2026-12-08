"""Independent raw-observation reconstruction. No CASMI/joint/search imports.

The node ledger follows the measured-peak definition directly. A separately
compiled, monolithic SciPy MILP checks that ledger; exhaustive enumeration is
the final arbiter on small fixtures. This module reads/writes no files itself.
"""
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
import hashlib
import json
import math
import numbers
import warnings
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix

UNKNOWN = {'', 'unknown', '<unknown>', 'none', 'null', 'nan', 'na', 'n/a', '<na>', 'unspecified', 'not available'}


def scalar_energy(values):
    if values is None or not len(values):
        return None
    try:
        numbers_ = [float(x) for x in values]
    except (ValueError, TypeError):
        return None
    return numbers_[0] if all(math.isfinite(x) and x >= 0 and x == numbers_[0] for x in numbers_) else None


def known_condition(value):
    return isinstance(value, (tuple, list)) and len(value) == 4 and all(isinstance(x, str) and x.strip().casefold() not in UNKNOWN for x in value)


def token(node):
    pieces = tuple(int(x) for x in node['id'].split(':'))
    if len(pieces) != 3 or pieces[0] != node['peak'] or pieces[1] < 0 or pieces[2] not in range(5):
        raise ValueError('fragment identity and measured peak disagree')
    return pieces[1:]


def validate_graph(graph):
    if graph is None:
        raise ValueError('missing graph: retain declared observation scope and refuse')
    weights, nodes = graph['weights'], graph['nodes']
    if any(not math.isfinite(x) or x < 0 for x in weights) or (weights and abs(math.fsum(weights)-1) > 1e-8):
        raise ValueError('invalid normalized peak weights')
    ids = [x['id'] for x in nodes]
    if ids != sorted(set(ids)):
        raise ValueError('graph nodes are not canonical unique IDs')
    lookup = {x['id']: x for x in nodes}
    for node in nodes:
        if not isinstance(node['peak'], int) or isinstance(node['peak'], bool) or not 0 <= node['peak'] < len(weights):
            raise ValueError('invalid peak index')
        if not math.isfinite(node['rho']) or abs(node['rho']) > 1+1e-8 or not isinstance(node['root'], bool):
            raise ValueError('invalid residual/root')
        token(node)
        if len(set(node['parents'])) != len(node['parents']):
            raise ValueError('duplicate parent edge')
        for parent in node['parents']:
            if parent not in lookup or lookup[parent]['peak'] == node['peak']:
                raise ValueError('parent must identify another observed peak')
    unfinished = set(ids)
    while unfinished:
        removable = {key for key in unfinished if not unfinished.intersection(lookup[key]['parents'])}
        if not removable:
            raise ValueError('parent cycle')
        unfinished.difference_update(removable)
    canonical = {k: graph[k] for k in ('weights', 'nodes')}
    canonical['provenance'] = graph.get('provenance', '')
    return hashlib.sha256(json.dumps(canonical, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


@dataclass(frozen=True)
class MinTerm:
    kind: str
    coefficient: float
    left: tuple
    right: tuple


class Reconstruction:
    def __init__(self, observations, beta=.25, gamma=.25, kappa=.5, lambda_m=.5):
        self.observations = list(observations)
        if not self.observations:
            raise ValueError('no declared observations')
        if any(not math.isfinite(v) or v < 0 for v in (beta, gamma)) or not 0 <= kappa <= 1 or not 0 <= lambda_m <= 1:
            raise ValueError('invalid coefficients')
        self.beta, self.gamma, self.kappa, self.lambda_m = beta, gamma, kappa, lambda_m
        self.graph_hashes = [validate_graph(o.get('graph')) for o in self.observations]
        self.flat = [(s, node) for s, row in enumerate(self.observations) for node in row['graph']['nodes']]
        self.node_ids = tuple(f'{s}:{node["id"]}' for s, node in self.flat)
        self.peak_keys = tuple((s, node['peak']) for s, node in self.flat)
        self.lookup = {(s, node['id']): i for i, (s, node) in enumerate(self.flat)}
        self.pairs, self.ordered = [], []
        for s, a in enumerate(self.observations):
            for t in range(s+1, len(self.observations)):
                b = self.observations[t]
                if known_condition(a.get('stratum')) and known_condition(b.get('stratum')) and tuple(a['stratum']) == tuple(b['stratum']):
                    self.pairs.append((s, t))
                    es, et = scalar_energy(a.get('raw_energy')), scalar_energy(b.get('raw_energy'))
                    if es is not None and et is not None and es != et:
                        self.ordered.append((s, t) if es < et else (t, s))
        self.unary, self.terms = self._compile()

    def _compile(self):
        nobs = len(self.observations)
        unary, terms = [], []
        grouped = [defaultdict(list) for _ in self.observations]
        links = [set() for _ in self.observations]
        for i, (s, node) in enumerate(self.flat):
            w = self.observations[s]['graph']['weights'][node['peak']]
            unary.append(w * (1-self.lambda_m*node['rho']**2-self.kappa*(not node['root']))/nobs)
            if w > 0:
                grouped[s][token(node)].append((i, w))
            if not node['root'] and node['parents'] and self.kappa*w > 0:
                terms.append(MinTerm('within_parent', self.kappa*w/nobs, ((i, 1.),), tuple((self.lookup[s, p], 1.) for p in node['parents'])))
            for p in node['parents']:
                links[s].add((token(self.flat[self.lookup[s, p]][1]), token(node)))
        for s, t in self.pairs:
            for identity in sorted(set(grouped[s]) & set(grouped[t])):
                if self.beta:
                    terms.append(MinTerm('identity', self.beta/len(self.pairs), tuple(grouped[s][identity]), tuple(grouped[t][identity])))
        for low, high in self.ordered:
            incoming = defaultdict(set)
            for p, c in links[low] | links[high]:
                incoming[c].add(p)
            for child in sorted(incoming):
                left = tuple(grouped[high].get(child, ()))
                right = tuple(item for p in sorted(incoming[child]) for item in grouped[low].get(p, ()))
                if self.gamma and left and right:
                    terms.append(MinTerm('energy', self.gamma/len(self.ordered), left, right))
        return np.asarray(unary), tuple(terms)

    def selected_by_layer(self, assignment):
        chosen = list(assignment)
        if len(chosen) != len(set(chosen)) or any(isinstance(i, bool) or not isinstance(i, numbers.Integral) or not 0 <= i < len(self.flat) for i in chosen):
            raise ValueError('invalid assignment indices')
        if len(set(self.peak_keys[i] for i in chosen)) != len(chosen):
            raise ValueError('one explanation per measured peak required')
        selected = [set() for _ in self.observations]
        for i in chosen:
            s, node = self.flat[i]
            selected[s].add(node['id'])
        return selected

    def ledger(self, assignment):
        """Independent original-node formula, never evaluates compiled terms."""
        selected = self.selected_by_layer(assignment)
        bases, masses, links, selected_weights, supported_weights = [], [], [], [], []
        for row, chosen in zip(self.observations, selected):
            graph = row['graph']; lookup = {n['id']: n for n in graph['nodes']}
            a = defaultdict(list); base = []; sw = []; supported_w = []
            for key in sorted(chosen):
                node = lookup[key]; w = graph['weights'][node['peak']]
                supported = node['root'] or any(p in chosen for p in node['parents'])
                base.append(w*(1-self.lambda_m*node['rho']**2) - self.kappa*w*(not supported))
                a[token(node)].append(w); sw.append(w)
                if supported: supported_w.append(w)
            bases.append(math.fsum(base)); masses.append({t: math.fsum(ws) for t, ws in a.items()})
            selected_weights.append(math.fsum(sw)); supported_weights.append(math.fsum(supported_w))
            links.append({(token(lookup[p]), token(n)) for n in graph['nodes'] for p in n['parents']})
        overlaps = [math.fsum(min(masses[s].get(t, 0.), masses[u].get(t, 0.)) for t in set(masses[s]) | set(masses[u])) for s, u in self.pairs]
        forward = []
        for low, high in self.ordered:
            incoming = defaultdict(set)
            for p, c in links[low] | links[high]: incoming[c].add(p)
            forward.append(math.fsum(min(masses[high].get(c, 0.), math.fsum(masses[low].get(p, 0.) for p in ps)) for c, ps in incoming.items()))
        base = math.fsum(bases)/len(bases)
        identity = self.beta*math.fsum(overlaps)/len(overlaps) if overlaps else 0.
        energy = self.gamma*math.fsum(forward)/len(forward) if forward else 0.
        return dict(score=base+identity+energy, base=base, identity=identity, energy=energy,
                    base_by_layer=bases, identity_by_pair=overlaps, energy_by_pair=forward,
                    selected_weight_by_layer=selected_weights, supported_weight_by_layer=supported_weights)

    def factor_score(self, assignment):
        self.selected_by_layer(assignment)
        chosen = set(assignment)
        return math.fsum(self.unary[i] for i in chosen) + math.fsum(t.coefficient*min(math.fsum(w for i, w in t.left if i in chosen), math.fsum(w for i, w in t.right if i in chosen)) for t in self.terms)

    def enumerate(self, limit=1000000):
        groups = defaultdict(list)
        for i, peak in enumerate(self.peak_keys): groups[peak].append(i)
        alternatives = [[None]+v for v in groups.values()]
        count = math.prod(map(len, alternatives))
        if count > limit: raise ValueError('enumeration size exceeds limit')
        best, best_score = [], 0.
        for row in product(*alternatives):
            chosen = sorted(i for i in row if i is not None)
            score = self.ledger(chosen)['score']
            if score > best_score or (score == best_score and (len(chosen), chosen) < (len(best), best)):
                best, best_score = chosen, score
        return dict(assignment=best, score=best_score, evaluations=count)

    def solve_milp(self, seconds=30.):
        """Monolithic alternative to production's component MILP; unscaled."""
        n, m = len(self.flat), len(self.terms)
        if not n: return dict(assignment=[], score=0., bound=0., certified=True, status=0, variables=0)
        groups = defaultdict(list)
        for i, peak in enumerate(self.peak_keys): groups[peak].append(i)
        matrix = lil_matrix((len(groups)+2*m, n+m))
        upper = np.zeros(len(groups)+2*m)
        for row, ids in enumerate(groups.values()):
            matrix[row, ids] = 1.; upper[row] = 1.
        for j, term in enumerate(self.terms):
            for side, values in enumerate((term.left, term.right)):
                r = len(groups)+2*j+side; matrix[r, n+j] = 1.
                for i, w in values: matrix[r, i] -= w
        c = -np.r_[self.unary, [t.coefficient for t in self.terms]]
        ub = np.r_[np.ones(n), [min(math.fsum(w for _, w in t.left), math.fsum(w for _, w in t.right)) for t in self.terms]]
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore', message='Unrecognized options detected')
            result = milp(c, integrality=np.r_[np.ones(n), np.zeros(m)], bounds=Bounds(np.zeros(n+m), ub),
                          constraints=LinearConstraint(matrix.tocsc(), -np.inf, upper),
                          options=dict(presolve=False, mip_rel_gap=0., time_limit=seconds, threads=1))
        if result.x is None:
            return dict(assignment=[], score=0., bound=None, certified=False, status=int(result.status), variables=n+m)
        chosen = np.flatnonzero(result.x[:n] > .5).tolist()
        score = self.ledger(chosen)['score']; compiled = self.factor_score(chosen)
        violation = max(float(np.max(matrix @ result.x-upper)), float(np.max(-result.x)), float(np.max(result.x-ub)), 0.)
        fractionality = float(np.max(np.abs(result.x[:n]-np.round(result.x[:n]))))
        dual = getattr(result, 'mip_dual_bound', None)
        bound = -float(dual) if dual is not None and math.isfinite(dual) else None
        valid = abs(score+float(result.fun)) <= 1e-8 and abs(score-compiled) <= 1e-10 and violation <= 1e-8 and fractionality <= 1e-8 and bound is not None and bound >= score-1e-8
        return dict(assignment=chosen, score=score, bound=bound, certified=bool(valid and result.status == 0 and bound-score <= 1e-8),
                    status=int(result.status), variables=n+m, maximum_primal_violation=violation, fractionality=fractionality,
                    objective_ledger_error=abs(score+float(result.fun)))

    def components(self):
        """Breadth-first connected components, independent of union-find."""
        adjacency = [set() for _ in self.flat]; grouped = defaultdict(list)
        for i, peak in enumerate(self.peak_keys): grouped[peak].append(i)
        blocks = list(grouped.values()) + [[i for i, _ in t.left+t.right] for t in self.terms if t.coefficient]
        for block in blocks:
            if not block: continue
            for i in block[1:]: adjacency[block[0]].add(i); adjacency[i].add(block[0])
        remaining = set(range(len(self.flat))); components = []
        while remaining:
            frontier = {min(remaining)}; component = set()
            while frontier:
                component.update(frontier); frontier = set.union(set(), *(adjacency[i] for i in frontier))-component
            remaining -= component; components.append(tuple(sorted(component)))
        return components


def match_all(fragment_masses, mz, proton_delta, h_mass):
    """Deliberately quadratic matching; preserves all provenance aliases."""
    result = []
    for peak, observed in enumerate(mz):
        tolerance = max(.01, 15e-6*observed)
        for fragment, mass in enumerate(fragment_masses):
            retained = float(np.float32(mass))
            for shift in range(-2, 3):
                residual = observed-proton_delta-shift*h_mass-retained
                if abs(residual) <= tolerance:
                    result.append((f'{peak:03d}:{fragment:06d}:{shift+2}', peak, residual/tolerance))
    return sorted(result)
