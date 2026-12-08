"""Metadata-only check of array-valued collision-energy measurements."""
import json
from collections import Counter
from pathlib import Path

import numpy as np

import build_bank
from features import energy_diagnostics
from audit_metadata import FIELDS, missing

HERE = Path(__file__).resolve().parent


def energy_array(value):
    try:
        return np.asarray([] if value is None else value, dtype=float).reshape(-1)
    except (ValueError, TypeError):
        return np.asarray([], dtype=float)


def main():
    groups, spectra, _, _, _, _, _, _, sources = build_bank.load_opened()
    census_path = build_bank.WORK / "evidence/fragment-f2/common-spectrum-census.json"
    census = json.loads(census_path.read_text())
    freeze = json.loads((HERE / "full-feature-freeze.json").read_text())
    if sources != freeze["inputs"] or build_bank.sha(census_path) != freeze["original_census_sha256"]:
        raise AssertionError("frozen metadata inputs changed")
    rows = {key: build_bank.baseline_rows(frame) for key, frame in spectra.groupby("official_key", sort=False)}
    raw_types = Counter()
    lengths = Counter()
    distinct = Counter()
    patterns = Counter()
    counts = dict(rows=0, malformed_or_empty=0, all_values_valid=0, singleton_distinct_energy=0,
                  multiple_distinct_energies=0, original_builder_known=0,
                  singleton_slope_queries=0, singleton_slope_rows=0,
                  singleton_slope_queries_with_unknown_stratum=0, singleton_slope_rows_with_unknown_stratum=0,
                  known_strata_only_singleton_slope_queries=0, known_strata_only_singleton_slope_rows=0)
    affected = []
    for qi, (group, record) in enumerate(zip(groups, census["records"])):
        if record["index"] != qi or record["key"] != group["key"]:
            raise AssertionError("query alignment changed")
        source = rows.get(group["key"], [])
        current = [source[index] for index in record["common_indices"]]
        scalar = []
        strata = []
        unknown = []
        for row in current:
            raw = row.get("collision_energy_ev")
            values = energy_array(raw)
            valid = len(values) > 0 and np.isfinite(values).all() and np.all(values >= 0)
            unique = np.unique(values) if valid else np.asarray([])
            counts["rows"] += 1
            counts["malformed_or_empty"] += int(not valid)
            counts["all_values_valid"] += int(valid)
            counts["singleton_distinct_energy"] += int(len(unique) == 1)
            counts["multiple_distinct_energies"] += int(len(unique) > 1)
            counts["original_builder_known"] += int(np.isfinite(build_bank.energy_value(raw)))
            raw_types[type(raw).__name__] += 1
            lengths[str(len(values))] += 1
            distinct[str(len(unique))] += 1
            if valid:
                patterns[tuple(float(x) for x in values)] += 1
            scalar.append(float(unique[0]) if len(unique) == 1 else np.nan)
            strata.append(tuple(build_bank.metadata_value(row.get(field)) for field in FIELDS))
            unknown.append(any(missing(row.get(field)) for field in FIELDS))
        unknown = np.asarray(unknown, bool)
        diagnostic = energy_diagnostics(scalar, strata)
        strict = energy_diagnostics([np.nan if m else e for m, e in zip(unknown, scalar)], strata)
        used_unknown = diagnostic["used"] & unknown
        counts["singleton_slope_queries"] += int(diagnostic["used"].any())
        counts["singleton_slope_rows"] += int(diagnostic["used"].sum())
        counts["singleton_slope_queries_with_unknown_stratum"] += int(used_unknown.any())
        counts["singleton_slope_rows_with_unknown_stratum"] += int(used_unknown.sum())
        counts["known_strata_only_singleton_slope_queries"] += int(strict["used"].any())
        counts["known_strata_only_singleton_slope_rows"] += int(strict["used"].sum())
        if used_unknown.any():
            affected.append(dict(query_index=qi, slope_unknown_rows=int(used_unknown.sum())))
    if counts["rows"] != census["common_spectra"]:
        raise AssertionError("common cohort count changed")
    report = dict(scope="metadata-only; no new rank outcomes, fitting or fresh holdout access",
                  counts=counts, raw_types=dict(raw_types), array_lengths=dict(lengths), valid_distinct_energy_counts=dict(distinct),
                  most_common_energy_arrays=[dict(values=list(key), rows=value) for key, value in patterns.most_common(20)],
                  slope_unknown_queries=affected,
                  proposed_scalar_rule="Use scalar only when input has one distinct, finite, nonnegative measured energy; retain complete raw vector; never average different exposures into an invented scalar.",
                  sources=dict(script=build_bank.sha(Path(__file__)), census=build_bank.sha(census_path),
                               full_feature_freeze=build_bank.sha(HERE / "full-feature-freeze.json")),
                  fresh_measurements_loaded=False)
    build_bank.write(HERE / "energy-shape-audit.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
