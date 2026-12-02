"""Run the unchanged TRACK_MODE tests against two compiling broken mechanisms."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import textwrap


ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "src/track_mode"
MUTANTS = {
    "raw_basis_pairing": (
        "let residual = u - v * (v.transpose() * u);",
        "let residual = u - v;",
        "basis_rotation_sign_and_permutation_leave_a_plane_unchanged",
    ),
    "hold_starting_rank": (
        "if stable_partition && target.len() == opts.count {",
        "if stable_partition && target.len() == opts.count && target.start == from.start {",
        "unchanged_doublet_can_be_overtaken_without_losing_identity",
    ),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    output = args.output.resolve()
    output.mkdir()
    src = output / "src"
    src.mkdir()
    (output / "Cargo.toml").write_text(textwrap.dedent("""\
        [package]
        name = "gigi-track-mode-mutation-gate"
        version = "0.1.0"
        edition = "2021"

        [dependencies]
        nalgebra = "=0.33.3"
        """), encoding="utf-8")
    (src / "lib.rs").write_text("#[cfg(test)] mod math;\n", encoding="utf-8")
    shutil.copyfile(CORE / "math_tests.rs", src / "math_tests.rs")
    source = (CORE / "math.rs").read_text(encoding="utf-8")
    report = {}
    for name, mutation in {"baseline": None, **MUTANTS}.items():
        code = source
        label = None
        if mutation:
            before, after, label = mutation
            assert code.count(before) == 1, (name, "mutation no longer targets a unique mechanism")
            code = code.replace(before, after)
        (src / "math.rs").write_text(code, encoding="utf-8")
        args = ["cargo", "test", "--offline"] + ([label] if label else [])
        run = subprocess.run(args, cwd=output, check=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (output / f"{name}.log").write_bytes(run.stdout)
        log = run.stdout.decode("utf-8", errors="replace")
        if label:
            assert run.returncode == 101 and f"{label} ... FAILED" in log and "1 failed" in log, log
        else:
            assert run.returncode == 0 and "8 passed; 0 failed" in log, log
        report[name] = dict(exit_code=run.returncode, detected_by=label,
                            sha256=hashlib.sha256(code.encode()).hexdigest())
        print(name, "detected" if label else "all math tests passed")
    (output / "mutation.PASS.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
