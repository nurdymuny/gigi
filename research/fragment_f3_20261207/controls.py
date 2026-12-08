"""Run feature tests, then require actual source-removal controls to fail.

Mutants live in isolated temporary directories. Neither intact F3 code nor any
archived F2 implementation, result, spectrum or holdout is changed.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MUTANTS = {
    "remove_observed_parent_relationships": (
        "parents = {key: set(lookup[key].parents).intersection(selected) for key in selected}",
        "parents = {key: set() for key in selected}",
        "test_equal_mean_candidates_separate_in_fixed_energy_rank",
    ),
    "erase_topology_features": (
        "return np.asarray([roots, supported, reachable, weighted_depth], dtype=float)",
        "return np.zeros(4, dtype=float)",
        "test_equal_mean_candidates_separate_in_fixed_energy_rank",
    ),
    "erase_spectrum_energy_covariation": (
        "x = rows[indices] - rows[indices].mean(axis=0)",
        "x = np.zeros_like(rows[indices])",
        "test_equal_mean_candidates_separate_in_fixed_energy_rank",
    ),
    "replace_real_energy_by_row_index": (
        "measured = np.asarray([_energy(value) for value in energies], dtype=float)",
        "measured = np.arange(len(energies), dtype=float)",
        "test_actual_energy_values_not_row_order",
    ),
    "pool_incompatible_energy_strata": (
        "groups[tuple(key)].append(index)",
        "groups[(\"all\",)].append(index)",
        "test_strata_prevent_between_instrument_pseudo_slope",
    ),
    "treat_orphan_as_root": (
        "min(reachable_parent_depths) + 1 if reachable_parent_depths else None)",
        "min(reachable_parent_depths) + 1 if reachable_parent_depths else 0)",
        "test_orphan_support_is_not_root_reachability",
    ),
    "replace_shortest_root_path_by_longest": (
        "min(reachable_parent_depths) + 1 if reachable_parent_depths else None)",
        "max(reachable_parent_depths) + 1 if reachable_parent_depths else None)",
        "test_shortest_root_path_and_parent_orientation",
    ),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_tests(directory, test=None):
    target = "test_features" if test is None else f"test_features.FeatureTests.{test}"
    result = subprocess.run([sys.executable, "-B", "-m", "unittest", target, "-v"],
                            cwd=directory, capture_output=True, text=True, timeout=90)
    return {"returncode": result.returncode, "output": result.stdout + result.stderr}


def main():
    baseline = run_tests(ROOT)
    if baseline["returncode"] != 0:
        raise AssertionError("intact feature suite failed: " + baseline["output"])
    source = (ROOT / "features.py").read_text(encoding="utf-8")
    results = {}
    for name, (before, after, test) in MUTANTS.items():
        if source.count(before) != 1:
            raise AssertionError(f"mutant target drift: {name}")
        with tempfile.TemporaryDirectory(prefix="f3-feature-control-") as directory:
            target = Path(directory)
            (target / "features.py").write_text(source.replace(before, after), encoding="utf-8")
            (target / "test_features.py").write_bytes((ROOT / "test_features.py").read_bytes())
            result = run_tests(target, test)
        killed = result["returncode"] != 0 and "FAIL:" in result["output"] and "FAILED (failures=" in result["output"]
        result.update(test=test, killed=killed)
        results[name] = result
        if not killed:
            raise AssertionError(f"control survived or failed for wrong reason: {name}: {result}")
    restored = run_tests(ROOT)
    if restored["returncode"] != 0:
        raise AssertionError("restored suite failed: " + restored["output"])
    report = dict(sources={n: sha(ROOT / n) for n in ("features.py", "test_features.py", "controls.py")},
                  baseline_pass=True, restored_pass=True, baseline=baseline,
                  mutants=results, restored=restored,
                  scope="synthetic features only; no dataset/holdout access; no chemistry performance claim")
    (ROOT / "feature-controls.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"baseline_pass": True, "killed": len(results), "mutants": len(MUTANTS), "restored_pass": True}, indent=2))


if __name__ == "__main__":
    main()
