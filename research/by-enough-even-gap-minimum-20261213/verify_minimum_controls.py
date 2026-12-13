"""Make the planted tests and frozen registration a precondition for scoring."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import types
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent
REGISTRATION = "dec836fadc23eb4376310e0e7cf225a3486ce283"
SPEC_SHA = "c06a4218963b228e808e0aa0187dce3cbaeb995cd24c1417d670cbe34c1a20c6"
FILES = ("SPEC.md", "minimum_bounds.py", "test_minimum_bounds.py",
         "verify_minimum_controls.py", "run_minimum.py")
MUTATIONS = (
    ("inverse_derivative", "+adj(v)*k*ap*kv", "", "test_exact_derivative_includes_moving_inverse"),
    ("center_offset", "-offset_upper).lower()", ").lower()", "test_signed_fence_includes_center_offset"),
)


def hashes():
    return {name: sha256((ROOT/name).read_bytes()).hexdigest() for name in FILES}


def registration():
    path = f"research/{ROOT.name}/SPEC.md"
    changed = subprocess.check_output(["git", "diff-tree", "--no-commit-id", "--name-only",
                                       "-r", REGISTRATION], cwd=ROOT).decode().splitlines()
    content = subprocess.check_output(["git", "show", f"{REGISTRATION}:{path}"], cwd=ROOT)
    if set(changed) != {path, f"research/{ROOT.name}/.gitattributes"} or sha256(content).hexdigest() != SPEC_SHA:
        raise ValueError("registered commit did not contain just the frozen specification and attributes")
    return REGISTRATION


def green():
    suite = unittest.defaultTestLoader.loadTestsFromName("test_minimum_bounds")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.testsRun != 6:
        raise ValueError("minimum controls did not pass")
    return result.testsRun


def mutate(old, new, test):
    path = ROOT/"minimum_bounds.py"
    source = path.read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise ValueError("mutation anchor must occur once")
    module = types.ModuleType("minimum_bounds")
    module.__file__ = str(path)
    exec(compile(source.replace(old, new), "<mutated minimum>", "exec"), module.__dict__)
    tests = types.ModuleType("planted_test")
    with patch.dict("sys.modules", {"minimum_bounds": module}):
        exec(compile((ROOT/"test_minimum_bounds.py").read_bytes(), "<minimum control>", "exec"),
             tests.__dict__)
        result = unittest.TestResult()
        tests.PlantedMinimum(test).run(result)
    if result.testsRun != 1 or len(result.failures) != 1 or result.errors:
        raise ValueError(f"mutation did not fail {test} by assertion")
    return dict(test=test, killed=True, assertion=result.failures[0][1].splitlines()[-1])


def run():
    h = hashes()
    registered = registration()
    if h["SPEC.md"] != SPEC_SHA:
        raise ValueError("frozen minimum spec identity failed")
    initial = green()
    mutations = {key: mutate(old, new, test) for key, old, new, test in MUTATIONS}
    return dict(hashes=h, registration_commit=registered, initial_green=initial,
                mutations=mutations, restored_green=green())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    evidence = run()
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(evidence, f, indent=2, allow_nan=False)
        f.write("\n")
