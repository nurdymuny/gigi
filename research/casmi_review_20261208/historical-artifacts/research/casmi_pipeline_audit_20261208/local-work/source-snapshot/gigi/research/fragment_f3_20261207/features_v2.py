"""Label-blind amendment for array-valued measured collision energies.

The frozen v1 per-spectrum features and solver outputs are unchanged. This
module only decodes actual metadata and reaggregates retained spectrum rows.
Never replace a mixed-energy acquisition by its mean collision energy.
"""
from __future__ import annotations

import math

import numpy as np

from features import (BASE_NAMES, TOPOLOGY_NAMES, SPECTRUM_NAMES, FEATURE_NAMES,
                      B1_RICH_INDICES, per_spectrum, selected_topology,
                      relationship_ablation)
from features import aggregate as _base_aggregate
from features import energy_diagnostics as _base_energy_diagnostics

UNKNOWN_METADATA = frozenset({"", "unknown", "<unknown>", "none", "null", "nan",
                              "na", "n/a", "<na>", "unspecified", "not available"})


def decode_energy(raw):
    """Retain raw vector; expose a scalar only for one measured energy value.

    A repeated value such as [20, 20] has one distinct energy and is usable.
    A vector such as [20, 40, 60] is a mixed exposure and has no scalar slope
    coordinate. Any negative/nonfinite value invalidates the scalar; values
    are not silently discarded to turn an invalid vector into a singleton.
    """
    try:
        values = np.asarray([] if raw is None else raw, dtype=float).reshape(-1)
    except (TypeError, ValueError):
        return dict(raw_values=[], scalar=float("nan"), status="invalid", input_type=type(raw).__name__)
    result = dict(raw_values=values.tolist(), scalar=float("nan"),
                  status="missing", input_type=type(raw).__name__)
    if not len(values):
        return result
    if not np.isfinite(values).all() or np.any(values < 0):
        result["status"] = "invalid"
        return result
    unique = np.unique(values)
    if len(unique) != 1:
        result["status"] = "mixed_energy"
        return result
    result["scalar"] = float(unique[0])
    result["status"] = "single_energy"
    return result


def metadata_complete(key):
    """Unknown==unknown is not evidence of shared measurement conditions."""
    if not isinstance(key, (tuple, list)) or len(key) != 4:
        raise ValueError("strata require adduct, ion mode, instrument and source")
    for value in key:
        if value is None:
            return False
        if isinstance(value, (float, np.floating)) and not math.isfinite(float(value)):
            return False
        if str(value).strip().casefold() in UNKNOWN_METADATA:
            return False
    return True


def energy_diagnostics(energies, strata):
    energies, strata = list(energies), list(strata)
    if len(energies) != len(strata):
        raise ValueError("energy/stratum length mismatch")
    decoded = [decode_energy(raw) for raw in energies]
    scalar = np.asarray([entry["scalar"] for entry in decoded], dtype=float)
    complete = np.asarray([metadata_complete(key) for key in strata], dtype=bool)
    slope_scalar = np.where(complete, scalar, np.nan)
    result = _base_energy_diagnostics(slope_scalar, strata)
    # A known energy is still known if its instrument/source is missing. Only
    # slope participation is restricted by complete conditioning metadata.
    result.update(measured=scalar, known=np.isfinite(scalar), metadata_complete=complete,
                  slope_scalar=slope_scalar, decoded=decoded)
    return result


def aggregate(rows, energies, strata):
    """Same 38 columns; strict real-energy slopes from preserved raw vectors."""
    energies, strata = list(energies), list(strata)
    diagnostic = energy_diagnostics(energies, strata)
    result = _base_aggregate(rows, diagnostic["slope_scalar"], strata)
    result[36] = float(diagnostic["known"].mean()) if len(energies) else 0.0
    return result


strictaggregate = aggregate
