"""Annotation-conditioned availability, not molecular truth or a ranking model.

Every candidate keeps the same ordered observation universe. Metadata eligibility
does not execute a graph. Uncomputed/unsupported cells have no score. Interval
bounds describe possible completions of normalized algorithm outputs after empty
assignment retention, not statistical uncertainty or certified heuristic optima.
"""
from collections.abc import Mapping
import hashlib
import importlib.util
import json
import math
from numbers import Integral, Real
from pathlib import Path


PRIOR_CORE_SHA256 = 'e39c60cbc95a7048795e63580f2e042446deea4fd4e6f7ff61f5f0ecfaa36cb8'
SPECTRUM_FIELDS = {'row_id', 'precursor_mz', 'adduct', 'ionization_mode'}
SUPPORTED_ADDUCTS = frozenset(('[M+H]+', '[M-H]-'))
DOMINANCE_TOLERANCE = 1e-12


def _load_prior_core():
    for parent in Path(__file__).resolve().parents:
        source = parent / 'precursor_consistency_20261207' / 'consistency.py'
        if source.is_file():
            if hashlib.sha256(source.read_bytes()).hexdigest() != PRIOR_CORE_SHA256:
                raise RuntimeError('pinned precursor consistency source hash changed')
            spec = importlib.util.spec_from_file_location('pinned_precursor_consistency', source)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    raise RuntimeError('pinned precursor consistency source unavailable')


_prior = _load_prior_core()


def _number(value):
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def _items(values, name):
    if isinstance(values, (str, bytes, Mapping)):
        raise ValueError(name + ' must be a one-dimensional sequence')
    try:
        return list(values)
    except TypeError as error:
        raise ValueError(name + ' must be a one-dimensional sequence') from error


def _ids(values, name):
    result = []
    for value in _items(values, name):
        if isinstance(value, bool) or not isinstance(value, (str, Integral)):
            raise ValueError(name + ' must contain opaque string or integer IDs')
        result.append(int(value) if isinstance(value, Integral) else value)
    if len(set(result)) != len(result):
        raise ValueError(name + ' must be unique')
    return result


def build_ledger(candidate_ids, candidate_masses, spectra, adduct_table, ppm=10.):
    """Return a full candidate-by-spectrum ledger without executing a graph.

    The ppm predicate is the frozen F2 expression
    abs(candidate_mass - observed_neutral_mass) / observed_neutral_mass * 1e6
    <= ppm. This is not a searchsorted retrieval-boundary approximation. Valid
    but unsupported annotations retain a mass diagnostic, never eligibility.
    Invalid annotations retain their row, explicit reason and unknown mass.
    """
    tolerance = _number(ppm)
    if tolerance is None or not 0 < tolerance < 1e6:
        raise ValueError('ppm must be finite, positive and below one million')
    candidate_ids = _ids(candidate_ids, 'candidate_ids')
    candidate_masses = [_number(v) for v in _items(candidate_masses, 'candidate_masses')]
    if len(candidate_ids) != len(candidate_masses):
        raise ValueError('candidate_ids and candidate_masses lengths differ')
    if any(value is None or value <= 0 for value in candidate_masses):
        raise ValueError('candidate masses must be finite positive numbers')
    spectra = _items(spectra, 'spectra')
    for row in spectra:
        if not isinstance(row, Mapping) or set(row) != SPECTRUM_FIELDS:
            raise ValueError('spectra rows must contain only row_id, precursor_mz, adduct and ionization_mode')
    spectrum_ids = _ids([row['row_id'] for row in spectra], 'spectrum_ids')
    capabilities, statuses, masses, hypotheses = [], [], [], []
    for row in spectra:
        annotation = _prior.neutral_hypotheses(row['precursor_mz'], row['adduct'],
            row['ionization_mode'], adduct_table, include_double=False)
        hypothesis = annotation['hypotheses'][0] if annotation['hypotheses'] else None
        statuses.append(annotation['status'])
        hypotheses.append(dict(hypothesis) if hypothesis is not None else None)
        masses.append(hypothesis['neutral_mass'] if hypothesis is not None else None)
        capability = ('invalid_annotation' if hypothesis is None else
            'supported_annotation' if row['adduct'] in SUPPORTED_ADDUCTS else 'unsupported_adduct')
        capabilities.append(capability)
    mass_state = []
    for candidate_mass in candidate_masses:
        cells = []
        for observed_mass in masses:
            if observed_mass is None:
                cells.append('unknown')
            else:
                in_window = abs(candidate_mass - observed_mass) / observed_mass * 1e6 <= tolerance
                cells.append('in_window' if in_window else 'outside_window')
        mass_state.append(cells)
    metadata_eligible = [[state == 'in_window' and capability == 'supported_annotation'
        for state, capability in zip(cells, capabilities)] for cells in mass_state]
    return dict(candidate_ids=candidate_ids, candidate_masses=candidate_masses,
        spectrum_ids=spectrum_ids, row_capability=capabilities,
        annotation_status=statuses, annotated_neutral_mass=masses,
        annotation_hypotheses=hypotheses, mass_state=mass_state,
        metadata_eligible=metadata_eligible,
        scores=[[None for _ in spectrum_ids] for _ in candidate_ids],
        score_state=[['unknown' for _ in spectrum_ids] for _ in candidate_ids],
        graph_state=[['not_computed' for _ in spectrum_ids] for _ in candidate_ids],
        provenance=dict(schema='candidate_spectrum_compatibility_v1',
            prior_consistency_sha256=PRIOR_CORE_SHA256, ppm=tolerance,
            mass_rule='abs(candidate_mass-observed_neutral_mass)/observed_neutral_mass*1e6 <= ppm',
            matrix_order='candidate_ids rows; spectrum_ids columns',
            supported_adducts=sorted(SUPPORTED_ADDUCTS), graph_executed=False,
            automatic_charge_alternatives=False, annotations_confirmed=False,
            independent_replicates_claimed=False,
            outside_window_is_molecular_false=False))


