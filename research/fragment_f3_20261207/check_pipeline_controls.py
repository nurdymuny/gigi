"""Remove real pipeline mechanisms in isolated copies and require red gates."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
COPIED = ("features.py", "features_v2.py", "run_ranking.py", "test_pipeline_controls.py")
MUTANTS = {
    "remove_observed_relationships": (
        "features.py",
        "parents = {key: set(lookup[key].parents).intersection(selected) for key in selected}",
        "parents = {key: set() for key in selected}",
    ),
    "remove_rooted_topology_features": (
        "features.py",
        "return np.asarray([roots, supported, reachable, weighted_depth], dtype=float)",
        "return np.asarray([roots, supported, 0.0, 0.0], dtype=float)",
    ),
    "remove_energy_covariation": (
        "features.py",
        "x = rows[indices] - rows[indices].mean(axis=0)",
        "x = np.zeros_like(rows[indices])",
    ),
    "drop_array_energy_decoding": (
        "features_v2.py",
        "values = np.asarray([] if raw is None else raw, dtype=float).reshape(-1)",
        "values = np.asarray([float(raw)] if raw is not None else [], dtype=float)",
    ),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(directory, test=None):
    name = "test_pipeline_controls" if test is None else "test_pipeline_controls.PipelineControls." + test
    p = subprocess.run([sys.executable, "-B", "-m", "unittest", name, "-v"], cwd=directory,
                       capture_output=True, text=True, timeout=120)
    return dict(returncode=p.returncode, output=p.stdout + p.stderr)


def main():
    baseline = run(HERE)
    if baseline["returncode"]:
        raise AssertionError("intact pipeline gate failed: " + baseline["output"])
    results = {}
    for name, (filename, before, after) in MUTANTS.items():
        source = (HERE / filename).read_text(encoding="utf-8")
        if source.count(before) != 1:
            raise AssertionError("source control target drift: " + name)
        with tempfile.TemporaryDirectory(prefix="f3-pipeline-control-") as folder:
            directory = Path(folder)
            for copied in COPIED:
                (directory / copied).write_bytes((HERE / copied).read_bytes())
            (directory / filename).write_text(source.replace(before, after), encoding="utf-8")
            result = run(directory, "test_relationship_energy_path_reaches_fitted_ranker")
        killed = result["returncode"] != 0 and "FAIL:" in result["output"] and "FAILED (failures=" in result["output"]
        result.update(killed=killed, test="test_relationship_energy_path_reaches_fitted_ranker")
        results[name] = result
        if not killed:
            raise AssertionError(f"pipeline control survived or failed for wrong reason: {name}: {result}")
    restored = run(HERE)
    if restored["returncode"]:
        raise AssertionError("restored pipeline gate failed: " + restored["output"])
    report = dict(sources={name: sha(HERE / name) for name in COPIED + ("check_pipeline_controls.py",)},
                  baseline_pass=True, restored_pass=True, baseline=baseline, restored=restored,
                  mutants=results, scope="synthetic graph-to-features-to-fitted-ranker; no competition data or fresh measurements",
                  fixture="Identical root flags/unary/F2 scores/means/SDs; only rooted relationship-energy slopes differ")
    (HERE / "pipeline-controls.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(dict(baseline_pass=True, killed=len(results), total=len(MUTANTS), restored_pass=True)))


if __name__ == "__main__":
    main()
