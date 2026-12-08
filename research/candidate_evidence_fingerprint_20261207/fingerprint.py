"""Within-candidate fragment/relationship correspondence across measured views.

Fragment indices are opaque identities, never numeric ranking features. The
same candidate enumeration must be used across views. Parent relationships are
model hypotheses, not observed reaction trajectories. Missing observations are
not negative observations; an incomplete eligible pair set disables that block.
"""
from collections import defaultdict
from itertools import combinations
import math

import numpy as np

FEATURE_NAMES = (
    'pair_token_overlap_mean', 'pair_root_overlap_mean', 'pair_edge_overlap_mean',
    'pair_token_overlap_sd', 'pair_root_overlap_sd', 'pair_edge_overlap_sd',
    'energy_token_overlap_mean', 'energy_edge_overlap_mean',
    'energy_low_parent_high_child_mean', 'energy_high_parent_low_child_mean',
    'comparable_pair_fraction', 'energy_pair_fraction',
    'pair_scores_available', 'energy_scores_available',
)
UNKNOWN = frozenset(('', 'unknown', '<unknown>', 'none', 'null', 'nan', 'na', 'n/a', '<na>', 'unspecified', 'not available'))


def _token(identifier):
    parts = identifier.split(':')
    if len(parts) != 3:
        raise ValueError('expected stable peak:fragment:shift token ID')
    try:
        peak, fragment, shift = map(int, parts)
    except (TypeError, ValueError) as error:
        raise ValueError('invalid graph token ID') from error
    if min(peak, fragment) < 0 or not 0 <= shift <= 4:
        raise ValueError('invalid graph token coordinate')
    return fragment, shift


def describe_spectrum(graph, assignment, tokens=None):
    """Describe one solver's assignment on a shared graph without fitting.

    Every selected peak contributes once to its fragment token. Child weight is
    divided among distinct selected parent tokens so edge mass stays <=1.
    Full hypothesis edges remain separate from selected edge mass, allowing a
    candidate's already-declared relation to be checked across two views.
    """
    from casmi.fragment_score import Problem
    assignment = tuple(assignment)
    Problem(graph).ledger(assignment)
    nodes = {node.id: node for node in graph.nodes}
    if tokens is None:
        tokens = {key: _token(key) for key in nodes}
    else:
        tokens = dict(tokens)
    if set(tokens) != set(nodes):
        raise ValueError('token map must cover the full graph exactly')
    try:
        for value in tokens.values():
            hash(value)
    except TypeError as error:
        raise ValueError('fragment tokens must be hashable identities') from error
    selected = set(assignment)
    atom_weights, root_weights, edge_weights = defaultdict(float), defaultdict(float), defaultdict(float)
    hypothesis_edges = set()
    for node in graph.nodes:
        child = tokens[node.id]
        for parent in node.parents:
            hypothesis_edges.add((tokens[parent], child))
        if node.id not in selected:
            continue
        weight = float(graph.weights[node.peak])
        atom_weights[child] += weight
        if node.root:
            root_weights[child] += weight
        parents = {tokens[parent] for parent in node.parents if parent in selected}
        if parents:
            for parent in parents:
                edge_weights[parent, child] += weight / len(parents)
    return dict(selected=dict(atom_weights), roots=dict(root_weights),
                edges=dict(edge_weights), hypothesis_edges=frozenset(hypothesis_edges))


def _metadata_complete(key):
    if not isinstance(key, (list, tuple)) or len(key) != 4:
        raise ValueError('strata require adduct, polarity, instrument and source')
    if any(isinstance(value, (float, np.floating)) and not math.isfinite(float(value)) for value in key):
        return False
    return all(value is not None and str(value).strip().casefold() not in UNKNOWN for value in key)


def _energy(raw):
    try:
        values = np.asarray([] if raw is None else raw, dtype=float).reshape(-1)
    except (ValueError, TypeError):
        return None
    if not len(values) or not np.isfinite(values).all() or np.any(values < 0):
        return None
    unique = np.unique(values)
    return float(unique[0]) if len(unique) == 1 else None


