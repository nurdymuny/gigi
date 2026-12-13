"""Replay the frozen drivers on scratch copies, not on the archived receipts."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ARCHIVE_SHA = "d860f8841cbd275c9ad5e961cdb994ade0362202d35592e28beb7d7a59da2bec"
SLICE = "by-enough-slice-incidence-20261210"
TRANSVERSE = "by-enough-transverse-certificate-20261212"
MINIMUM = "by-enough-even-gap-minimum-20261213"
SLICE_PIN = "bbfd5b927a54cf25d2f4173ec23c38b50bb9535c"
MINIMUM_PIN = "dec836fadc23eb4376310e0e7cf225a3486ce283"
CASES = {
    "slice": (SLICE, None, "run_slice.py", "PASS"),
    "float": ("by-enough-transverse-split-20261212", None, "run_transverse.py", "PASS"),
    "coupling": (TRANSVERSE, "verify_controls.py", "run_certificate.py", "CERTIFIED"),
    "half-turn": (TRANSVERSE, None, "symmetry_check.py", "pass"),
    "crossing": (TRANSVERSE, None, "crossing_check.py", "pass"),
    "small-e": (TRANSVERSE, None, "gap_bound.py", "pass"),
    "recentered": ("by-enough-finite-gaps-20261213", "verify_controls.py", "run_finite_gaps.py", "CERTIFIED"),
    "refusal": ("by-enough-detuning-slab-20261213", "verify_wide_controls.py", "run_detuning_slab.py", "REFUSED"),
    "wider": ("by-enough-detuning-symmetry-20261213", "verify_symmetry_controls.py", "run_symmetry_slab.py", "CERTIFIED"),
    "minimum": (MINIMUM, "verify_minimum_controls.py", "run_minimum.py", "CERTIFIED"),
}
FIXED_NAMES = {"half-turn": "symmetry-receipt.json", "crossing": "crossing-receipt.json", "small-e": "gap-receipt.json"}


def preflight(args, cli):
    if args.case in {"slice", "float", "coupling"}:
        if not args.archive or not args.archive.is_file():
            cli.error("missing input: --archive must point to the By Enough v2 Code/Data ZIP (see README.md)")
        if sha256(args.archive.read_bytes()).hexdigest() != ARCHIVE_SHA:
            cli.error("incorrect input: --archive SHA-256 does not match the frozen v2 Code/Data archive")
    if args.case not in {"float", "coupling", "minimum"}:
        return None
    if not args.git_repo or not args.git_repo.is_dir() or not shutil.which("git"):
        cli.error("missing input: Git and --git-repo PATH to a checkout with the public history are required")
    cmd = ["git", "-C", str(args.git_repo)]
    if args.case == "minimum":
        probe = ["diff-tree", "--no-commit-id", "--name-only", "-r", MINIMUM_PIN]
        expected = f"research/{MINIMUM}/SPEC.md".encode()
    else:
        probe = ["show", f"{SLICE_PIN}:research/{SLICE}/slice.json"]
        expected = (ROOT / "research" / SLICE / "slice.json").read_bytes()
    result = subprocess.run([*cmd, *probe], capture_output=True)
    matches = expected in result.stdout.splitlines() if args.case == "minimum" else result.stdout == expected
    if result.returncode or not matches:
        cli.error("missing or incorrect Git provenance: use a non-shallow clone of the public branch")
    return subprocess.check_output([*cmd, "rev-parse", "--absolute-git-dir"], text=True).strip()


def replay(args, git_dir):
    run = Path(tempfile.mkdtemp(prefix=f"symmetry-yields-{args.case}-"))
    subdir, verifier, driver, want = CASES[args.case]
    shutil.copytree(ROOT / "research", run / "research")
    cwd = run / "research" / subdir
    env = os.environ.copy()
    env["PYTHONPATH"] = str(cwd)
    if git_dir:
        env["GIT_DIR"] = git_dir

    def call(*command):
        return subprocess.run([sys.executable, "-B", *command], cwd=cwd, env=env)

    print(f"Scratch replay: {run}", flush=True)
    command = [driver]
    if verifier:
        controls = run / "controls.json"
        call(verifier, "--output", str(controls)).check_returncode()
        command += ["--controls", str(controls)]
    if args.case == "slice":
        call("-m", "unittest", "-v").check_returncode()
        command += ["--preflight", str(run / "preflight.json")]
    if args.case in {"slice", "float", "coupling"}:
        command += ["--archive", str(args.archive.resolve())]
    receipt = run / "receipt.json"
    if args.case not in FIXED_NAMES:
        command += ["--output", str(receipt)]
    result = call(*command)
    if args.case in FIXED_NAMES:
        shutil.copy2(cwd / FIXED_NAMES[args.case], receipt)
    data = json.loads(receipt.read_text(encoding="utf-8"))
    verdict = data.get("status", data.get("verdict"))
    if verdict != want or (result.returncode != 0) != (args.case == "refusal"):
        raise SystemExit(f"{args.case}: {verdict}, exit {result.returncode}; expected {want}. See {receipt}")
    if args.case == "refusal" and data.get("error") != "ValueError: even/odd offset gate failed":
        raise SystemExit(f"Refused for an unexpected reason. See {receipt}")
    print(f"{args.case}: {verdict}; compare scientific fields with the saved receipt: {receipt}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("case", choices=CASES)
    cli.add_argument("--archive", type=Path)
    cli.add_argument("--git-repo", type=Path)
    args = cli.parse_args()
    replay(args, preflight(args, cli))
