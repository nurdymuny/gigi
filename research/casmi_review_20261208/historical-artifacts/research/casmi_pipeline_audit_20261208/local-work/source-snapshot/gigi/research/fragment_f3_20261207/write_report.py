"""Render audited F3 receipts with the standard library; never fit or read data.

This report generator is outside every frozen source set. It refuses incomplete
or stale results. It reads only source files and completed JSON receipts, not
spectra, feature arrays, candidate tables, checkpoints or holdout measurements.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
METHODS = ("greedy", "voracity", "milp", "no_edges")
VIEWS = ("mean", "rich", "rich_noenergy")
CONTROL_FILES = ("feature-controls.json", "ranking-controls.json",
                 "feature-controls-v2.json", "pipeline-controls.json", "replay-controls.json")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError("Report refused: " + message)


def match_file(path, digest, description):
    require(sha(path) == digest, description + " hash mismatch")


def expected_comparisons():
    pairs = set()
    for method in METHODS:
        first = method + "_rich"
        for second in ("baseline", "b1_rich", method + "_mean", method + "_rich_noenergy", "no_edges_rich"):
            if first != second:
                pairs.add(first + "_minus_" + second)
    for method in ("greedy", "milp"):
        pairs.add("voracity_rich_minus_" + method + "_rich")
    for second in ("baseline", "b1_mean", "b1_rich_noenergy"):
        pairs.add("b1_rich_minus_" + second)
    return pairs


def verified_receipts(study):
    """Authenticate the audit -> results -> admission -> bank receipt chain."""
    bank = study / "energy-v2"
    evidence = bank / "evidence-replay-v2"
    paths = {
        "results": evidence / "results.json", "ranking_audit": evidence / "audit.json",
        "ranking_freeze": evidence / "ranking-freeze.json", "admission": evidence / "v2-admission.json",
        "feature_freeze": bank / "full-feature-freeze.json", "census": bank / "full-census.json",
        "energy_audit": bank / "energy-audit.json", "solver_audit": study / "bank-audit.json",
        "partial_parity": evidence / "partial-parity.json", "run_timing": evidence / "run-timing.json",
        "replay_diagnosis": study / "replay-layout-diagnosis.json",
        "test_suite": study / "test-suite-replay-v2.json",
    }
    receipts = {name: read(path) for name, path in paths.items()}
    paths["replay_amendment"] = study / "REPLAY_AMENDMENT.md"
    result, audit = receipts["results"], receipts["ranking_audit"]
    admission, freeze = receipts["admission"], receipts["feature_freeze"]
    energy, solver = receipts["energy_audit"], receipts["solver_audit"]
    require(audit.get("pass_all") is True, "independent ranking audit has not passed")
    require(all(item.get("holdout_sealed") is True for item in (result, audit, energy, solver)), "holdout seal is missing")
    require(freeze.get("schema") == 2 and admission.get("schema") == 2, "corrected energy-v2 bank is required")
    require(admission.get("original_energy_aggregates_rejected") is True, "initial aggregates were not rejected")
    match_file(paths["results"], audit["results_sha256"], "audited ranking results")
    match_file(paths["ranking_freeze"], audit["ranking_freeze_sha256"], "audited ranking freeze")
    match_file(paths["ranking_freeze"], result["ranking_freeze_sha256"], "result ranking freeze")
    match_file(study / "audit_ranking.py", audit["source_sha256"], "ranking audit source")
    match_file(study / "run_energy_ranking.py", admission["preflight_source_sha256"], "admission source")
    for name, digest in audit["fold_sha256"].items():
        match_file(evidence / f"fold-{name}.json", digest, "audited fold " + name)
    require(set(audit["fold_sha256"]) == {str(i) for i in range(5)}, "five audited folds are required")
    for source, digest in receipts["ranking_freeze"]["sources"].items():
        match_file(study / source, digest, "ranking source " + source)
    for source, digest in freeze["source_files"].items():
        location = Path(source)
        if not location.is_absolute():
            location = study / location
        match_file(location, digest, "energy feature source " + source)
    match_file(paths["energy_audit"], admission["energy_audit_sha256"], "admitted energy audit")
    match_file(paths["solver_audit"], admission["solver_audit_sha256"], "admitted solver audit")
    match_file(paths["feature_freeze"], admission["feature_freeze_sha256"], "admitted feature freeze")
    match_file(paths["census"], admission["census_sha256"], "admitted census")
    match_file(paths["feature_freeze"], energy["freeze_sha256"], "energy audit freeze")
    match_file(paths["census"], energy["census_sha256"], "energy audit census")
    match_file(study / "audit_energy_bank.py", energy["source_script_sha256"], "energy audit source")
    match_file(study / "audit_bank.py", solver["source_script_sha256"], "solver audit source")
    require(solver["feature_freeze_sha256"] == freeze["original_solver_freeze_sha256"], "solver freeze provenance mismatch")
    require(solver["census_sha256"] == freeze["original_solver_census_sha256"], "solver census provenance mismatch")
    require(receipts["ranking_freeze"]["inputs"]["feature_freeze_sha256"] == sha(paths["feature_freeze"]),
            "ranking did not use the audited corrected feature freeze")
    require(receipts["ranking_freeze"]["inputs"]["census_sha256"] == sha(paths["census"]),
            "ranking did not use the audited corrected census")
    require(energy.get("no_ranking_fit") is True and freeze.get("no_ranking_outcomes_used") is True,
            "metadata correction was not recorded before fitting")

    correction = receipts["ranking_freeze"]["numerical_replay_correction"]
    require(admission["replay_correction"] == correction, "replay amendment admission differs from freeze")
    require(correction["source_copy_order"] == "K" and correction["model_and_hyperparameters_unchanged"] is True,
            "numerical replay-only contract changed")
    for source, digest in correction["correction_sources"].items():
        match_file(study / source, digest, "replay correction source " + source)
    match_file(paths["replay_diagnosis"], correction["diagnosis_sha256"], "replay diagnosis")
    diagnosis = receipts["replay_diagnosis"]
    require(diagnosis["keep_order_bit_exact"] is True and diagnosis["reciprocal_ranks_unchanged"] is True,
            "replay diagnosis did not preserve scores and ranks")
    require(diagnosis["original_score_sha256"] == diagnosis["keep_order_replay_sha256"],
            "corrected replay score hash differs")
    match_file(paths["partial_parity"], audit["partial_parity_sha256"], "audited partial-model parity")
    parity = receipts["partial_parity"]
    require(parity["unchanged_models"] == audit["original_completed_models_unchanged"] == 13,
            "original completed models were not all preserved")
    require(len(parity["checks"]) == 13, "partial parity checks incomplete")
    require(parity["original_files_sha256"] == correction["original_partial_outputs_sha256"],
            "original partial output provenance changed")
    old_evidence = bank / "evidence"
    paths["original_partial_freeze"] = old_evidence / "ranking-freeze.json"
    match_file(paths["original_partial_freeze"], correction["original_partial_freeze_sha256"], "original partial freeze")
    paths["base_protocol_freeze"] = evidence / "base-protocol/ranking-freeze.json"
    match_file(paths["base_protocol_freeze"], correction["original_partial_freeze_sha256"], "unchanged base protocol")
    paths["original_failed_log"] = study / "ranking-run.log"
    match_file(paths["original_failed_log"], correction["original_failed_log_sha256"], "original replay failure log")
    for filename, digest in parity["original_files_sha256"].items():
        old_path, new_path = old_evidence / filename, evidence / filename
        match_file(old_path, digest, "original partial output " + filename)
        match_file(new_path, parity["corrected_files_sha256"][filename], "corrected partial output " + filename)
        paths["original_" + filename] = old_path
        old, new = read(old_path), read(new_path)
        for name, model in old["outer_models"].items():
            require(new["outer_models"][name] == model and new["inner_options"][name] == old["inner_options"][name]
                    and new["choices"][name] == old["choices"][name] and new["scores"][name] == old["scores"][name],
                    "previously completed model or prediction changed: " + name)
    timing = receipts["run_timing"]
    require(math.isfinite(timing["wall_seconds"]) and timing["wall_seconds"] > 0
            and timing["original_completed_models_unchanged"] == 13, "invalid completed-run timing receipt")
    tests = receipts["test_suite"]
    require(tests["exit_code"] == 0 and tests["tests"] > 0, "recorded synthetic suite did not pass")
    for source, digest in tests["test_sources"].items():
        match_file(study / source, digest, "full-suite test source " + source)

    controls = {}
    expected_control_digests = dict(admission["feature_control_receipts_sha256"])
    expected_control_digests.update({"ranking-controls.json": admission["ranking_controls_sha256"],
                                     "pipeline-controls.json": admission["pipeline_controls_sha256"],
                                     "replay-controls.json": correction["replay_control_sha256"]})
    require(audit["replay_control_sha256"] == correction["replay_control_sha256"],
            "audit used different replay controls")
    for filename in CONTROL_FILES:
        path = study / filename
        match_file(path, expected_control_digests[filename], "admitted control receipt " + filename)
        receipt = read(path)
        require(receipt.get("baseline_pass") is True and receipt.get("restored_pass") is True,
                "intact/restored controls did not pass: " + filename)
        require(bool(receipt["mutants"]) and all(entry.get("killed") is True for entry in receipt["mutants"].values()),
                "source-removal control survived: " + filename)
        for source, digest in receipt["sources"].items():
            match_file(study / source, digest, "control source " + source)
        controls[filename] = receipt
        paths[filename] = path
    names = {method + "_" + view for method in METHODS + ("b1",) for view in VIEWS}
    require(set(result["mrr"]) == names | {"baseline"}, "the full set of 15 pipelines plus B0 is required")
    require(set(result["top1"]) == names | {"baseline"}, "top-1 result set differs")
    require(set(result["zero_selections"]) == names, "zero-selection result set differs")
    require(set(result["comparisons"]) == expected_comparisons(), "prespecified paired comparison set differs")
    require(result["molecules"] == audit["molecules"] == 1280, "full cohort is required")
    require(result["available_queries"] == audit["available"] == 940, "common-query count changed")
    require(result["baseline_fallback_queries"] == audit["fallback"] == 340, "baseline fallback count changed")
    for comparison in result["comparisons"].values():
        require(comparison["molecules"] == 1280 and comparison["draws"] == 2000 and comparison["seed"] == 628431,
                "paired interval protocol changed")
    return receipts, controls, paths


def label(name):
    if name == "baseline":
        return "B0 saved baseline"
    method, view = name.split("_", 1) if not name.startswith("no_edges_") else ("no_edges", name[len("no_edges_"):])
    method_label = {"b1": "B1 nonrelational", "greedy": "Greedy", "voracity": "Voracity",
                    "milp": "Strict MILP", "no_edges": "Parent links removed"}[method]
    view_label = {"mean": "means", "rich": "rich", "rich_noenergy": "rich, energy block removed"}[view]
    return method_label + " — " + view_label


def number(value, digits=9, signed=False):
    value = float(value)
    require(math.isfinite(value), "nonfinite reported number")
    return format(value, ("+" if signed else "") + "." + str(digits) + "f")


def render(study, receipts, controls, verified_test_count):
    result, audit = receipts["results"], receipts["ranking_audit"]
    solver, energy = receipts["solver_audit"], receipts["energy_audit"]
    widths = receipts["ranking_freeze"]["config"]["matrix_widths"]
    lines = [
        "# F3 spectrum-resolved fragment ranking: audited development results", "",
        "Bee Rosa Davis — 7 December 2026", "",
        "This report transcribes completed, independently audited receipts. It does not fit a model,",
        "choose another hyperparameter, inspect new measurements or recompute performance metrics.",
        "The comparison uses all 1,280 opened development molecules, their original full candidate",
        "lists and five outer folds. The fresh validation and test measurements remain sealed.", "",
        "**Every MRR in this report is a development score, not a Kaggle leaderboard score.**",
        "Different data and evaluation conditions prevent a direct comparison with the competition",
        "leaderboard. These results establish neither a leaderboard position nor an expected submission score.", "",
        "See the [frozen protocol](PROTOCOL.md), [pre-fit energy correction](ENERGY_AMENDMENT.md)",
        "and [numerical replay amendment](REPLAY_AMENDMENT.md), plus the",
        "[methodological limits](README.md#what-this-comparison-can-establish).", "",
        "## Complete prespecified result table", "",
        "MRR@25 is higher when the correct molecule occurs nearer the top of the candidate list.",
        "Zero choices count outer folds whose inner selection retained the unchanged baseline.", "",
        "| Pipeline | Columns | MRR@25 | Correct first choices | Zero choices / 5 |",
        "|---|---:|---:|---:|---:|",
    ]
    order = ("baseline",) + tuple(method + "_" + view for method in ("b1",) + METHODS for view in VIEWS)
    for name in order:
        columns = "—" if name == "baseline" else str(widths[name])
        zero = "—" if name == "baseline" else str(result["zero_selections"][name])
        lines.append(f"| {label(name)} | {columns} | {number(result['mrr'][name])} | {result['top1'][name]} | {zero} |")
    lines += ["", "These are fixed-kappa (0.5) comparisons. Every fitted pipeline receives the same",
              "training-only scale estimation, listwise objective, penalty grid and zero option.",
              "The rich B1 control has fewer columns than the relational representations; the two",
              "query-level availability columns cancel under candidate centering.", "",
              "## Every prespecified paired comparison", "",
              "Intervals use 2,000 paired molecule-bootstrap draws, seed 628431. They condition on",
              "the fitted development models, are not adjusted for all comparisons, and are not fresh",
              "confirmation after repeated development. A positive numerical mean alone is not a passed gate.", "",
              "| First minus reference | MRR difference | Descriptive 95% interval | Better / worse / equal |",
              "|---|---:|---|---:|"]
    for key, comparison in sorted(result["comparisons"].items()):
        first, second = key.split("_minus_", 1)
        interval = comparison["interval"]
        lines.append(f"| {label(first)} minus {label(second)} | {number(comparison['difference'], signed=True)} | "
                     f"[{number(interval[0], signed=True)}, {number(interval[1], signed=True)}] | "
                     f"{comparison['better']} / {comparison['worse']} / {comparison['equal']} |")
    lines += ["", "## Gates recorded by the frozen runner", "",
              "The representation gate requires a lower interval endpoint above zero against B0,",
              "B1 rich and the method's own mean-feature version. The energy gate compares the rich",
              "pipeline with its independently fitted no-energy version. Neither is a causal chemistry test.", "",
              "| Method | Representation gate | Energy gate |", "|---|---|---|"]
    for method in ("greedy", "voracity", "milp"):
        lines.append(f"| {label(method + '_rich')} | {'Pass' if result['representation_gate'][method] else 'Does not pass'} | "
                     f"{'Pass' if result['energy_gate'][method] else 'Does not pass'} |")
    lines += ["", "## Measurement availability and retained evidence", "",
              f"There are {result['available_queries']} common-spectrum queries and {result['baseline_fallback_queries']} "
              "exact baseline fallbacks. The original solver bank contains "
              f"{solver['common_spectra']:,} common spectra and {solver['graphs_scored']:,} candidate–spectrum graphs; "
              f"all {solver['oracle_certified']:,} MILP runs have the stored strict numerical certificates.", "",
              "The corrected energy audit records:", "",
              f"- {energy['energy_status_counts']['single_energy']:,} single-energy spectra;",
              f"- {energy['energy_status_counts']['mixed_energy']:,} mixed-energy spectra, retained in means/variability but excluded from scalar slopes;",
              f"- {energy['energy_status_counts']['missing']:,} spectra with missing energy;",
              f"- {energy['energy_slope_eligible_queries']:,} slope-eligible queries using {energy['energy_slope_used_spectra']:,} spectra;",
              f"- {energy['unknown_stratum_slope_samples']} slope samples using unknown condition strata.", "",
              "The initial scalar decoder discarded array-valued energies. Its rejected aggregates and",
              "receipts remain archived. The corrected bank preserves original energy lists and unchanged",
              "per-spectrum measurements; only audited energy-v2 aggregates enter this report.", "",
              "A separate numerical replay correction occurred **after thirteen fold-0 pipelines had",
              "already been fitted and scored**, before complete F3 results. This was not a pre-outcome",
              "amendment. Replay now preserves the fitter's array memory order instead of converting it",
              "to C order before candidate centering. The model-fitting implementation, features, folds,",
              "penalties and selection rules are unchanged; all thirteen prior models, inner options,",
              "choices and predictions match the preserved partial outputs exactly. The energy correction",
              "described above preceded all F3 fits. See [REPLAY_AMENDMENT.md](REPLAY_AMENDMENT.md).", "",
              "## Computation", "",
              "These are stored sums of solver elapsed seconds across concurrent workers, not wall-clock",
              "runtime, Kaggle runtime or native GIGI throughput. Greedy/Voracity receive the same maximum",
              "assignment-evaluation allowance; MILP has a separate time/node allowance. Its work measure differs.", "",
              "| Solver | Sum of solver seconds | Recorded budget exhaustions |", "|---|---:|---:|"]
    for method in METHODS:
        solver_label = label(method + "_rich").split(" — ", 1)[0]
        lines.append(f"| {solver_label} | {number(solver['timings'][method], 3)} | {solver['budget_exhaustions'][method]:,} |")
    timing = receipts["run_timing"]
    lines += ["", f"The corrected ranking run took {number(timing['wall_seconds'], 3)} wall-clock seconds.",
              "Its saved timing includes " + timing["includes"] + ". It excludes " + timing["excludes"] + ".", ""]
    lines += ["", "## Verification", "",
              f"The independent ranking audit replayed {audit['score_vectors_replayed']} candidate-score vectors, "
              f"verified {audit['inner_choices_verified']} inner selections and reconstructed "
              f"{audit['nonzero_certificates_recomputed']} nonzero-head stationarity certificates. "
              f"It recomputed {audit['pair_intervals_recomputed']} paired intervals. "
              f"The maximum recomputed numerical stationarity gap was {audit['max_recomputed_gap']:.6g}.", ""]
    if verified_test_count is not None:
        require(verified_test_count == receipts["test_suite"]["tests"], "supplied test count differs from suite receipt")
    lines += [f"The [full-suite receipt](test-suite-replay-v2.json) records **{receipts['test_suite']['tests']} passing synthetic tests**. "
              "The renderer checks its test-source hashes; it does not execute tests.", ""]
    total_mutants = sum(len(receipt["mutants"]) for receipt in controls.values())
    lines += [f"The following hash-checked receipts record **{total_mutants}/{total_mutants} executed source-removal controls** "
              "failing their intended tests, with intact and restored suites passing:", "",
              "| Receipt | Killed source-removal controls |", "|---|---:|"]
    for filename, receipt in controls.items():
        lines.append(f"| [{filename}]({filename}) | {len(receipt['mutants'])} |")
    lines += ["", "The supplementary graph-to-ranker fixture holds root flags, F2 scores, means and",
              "variances equal. Only rooted relationship–energy slopes distinguish the planted candidates;",
              "deleting parent links removes separation under the frozen fitted head. These controls verify",
              "the instrument, not a claim that real candidate graphs are measured reaction pathways.", "",
              "## Receipts and notebook", "",
              "- [Full-precision results](energy-v2/evidence-replay-v2/results.json)",
              "- [Independent ranking audit](energy-v2/evidence-replay-v2/audit.json)",
              "- [Ranking input freeze](energy-v2/evidence-replay-v2/ranking-freeze.json)",
              "- [Corrected-bank admission](energy-v2/evidence-replay-v2/v2-admission.json)",
              "- [Exact parity with original partial models](energy-v2/evidence-replay-v2/partial-parity.json)",
              "- [Corrected ranking runtime](energy-v2/evidence-replay-v2/run-timing.json)",
              "- [Numerical replay correction](REPLAY_AMENDMENT.md)",
              "- [Complete synthetic test receipt](test-suite-replay-v2.json)",
              "- [Solver bank audit](bank-audit.json)",
              "- [Corrected energy audit](energy-v2/energy-audit.json)",
              "- [Feature freeze](energy-v2/full-feature-freeze.json)",
              "- [Private notebook preparation](../casmi_submission_readiness_20261207/README.md)",
              "- [Private Kaggle scaffold](https://www.kaggle.com/code/missgigi/voracity-casmi-spectrum-relationships/edit)", "",
              "The notebook is a private, unexecuted preparation scaffold. It does not yet contain a trained",
              "inference adapter or frozen submission model. This local report does not upload data, publish",
              "code, submit predictions or open the fresh holdout.", ""]
    return "\n".join(lines)


def main(study, verified_test_count=None):
    study = Path(study).resolve()
    if verified_test_count is not None:
        require(verified_test_count > 0, "verified test count must be positive")
    receipts, controls, paths = verified_receipts(study)
    report = render(study, receipts, controls, verified_test_count)
    path = study / "RESULTS.md"
    temporary = path.with_suffix(".md.tmp")
    temporary.write_text(report, encoding="utf-8")
    temporary.replace(path)
    manifest = dict(scope="reporting audited receipts only; no new metrics/fits/data reads/publication",
                    source_sha256=sha(Path(__file__)),
                    inputs={str(path.relative_to(study)): sha(path) for path in paths.values()},
                    separately_reported_passing_test_count=verified_test_count,
                    output=str(path.name), output_sha256=sha(path))
    (study / "RESULTS.manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(str(path))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--study", type=Path, default=HERE)
    parser.add_argument("--verified-test-count", type=int)
    arguments = parser.parse_args()
    main(arguments.study, arguments.verified_test_count)