def _overlap(left, right):
    return math.fsum(min(value, right.get(token, 0.)) for token, value in left.items())


def _cross_parent_child(parents, children, hypothesis_edges):
    by_child = defaultdict(set)
    for parent, child in hypothesis_edges:
        by_child[child].add(parent)
    return math.fsum(min(weight, math.fsum(parents.get(parent, 0.) for parent in by_child[child]))
                     for child, weight in children.items())


def _namespace(descriptor, view):
    # Separate namespaces erase only cross-view identity, not within-view edges.
    token = lambda item: (view, item)
    return dict(selected={token(k):v for k,v in descriptor['selected'].items()},
                roots={token(k):v for k,v in descriptor['roots'].items()},
                edges={(token(p),token(c)):v for (p,c),v in descriptor['edges'].items()},
                hypothesis_edges=frozenset((token(p),token(c)) for p,c in descriptor['hypothesis_edges']))


def fingerprint(descriptors, raw_energies, strata, identity_removed=False):
    """Fourteen fixed coordinates with explicit block availability.

    Pair eligibility is metadata-only and shared across candidates/methods.
    Unknown metadata never matches unknown. Mixed/unknown/equal energies cannot
    create an ordered energy pair. Pair means use the complete eligible set;
    any missing descriptor disables its entire feature block, rather than
    changing the denominator. Zero-filled unavailable blocks are placeholders
    whose two explicit availability flags must be retained by the caller.
    """
    descriptors, raw_energies, strata = list(descriptors), list(raw_energies), list(strata)
    size = len(descriptors)
    if len(raw_energies) != size or len(strata) != size:
        raise ValueError('descriptor, energy and stratum axes differ')
    complete = [_metadata_complete(key) for key in strata]
    energies = [_energy(value) for value in raw_energies]
    if identity_removed:
        descriptors = [_namespace(d,i) if d is not None else None for i,d in enumerate(descriptors)]
    pairs = [(i,j) for i,j in combinations(range(size),2)
             if complete[i] and complete[j] and tuple(strata[i]) == tuple(strata[j])]
    energy_pairs = [(i,j) if energies[i] < energies[j] else (j,i)
                    for i,j in pairs if energies[i] is not None and energies[j] is not None
                    and energies[i] != energies[j]]
    pair_available = bool(pairs) and all(descriptors[i] is not None and descriptors[j] is not None for i,j in pairs)
    energy_available = bool(energy_pairs) and all(descriptors[i] is not None and descriptors[j] is not None for i,j in energy_pairs)
    values = np.zeros(len(FEATURE_NAMES), dtype=float)
    if pair_available:
        rows = np.asarray([[_overlap(descriptors[i][name],descriptors[j][name])
                            for name in ('selected','roots','edges')] for i,j in pairs])
        values[:3] = rows.mean(axis=0)
        values[3:6] = rows.std(axis=0, ddof=0)
    if energy_available:
        rows = []
        for low, high in energy_pairs:
            left, right = descriptors[low], descriptors[high]
            hypothesis_edges = left['hypothesis_edges'] | right['hypothesis_edges']
            rows.append([_overlap(left['selected'],right['selected']),
                         _overlap(left['edges'],right['edges']),
                         _cross_parent_child(left['selected'],right['selected'],hypothesis_edges),
                         _cross_parent_child(right['selected'],left['selected'],hypothesis_edges)])
        values[6:10] = np.asarray(rows).mean(axis=0)
    denominator = size * (size - 1) / 2
    values[10:] = (len(pairs)/denominator if denominator else 0.,
                   len(energy_pairs)/denominator if denominator else 0.,
                   float(pair_available), float(energy_available))
    if not np.isfinite(values).all() or np.any(values < -1e-12) or np.any(values > 1+1e-12):
        raise ValueError('fingerprint outside normalized output bounds')
    return dict(values=values, names=FEATURE_NAMES, pair_count=len(pairs),
                energy_pair_count=len(energy_pairs), pair_scores_available=pair_available,
                energy_scores_available=energy_available)