def _objective(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('objective_id must name the comparable normalized algorithm-output scale')
    return value


def _weights(weights, size):
    if weights is None:
        values = [1.] * size
    else:
        values = [_number(value) for value in _items(weights, 'weights')]
    if len(values) != size or any(value is None or value < 0 for value in values):
        raise ValueError('weights must match the common spectrum set and be finite nonnegative numbers')
    scale = max(values)
    if scale <= 0:
        raise ValueError('common observation weights must have positive total')
    scaled = [value / scale for value in values]
    denominator = math.fsum(scaled)
    normalized = [value / denominator for value in scaled]
    # A common, deterministic roundoff adjustment, unrelated to score availability.
    largest = max(range(size), key=lambda i: normalized[i])
    normalized[largest] += 1. - math.fsum(normalized)
    return normalized


def _fingerprint(spectrum_ids, normalized_weights, objective_id):
    payload = dict(schema='common_observation_scope_v1', spectrum_ids=spectrum_ids,
        normalized_weights=normalized_weights, objective_id=objective_id)
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(',', ':'),
        allow_nan=False).encode('utf-8')).hexdigest()


def interval_bounds(scores, spectrum_ids, weights=None, objective_id='algorithm_graph_output_v1'):
    """Conservative completion bounds on one fixed nonempty observation universe.

    Known values are normalized algorithm outputs in [0,1]; None is unavailable,
    contributing [0,1]. NaN is invalid, not missing. Fixed weights use every
    retained observation, including unavailable cells. They must be selected
    once independently of candidate, availability and outcome. These envelopes
    are neither statistical confidence intervals nor molecular probabilities.
    """
    scores = _items(scores, 'scores')
    spectrum_ids = _ids(spectrum_ids, 'spectrum_ids')
    if not scores or len(scores) != len(spectrum_ids):
        raise ValueError('scores and spectrum_ids require the same nonempty observation universe')
    objective_id = _objective(objective_id)
    values = []
    for score in scores:
        value = None if score is None else _number(score)
        if score is not None and (value is None or not 0 <= value <= 1):
            raise ValueError('known scores must be finite numbers in [0,1]; only None is unknown')
        values.append(value)
    normalized = _weights(weights, len(scores))
    lower = math.fsum(weight * value for weight, value in zip(normalized, values) if value is not None)
    upper = math.fsum(weight * (value if value is not None else 1.) for weight, value in zip(normalized, values))
    coverage = math.fsum(weight for weight, value in zip(normalized, values) if value is not None)
    return dict(lower=lower, upper=upper, known_coverage=coverage,
        spectrum_count=len(spectrum_ids), spectrum_ids=spectrum_ids,
        normalized_weights=normalized, objective_id=objective_id,
        comparison_fingerprint=_fingerprint(spectrum_ids, normalized, objective_id),
        semantics='completion envelope for normalized algorithm output; not statistical uncertainty or molecular truth')


def _validate_bounds(bounds):
    if not isinstance(bounds, Mapping):
        raise ValueError('bounds must be an interval_bounds receipt')
    try:
        lower, upper, coverage = [_number(bounds[name]) for name in ('lower', 'upper', 'known_coverage')]
        ids = _ids(bounds['spectrum_ids'], 'spectrum_ids')
        weights = [_number(value) for value in _items(bounds['normalized_weights'], 'normalized_weights')]
        objective = _objective(bounds['objective_id'])
        if (lower is None or upper is None or coverage is None or
            not 0 <= lower <= upper <= 1 or not 0 <= coverage <= 1):
            raise ValueError('bounds must be finite ordered [0,1] values')
        if not ids or bounds['spectrum_count'] != len(ids) or len(weights) != len(ids):
            raise ValueError('bounds must retain the nonempty common observation universe')
        if any(value is None or value < 0 for value in weights) or abs(math.fsum(weights) - 1.) > 1e-12:
            raise ValueError('bounds weights must be nonnegative and normalized over the common universe')
        fingerprint = _fingerprint(ids, weights, objective)
        if bounds['comparison_fingerprint'] != fingerprint:
            raise ValueError('comparison fingerprint does not match its declared observation scope')
    except KeyError as error:
        raise ValueError('incomplete interval_bounds receipt') from error
    return lower, upper, fingerprint


def strict_preference(left_bounds, right_bounds):
    """Compare only matching scopes; overlapping/equal envelopes are unresolved.

    A fixed 1e-12 numerical guard makes near-boundary decisions conservative.
    This is a strict output-score preference, not a molecular identification.
    """
    left_lower, left_upper, left_scope = _validate_bounds(left_bounds)
    right_lower, right_upper, right_scope = _validate_bounds(right_bounds)
    if left_scope != right_scope:
        raise ValueError('cannot compare different observations, order, weights or objective')
    if left_lower > right_upper + DOMINANCE_TOLERANCE:
        return 'left'
    if right_lower > left_upper + DOMINANCE_TOLERANCE:
        return 'right'
    return 'unresolved'
