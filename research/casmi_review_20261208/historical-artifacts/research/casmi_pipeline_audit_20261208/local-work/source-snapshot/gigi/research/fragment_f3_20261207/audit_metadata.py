"""Read-only, label-free metadata audit on the guarded opened F2 cohort.

No model is fitted, ranked or selected. The shared load_opened() gate checks
identities against the sealed reservation before opened spectrum arrays load.
Only metadata and the frozen common-spectrum indices enter this audit.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

import build_bank
from features import energy_diagnostics

HERE = Path(__file__).resolve().parent
FIELDS = ("adduct", "ionization_mode", "instrument_type", "ingest_lib")
UNKNOWN = {"", "unknown", "<unknown>", "none", "null", "nan", "na", "n/a", "<na>", "unspecified", "not available"}


def missing(value):
    return build_bank.metadata_value(value).strip().casefold() in UNKNOWN


def raw_kind(value):
    if value is None:
        return "None"
    try:
        if pd.isna(value):
            return "NaN_or_NA"
    except (TypeError, ValueError):
        pass
    return "literal:" + str(value)


def main():
    groups, spectra, _, _, _, _, _, _, sources = build_bank.load_opened()
    census_path = build_bank.WORK / "evidence/fragment-f2/common-spectrum-census.json"
    census = json.loads(census_path.read_text())
    freeze = json.loads((HERE / "full-feature-freeze.json").read_text())
    if sources != freeze["inputs"]:
        raise AssertionError("opened input source hashes differ from frozen full bank")
    if build_bank.sha(census_path) != freeze["original_census_sha256"]:
        raise AssertionError("common-spectrum census changed")
    if build_bank.sha(HERE / "build_bank.py") != freeze["source_files"]["build_bank.py"]:
        raise AssertionError("builder source changed")
    if build_bank.sha(HERE / "features.py") != freeze["source_files"]["features.py"]:
        raise AssertionError("feature source changed")
    rows = {key: build_bank.baseline_rows(frame) for key, frame in spectra.groupby("official_key", sort=False)}
    common_total = eligible_queries = eligible_rows = strict_eligible_queries = strict_eligible_rows = 0
    any_unknown_rows = unknown_used_rows = unknown_used_queries = 0
    known_energy_rows = 0
    field_counts = {field: dict(unknown_rows=0, unknown_used_rows=0, queries_with_unknown=set(),
                               normalized=Counter(), raw_unknown=Counter()) for field in FIELDS}
    affected = []
    for qi, (group, record) in enumerate(zip(groups, census["records"])):
        if record["index"] != qi or record["key"] != group["key"]:
            raise AssertionError("query/census alignment changed")
        source = rows.get(group["key"], [])
        if len(source) != record["source_spectra"]:
            raise AssertionError("source spectrum ordering/count changed")
        current = [source[index] for index in record["common_indices"]]
        if len(current) != record["common_spectra"]:
            raise AssertionError("common-spectrum count changed")
        energies = [build_bank.energy_value(row.get("collision_energy_ev")) for row in current]
        strata = [tuple(build_bank.metadata_value(row.get(field)) for field in FIELDS) for row in current]
        masks = np.asarray([[missing(row.get(field)) for field in FIELDS] for row in current], bool).reshape((-1, 4))
        any_missing = masks.any(axis=1)
        diagnostic = energy_diagnostics(energies, strata)
        strict_energies = [np.nan if mask else energy for mask, energy in zip(any_missing, energies)]
        strict = energy_diagnostics(strict_energies, strata)
        common_total += len(current)
        known_energy_rows += int(diagnostic["known"].sum())
        eligible_rows += int(diagnostic["used"].sum())
        eligible_queries += int(diagnostic["used"].any())
        strict_eligible_rows += int(strict["used"].sum())
        strict_eligible_queries += int(strict["used"].any())
        any_unknown_rows += int(any_missing.sum())
        used_unknown = any_missing & diagnostic["used"]
        unknown_used_rows += int(used_unknown.sum())
        unknown_used_queries += int(used_unknown.any())
        for j, field in enumerate(FIELDS):
            item = field_counts[field]
            item["unknown_rows"] += int(masks[:, j].sum())
            item["unknown_used_rows"] += int((masks[:, j] & diagnostic["used"]).sum())
            if masks[:, j].any():
                item["queries_with_unknown"].add(qi)
            for row, normalized in zip(current, strata):
                item["normalized"][normalized[j]] += 1
                if missing(row.get(field)):
                    item["raw_unknown"][raw_kind(row.get(field))] += 1
        if any_missing.any():
            affected.append(dict(index=qi, common_spectra=len(current), unknown_rows=int(any_missing.sum()),
                                 slope_eligible=bool(diagnostic["used"].any()),
                                 unknown_slope_rows=int(used_unknown.sum()),
                                 known_only_slope_eligible=bool(strict["used"].any())))
    if len(groups) != census["queries"] or common_total != census["common_spectra"]:
        raise AssertionError("audit cohort size changed")
    for item in field_counts.values():
        item["query_indices_with_unknown"] = sorted(item.pop("queries_with_unknown"))
        item["queries_with_unknown"] = len(item["query_indices_with_unknown"])
        item["normalized"] = dict(sorted(item["normalized"].items()))
        item["raw_unknown"] = dict(sorted(item["raw_unknown"].items()))
    report = dict(scope="metadata-only audit; opened cohort; no ranks, labels-as-targets, fitting or fresh measurements",
                  queries=len(groups), common_spectra=common_total, known_energy_rows=known_energy_rows,
                  slope_eligible_queries=eligible_queries, slope_used_rows=eligible_rows,
                  rows_with_any_unknown_stratum_component=any_unknown_rows,
                  slope_rows_with_any_unknown_component=unknown_used_rows,
                  slope_queries_using_any_unknown_component=unknown_used_queries,
                  known_metadata_only_slope_eligible_queries=strict_eligible_queries,
                  known_metadata_only_slope_used_rows=strict_eligible_rows,
                  fields=field_counts, affected_query_metadata=affected,
                  missing_recognition=sorted(UNKNOWN),
                  normalization="builder maps None/pandas-null to empty string; other values use str(value). Audit additionally flags listed case-insensitive stripped placeholder literals.",
                  caveat="Matching known instrument/source labels is a stratum restriction, not proof of the same physical experiment. Unknown values are not evidence of shared instrumentation.",
                  sources=dict(audit_script=build_bank.sha(Path(__file__)),
                               builder=build_bank.sha(HERE / "build_bank.py"), features=build_bank.sha(HERE / "features.py"),
                               original_census=build_bank.sha(census_path), full_feature_freeze=build_bank.sha(HERE / "full-feature-freeze.json")),
                  reservation_sha256=build_bank.RESERVATION, fresh_measurements_loaded=False)
    build_bank.write(HERE / "metadata-audit.json", report)
    print(json.dumps({key: value for key, value in report.items() if key not in ("fields", "affected_query_metadata", "missing_recognition")}, indent=2))


if __name__ == "__main__":
    main()
