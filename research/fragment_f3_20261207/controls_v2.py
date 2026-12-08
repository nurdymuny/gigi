"""Execute scalar-decoding and metadata-completeness removal controls."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
MUTANTS = {
    "drop_singleton_arrays": (
        "values = np.asarray([] if raw is None else raw, dtype=float).reshape(-1)",
        "values = np.asarray([float(raw)] if raw is not None else [], dtype=float)",
        "test_ranking_signal_exists_with_array_energies",
    ),
    "average_mixed_energies": (
        "result[\"status\"] = \"mixed_energy\"\n        return result",
        "result[\"status\"] = \"mixed_energy\"\n        result[\"scalar\"] = float(values.mean())\n        return result",
        "test_mixed_energies_are_not_averaged",
    ),
    "permit_unknown_stratum_matching": (
        "slope_scalar = np.where(complete, scalar, np.nan)",
        "slope_scalar = scalar.copy()",
        "test_unknown_strata_never_create_slope",
    ),
    "erase_known_energy_when_metadata_missing": (
        "result[36] = float(diagnostic[\"known\"].mean()) if len(energies) else 0.0",
        "result[36] = float(np.isfinite(diagnostic[\"slope_scalar\"]).mean()) if len(energies) else 0.0",
        "test_known_fraction_separate_from_stratum_completeness",
    ),
    "silently_filter_invalid_energy_values": (
        "if not np.isfinite(values).all() or np.any(values < 0):",
        "values = values[np.isfinite(values) & (values >= 0)]\n    if not len(values):",
        "test_invalid_entries_are_not_filtered_into_a_singleton",
    ),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(directory, test=None):
    target = "test_features_v2" if test is None else f"test_features_v2.AmendedFeaturesTests.{test}"
    p = subprocess.run([sys.executable, "-B", "-m", "unittest", target, "-v"], cwd=directory,
                       capture_output=True, text=True, timeout=90)
    return dict(returncode=p.returncode, output=p.stdout + p.stderr)


def main():
    baseline = run(HERE)
    if baseline["returncode"]:
        raise AssertionError("intact amendment failed: " + baseline["output"])
    source = (HERE / "features_v2.py").read_text(encoding="utf-8")
    results = {}
    for name, (before, after, test) in MUTANTS.items():
        if source.count(before) != 1:
            raise AssertionError("control target drift: " + name)
        with tempfile.TemporaryDirectory(prefix="f3-energy-control-") as folder:
            directory = Path(folder)
            for filename in ("features.py", "test_features.py", "test_features_v2.py"):
                (directory / filename).write_bytes((HERE / filename).read_bytes())
            (directory / "features_v2.py").write_text(source.replace(before, after), encoding="utf-8")
            result = run(directory, test)
        killed = result["returncode"] != 0 and "FAIL:" in result["output"] and "FAILED (failures=" in result["output"]
        result.update(killed=killed, test=test)
        results[name] = result
        if not killed:
            raise AssertionError(f"control survived or failed for wrong reason: {name}: {result}")
    restored = run(HERE)
    if restored["returncode"]:
        raise AssertionError("restored amendment failed: " + restored["output"])
    report = dict(sources={name: sha(HERE / name) for name in
                          ("features.py", "test_features.py", "features_v2.py", "test_features_v2.py", "controls_v2.py")},
                  baseline_pass=True, restored_pass=True, baseline=baseline, restored=restored,
                  mutants=results, scope="synthetic metadata only; no data, scores or holdout access")
    (HERE / "feature-controls-v2.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(dict(baseline_pass=True, killed=len(results), total=len(MUTANTS), restored_pass=True)))


if __name__ == "__main__":
    main()
