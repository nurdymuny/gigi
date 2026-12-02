"""CP05: remove each mechanism from a scratch copy and require a named test failure."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/path_compare/math.rs"
TESTS = ROOT / "src/path_compare/math/tests.rs"
CASES = {
    "clock_order": ("samples.sort_unstable_by(|a, b| a.clock.total_cmp(&b.clock));", "",
                    "time_and_storage_order_are_not_shape"),
    "coupling_steps": ("(i > 0 && j > 0).then(|| (i - 1) * width + j - 1)", "None",
                      "all_small_paths_match_independent_exhaustive_traversals"),
    "polyline_correction": ("discrete.lower - edge_upper", "discrete.lower",
                            "coarse_sampling_does_not_claim_a_difference_on_the_same_line"),
    "clock_gap": ("if gap > cap || (gap == cap && error > 0.) {",
                  "if false && (gap > cap || (gap == cap && error > 0.)) {",
                  "exact_clock_cap_passes_but_rounded_down_gap_at_cap_does_not"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    canonical = SOURCE.read_bytes()
    records = {}
    with tempfile.TemporaryDirectory(prefix="compare-paths-mutations-") as tmp:
        root = Path(tmp)
        (root / "math").mkdir()
        shutil.copyfile(TESTS, root / "math/tests.rs")
        source = root / "math.rs"
        for key, (old, new, test) in {"baseline": (None, None, None), **CASES}.items():
            binary = root / f"test-{key}.exe"
            replacement = canonical
            if old:
                assert canonical.count(old.encode()) == 1, key
                replacement = canonical.replace(old.encode(), new.encode())
            source.write_bytes(replacement)
            built = subprocess.run(["rustc", "--edition", "2021", "--test", str(source), "-o", str(binary)],
                                   encoding="utf-8", errors="replace", capture_output=True, timeout=60)
            assert built.returncode == 0, (key, built.stdout, built.stderr)
            run = subprocess.run([str(binary)] + ([] if not test else ["--exact", "tests::" + test]),
                                 encoding="utf-8", errors="replace", capture_output=True, timeout=30)
            (args.output / f"{key}.log").write_text(run.stdout + run.stderr, encoding="utf-8")
            if test:
                assert run.returncode == 101 and f"tests::{test} ... FAILED" in run.stdout, (key, run.stdout)
            else:
                assert run.returncode == 0, run.stdout
            records[key] = {"detected_by": test, "exit_code": run.returncode,
                            "source_sha256": hashlib.sha256(replacement).hexdigest()}
            print(key, "passed" if not test else "detected", flush=True)
    (args.output / "mutation.PASS.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
