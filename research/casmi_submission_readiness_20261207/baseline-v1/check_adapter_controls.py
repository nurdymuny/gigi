"""Isolated source mutations must break analytically planted adapter answers."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MUTATIONS = {
    "remove_candidate_identity_dedup": (
        "if identity and identity not in seen:", "if identity:",
        "test_mass_window_and_identity_dedup_are_both_required"),
    "remove_mode_view_cap": (
        "if counts.get(mode, 0) < 8:", "if True:",
        "test_view_selection_keeps_first_eight_per_mode_in_source_order"),
    "center_the_required_uncentered_offset": (
        "baseline = raw[:, 3] / spread", "baseline = (raw[:, 3] - raw[:, 3].mean()) / spread",
        "test_exact_eight_features_and_baseline"),
    "replace_merged_logits_with_single_logits": (
        "base[:, 3] = (fps @ zm.T).mean(axis=1)", "base[:, 3] = (fps @ zz.T).mean(axis=1)",
        "test_exact_eight_features_and_baseline"),
    "remove_context_interactions": (
        "expanded = np.column_stack([base] + [base * value for value in context])",
        "expanded = np.column_stack([base] + [base for value in context])",
        "test_exact_eight_features_and_baseline"),
    "remove_measured_column_boundary": (
        'if not set(MEASURED_COLUMNS) <= columns or columns - set(MEASURED_COLUMNS) - {"row_id"}:',
        "if False:", "test_query_structure_columns_are_refused"),
    "remove_intensity_inverse_transform": (
        'peaks.append((pm, pi * pi, record["adduct"]))', 'peaks.append((pm, pi, record["adduct"]))',
        "test_fragment_coverage_receives_original_intensity_not_sqrt"),
}


def main():
    source = (ROOT / "inference_adapter.py").read_text(encoding="utf-8")
    results = {}
    for name, (before, after, test) in MUTATIONS.items():
        assert source.count(before) == 1, name
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            (destination / "inference_adapter.py").write_text(source.replace(before, after), encoding="utf-8")
            (destination / "test_inference_adapter.py").write_bytes((ROOT / "test_inference_adapter.py").read_bytes())
            process = subprocess.run([sys.executable, "-m", "unittest", f"test_inference_adapter.InferenceAdapterTests.{test}"],
                                     cwd=destination, text=True, capture_output=True, timeout=30)
            output = process.stdout + process.stderr
            killed = process.returncode != 0 and "FAIL:" in output and "FAILED (failures=" in output
            results[name] = dict(killed=killed, test=test, exit_code=process.returncode, output=output)
            if not killed:
                raise AssertionError(f"control not killed by an assertion: {name}: {output}")
    (ROOT / "adapter-controls.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Killed {len(results)}/{len(results)} adapter source mutations")


if __name__ == "__main__":
    main()
