"""F3 features: retain spectrum structure before a fixed, label-free summary.

The graph is a candidate explanation hypothesis, not a measured reaction tree.
Energy regressions describe association within instrument/adduct/source strata;
they are not time derivatives or evidence for a causal fragmentation sequence.
"""
from __future__ import annotations

import math
from collections import defaultdict

import numpy as np

BASE_NAMES = (
    "unary_score", "log_unique_masses", "log_explanations", "ambiguous_weight",
    "score_minus_unary", "coverage_forgone", "supported_selected_weight",
    "weighted_signed_ppm_sd",
)
TOPOLOGY_NAMES = (
    "root_selected_weight", "parent_supported_nonroot_weight",
    "root_reachable_nonroot_weight", "rooted_weighted_shortest_depth",
)
SPECTRUM_NAMES = BASE_NAMES + TOPOLOGY_NAMES
FEATURE_NAMES = (
    tuple("mean_" + n for n in SPECTRUM_NAMES)
    + tuple("sd_" + n for n in SPECTRUM_NAMES)
    + tuple("energy_slope_" + n for n in SPECTRUM_NAMES)
    + ("known_energy_fraction", "slope_used_fraction")
)
B1_RICH_INDICES = tuple(range(4)) + tuple(range(12, 16)) + tuple(range(24, 28)) + (36, 37)


def selected_topology(graph, assignment):
    """Return four selected-subgraph descriptors, with one peak counted once.

    Roots have depth zero. A nonroot is reachable only through an entirely
    selected path from a selected root. Its depth is the shortest such path.
    Unreachable nodes contribute no rooted depth. Parent support alone does
    not imply root reachability: an orphan selected parent can support a child.
    Weighted depth is sum(w_peak * depth), not a conditional mean; absent
    rooted evidence therefore contributes zero, not a fabricated distance.
    The DAG and per-peak exclusivity contracts are checked by Problem.ledger.
    """
    from casmi.fragment_score import Problem

    Problem(graph).ledger(assignment)
    selected = set(assignment)
    lookup = {n.id: n for n in graph.nodes}
    parents = {key: set(lookup[key].parents).intersection(selected) for key in selected}
    pending = set(selected)
    depth = {}
    while pending:
        ready = sorted(key for key in pending if parents[key].issubset(depth))
        if not ready:
            raise ValueError("selected relationship graph is cyclic")
        for key in ready:
            node = lookup[key]
            reachable_parent_depths = [depth[p] for p in parents[key] if depth[p] is not None]
            depth[key] = (0 if node.root else
                          min(reachable_parent_depths) + 1 if reachable_parent_depths else None)
        pending.difference_update(ready)
    roots = supported = reachable = weighted_depth = 0.0
    for key in sorted(selected):
        node = lookup[key]
        weight = graph.weights[node.peak]
        if node.root:
            roots += weight
        elif parents[key]:
            supported += weight
        if not node.root and depth[key] is not None:
            reachable += weight
        if depth[key] is not None:
            weighted_depth += weight * depth[key]
    return np.asarray([roots, supported, reachable, weighted_depth], dtype=float)


def per_spectrum(graph, assignment, mz, unique_count, kappa):
    """Exact F2 eight-vector followed by selected-subgraph descriptors."""
    from casmi.f2_fragment_rank import features as f2_features

    return np.r_[f2_features(graph, assignment, mz, unique_count, kappa),
                 selected_topology(graph, assignment)]


def _energy(value):
    # Missing/non-numeric/negative energies are unavailable, never row indices.
    try:
        value = float(value)
    except (TypeError, ValueError):
        return float("nan")
    return value if math.isfinite(value) and value >= 0 else float("nan")


def energy_diagnostics(energies, strata):
    """Shared, label-free mask and centered real-energy denominator.

    strata must encode (adduct, ionization_mode, instrument_type, ingest_lib).
    Unknown metadata remains an explicit unknown component; no known distinct
    stratum is pooled with another. The caller retains those source values.
    """
    energies = list(energies)
    strata = list(strata)
    if len(energies) != len(strata):
        raise ValueError("energy/stratum length mismatch")
    measured = np.asarray([_energy(value) for value in energies], dtype=float)
    known = np.isfinite(measured)
    groups = defaultdict(list)
    for index, key in enumerate(strata):
        if not isinstance(key, (list, tuple)) or len(key) != 4:
            raise ValueError("strata require adduct, ion mode, instrument and source")
        if known[index]:
            groups[tuple(key)].append(index)
    centered = np.zeros(len(measured), dtype=float)
    used = np.zeros(len(measured), dtype=bool)
    qualifying = []
    for key, indices in groups.items():
        if len(indices) < 2:
            continue
        current = measured[indices]
        if np.max(current) == np.min(current):
            continue
        centered[indices] = current - np.mean(current)
        used[indices] = True
        qualifying.append((key, np.asarray(indices, dtype=int)))
    return dict(measured=measured, known=known, used=used,
                centered=centered, denominator=float(centered @ centered),
                qualifying=qualifying)


def aggregate(rows, energies, strata):
    """12 means + 12 population SDs + 12 pooled within-stratum slopes + masks.

    Each slope equals sum_g sum_i (E_i-Ebar_g)(x_i-xbar_g) divided by
    sum_g sum_i (E_i-Ebar_g)^2. Only known energies in strata with >=2 distinct
    measured energies contribute. Units are feature units/eV. No energy-order
    sorting, label use, learned cutoffs or invented energies occur here.

    A missing slope is encoded as zero plus explicit availability fractions.
    These query-level fractions cancel under candidate centering; they are
    disclosure/missingness columns, not a claim that missing slopes were measured
    as zero. Per-spectrum arrays and metadata remain the primary retained data.
    """
    rows = np.asarray(rows, dtype=float)
    if rows.size == 0 and rows.ndim == 1:
        rows = np.empty((0, len(SPECTRUM_NAMES)), dtype=float)
    if rows.ndim != 2 or rows.shape[1] != len(SPECTRUM_NAMES):
        raise ValueError("per-spectrum rows must have 12 columns")
    if not np.isfinite(rows).all():
        raise ValueError("nonfinite spectrum features")
    diagnostic = energy_diagnostics(energies, strata)
    if len(rows) != len(diagnostic["measured"]):
        raise ValueError("feature/energy length mismatch")
    if not len(rows):
        return np.zeros(len(FEATURE_NAMES), dtype=float)
    slopes = np.zeros(len(SPECTRUM_NAMES), dtype=float)
    if diagnostic["denominator"] > 0:
        numerator = np.zeros(len(SPECTRUM_NAMES), dtype=float)
        for _, indices in diagnostic["qualifying"]:
            x = rows[indices] - rows[indices].mean(axis=0)
            numerator += diagnostic["centered"][indices] @ x
        slopes = numerator / diagnostic["denominator"]
    return np.r_[rows.mean(axis=0), rows.std(axis=0, ddof=0), slopes,
                 diagnostic["known"].mean(), diagnostic["used"].mean()]


def relationship_ablation(graph):
    """Delete observed parent links while preserving roots, nodes and matches."""
    from dataclasses import replace

    return replace(graph, nodes=tuple(replace(node, parents=()) for node in graph.nodes))
