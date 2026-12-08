"""Run real source-removal controls on synthetic CSV tests in isolated copies."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MUTANTS = {
    "remove_exact_id_coverage": ("if seen != set(expected):", "if False:", "test_missing_or_extra_molecule_is_rejected"),
    "remove_rank_limit": ("if not 1 <= len(guesses) <= 25:", "if False:", "test_rank_limit_has_real_boundary"),
    "remove_canonical_duplicate_guard": ("if identity in identities:", "if False:", "test_empty_invalid_and_duplicate_guesses_are_rejected"),
    "remove_readiness_gate": (
        'if config.get("ready") is not True:', 'if False:', "test_false_readiness_refuses_even_with_complete_other_fields"
    ),
}


def main():
    results = {}
    original = (ROOT / "submission_contract.py").read_text(encoding="utf-8")
    for name, (before, after, test) in MUTANTS.items():
        assert original.count(before) == 1
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for filename in ("build_scaffold.py", "test_submission_contract.py"):
                (target / filename).write_bytes((ROOT / filename).read_bytes())
            (target / "submission_contract.py").write_text(original.replace(before, after), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "unittest", f"test_submission_contract.SubmissionContractTests.{test}"],
                cwd=target, capture_output=True, text=True, timeout=30,
            )
            output = result.stdout + result.stderr
            # Require a test assertion failure, not an import/syntax failure.
            killed = result.returncode != 0 and "FAIL:" in output and "FAILED (failures=" in output
            results[name] = {"killed": killed, "test": test, "returncode": result.returncode, "output": output}
            if not killed:
                raise AssertionError(f"source control survived or did not fail as intended: {name}: {output}")
    (ROOT / "contract-controls.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Killed {len(results)}/{len(results)} isolated source mutants")


if __name__ == "__main__":
    main()
