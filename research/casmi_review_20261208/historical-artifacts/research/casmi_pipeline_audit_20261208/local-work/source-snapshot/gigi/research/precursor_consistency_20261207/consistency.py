"""Measured-input precursor diagnostics, independent of labels and candidate catalogs.

Hypotheses are annotation-conditioned possibilities, never charge determinations.
MS2 peak loss is a separate ledger and is not evidence that a charge is correct.
"""
from collections.abc import Mapping
import math
from numbers import Real


ALLOWED_DOUBLE = {'[M+H]+': '[M+2H]2+', '[M-H]-': '[M-2H]2-'}
MEASURED_FIELDS = {'precursor_mz', 'adduct', 'ionization_mode'}


def _number(value):
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def _mode_sign(mode):
    if isinstance(mode, bool):
        return None
    if isinstance(mode, str):
        mode = mode.strip().lower()
        if mode in ('positive', 'pos', '+', '1', '+1'):
            return 1
        if mode in ('negative', 'neg', '-', '-1'):
            return -1
    elif isinstance(mode, Real) and mode in (-1, 1):
        return int(mode)
    return None


def _entry(adduct_table, adduct):
    if not isinstance(adduct_table, Mapping):
        return None
    item = adduct_table.get(adduct)
    if not isinstance(item, (tuple, list)) or len(item) != 4:
        return None
    values = [_number(value) for value in item]
    if any(value is None for value in values):
        return None
    n, z, delta, sign = values
    if n <= 0 or z <= 0 or not n.is_integer() or not z.is_integer() or sign not in (-1, 1):
        return None
    return int(n), int(z), delta, int(sign)


def _hypothesis(mz, adduct, mode_sign, adduct_table, origin):
    entry = _entry(adduct_table, adduct)
    if entry is None:
        return 'invalid_adduct_table_entry', None
    n, z, delta, sign = entry
    if sign != mode_sign:
        return 'polarity_mismatch', None
    neutral_mass = (mz * z - delta) / n
    if not math.isfinite(neutral_mass):
        return 'nonfinite_neutral_mass', None
    if neutral_mass <= 0:
        return 'nonpositive_neutral_mass', None
    return 'ok', dict(adduct=adduct, neutral_mass=neutral_mass, n=n, z=z,
                      delta=delta, sign=sign, origin=origin, status='unconfirmed')


def neutral_hypotheses(mz, adduct, mode, adduct_table, include_double=False):
    """Return annotated neutral mass and, optionally, one narrowly allowed alternative.

    Table values are (molecular multiplicity n, absolute charge z, mass delta,
    polarity sign). Mass is (mz*z-delta)/n. No truth, catalog or peak input exists.
    A refusal has an explicit status and an empty hypotheses list. A missing or
    invalid optional alternative leaves the valid annotated hypothesis intact.
    """
    value = _number(mz)
    if value is None or value <= 0:
        return dict(status='invalid_precursor_mz', hypotheses=[], notes=[])
    if not isinstance(adduct, str) or not isinstance(adduct_table, Mapping) or adduct not in adduct_table:
        return dict(status='unknown_adduct', hypotheses=[], notes=[])
    mode_sign = _mode_sign(mode)
    if mode_sign is None:
        return dict(status='unknown_mode', hypotheses=[], notes=[])
    status, original = _hypothesis(value, adduct, mode_sign, adduct_table, 'annotated')
    if status != 'ok':
        return dict(status=status, hypotheses=[], notes=[])
    hypotheses = [original]
    notes = []
    target = ALLOWED_DOUBLE.get(adduct)
    if include_double and target is not None:
        if target not in adduct_table:
            notes.append('alternative_unavailable')
        else:
            alternative_status, alternative = _hypothesis(value, target, mode_sign, adduct_table, 'charge_alternative')
            if alternative_status != 'ok':
                notes.append('alternative_' + alternative_status)
            elif alternative['n'] != 1 or alternative['z'] != 2:
                notes.append('alternative_not_doubly_charged_monomer')
            else:
                hypotheses.append(alternative)
    return dict(status='ok', hypotheses=hypotheses, notes=notes)


def _exact_key(value):
    if isinstance(value, bool):
        return ('bool', value)
    if isinstance(value, Real) and math.isnan(float(value)):
        return ('invalid_nan',)
    try:
        hash(value)
    except TypeError:
        return ('invalid_unhashable', type(value).__name__, repr(value))
    return value


def consistency_summary(rows, adduct_table, ppm=10.):
    """Summarize distinct annotated masses without altering any row or annotation.

    Exact (mz, adduct, mode) duplicates do not increase distinct counts. Distinct
    metadata values are not claimed to be independent physical replicates.
    no_common_mass is true only if the per-mass +/-ppm intervals do not intersect;
    outside_tolerance is an explicit alias. spread_ppm uses the min/max midpoint
    denominator and is descriptive, not the consistency decision threshold.
    """
    tolerance = _number(ppm)
    if tolerance is None or not 0 < tolerance < 1e6:
        raise ValueError('ppm must be finite, positive and smaller than one million')
    rows = list(rows)
    seen, valid, species, statuses = {}, [], set(), []
    for index, row in enumerate(rows):
        if not isinstance(row, Mapping) or set(row) != MEASURED_FIELDS:
            raise ValueError('rows must contain only precursor_mz, adduct and ionization_mode')
        key = tuple(_exact_key(row[name]) for name in ('precursor_mz', 'adduct', 'ionization_mode'))
        result = neutral_hypotheses(row['precursor_mz'], row['adduct'], row['ionization_mode'], adduct_table)
        mass = result['hypotheses'][0]['neutral_mass'] if result['hypotheses'] else None
        statuses.append(dict(input_index=index, status=result['status'],
                             duplicate_of=seen.get(key), neutral_mass=mass))
        if key in seen:
            continue
        seen[key] = index
        if result['status'] == 'ok':
            valid.append(mass)
            species.add(row['adduct'])
    low = high = minimum = maximum = spread = no_common_mass = None
    if valid:
        minimum, maximum = min(valid), max(valid)
        spread = (maximum - minimum) / (0.5 * maximum + 0.5 * minimum) * 1e6
        low = max(mass * (1 - tolerance * 1e-6) for mass in valid)
        high = min(mass * (1 + tolerance * 1e-6) for mass in valid)
        if not math.isfinite(low) or not math.isfinite(high):
            raise ValueError('neutral-mass tolerance interval is nonfinite')
        no_common_mass = low > high
    status = ('no_valid_annotations' if not valid else
              'single_valid_annotation' if len(valid) == 1 else 'multiple_distinct_annotations')
    return dict(status=status, input_rows=len(rows), distinct_rows=len(seen),
        duplicate_rows=len(rows) - len(seen), valid_distinct_rows=len(valid),
        original_species_count=len(species), mass_min=minimum, mass_max=maximum,
        spread_ppm=spread, ppm=tolerance, common_interval_low=low, common_interval_high=high,
        no_common_mass=no_common_mass, outside_tolerance=no_common_mass,
        row_statuses=statuses)


def peak_cutoff_ledger(mz, intensity, precursor_mz):
    """Measure exactly the high-m/z loss from the baseline's precursor+2 filter.

    Inputs must be aligned finite raw arrays with positive masses and nonnegative
    intensities. No dropping, normalization, floor or charge inference occurs.
    The zero-total-intensity fraction is unavailable (None), not an invented zero.
    """
    precursor = _number(precursor_mz)
    if precursor is None or precursor <= 0:
        raise ValueError('precursor_mz must be finite and positive')
    try:
        mz, intensity = list(mz), list(intensity)
    except TypeError as error:
        raise ValueError('mz and intensity must be aligned one-dimensional arrays') from error
    if len(mz) != len(intensity):
        raise ValueError('mz and intensity lengths differ')
    masses, weights = [_number(value) for value in mz], [_number(value) for value in intensity]
    if any(value is None or value <= 0 for value in masses):
        raise ValueError('mz values must be finite and positive')
    if any(value is None or value < 0 for value in weights):
        raise ValueError('intensity values must be finite and nonnegative')
    cutoff = precursor + 2.
    removed = [value > cutoff for value in masses]
    try:
        total = math.fsum(weights)
        removed_total = math.fsum(weight for weight, discard in zip(weights, removed) if discard)
    except OverflowError as error:
        raise ValueError('total intensity must be finite') from error
    if not math.isfinite(total) or not math.isfinite(removed_total):
        raise ValueError('total intensity must be finite')
    return dict(status='ok' if total > 0 else 'no_positive_intensity',
        cutoff_mz=cutoff, peak_count=len(masses), positive_peak_count=sum(weight > 0 for weight in weights),
        removed_peak_count=sum(removed),
        removed_positive_peak_count=sum(discard and weight > 0 for discard, weight in zip(removed, weights)),
        total_positive_intensity=total, removed_positive_intensity=removed_total,
        removed_intensity_fraction=removed_total / total if total > 0 else None)
