"""Run planted controls, remove each designated mechanism, and restore."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import types
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent
SPEC_SHA = "ac58b2aa3f9e1abea6f7688e57470e264976010cd7e66c2705264bcc41339ce7"
FILES = ("SPEC.md", "detuning_slab.py", "test_detuning_slab.py",
         "verify_wide_controls.py", "run_detuning_slab.py")
MUTATIONS = (
    ("off_center_response", "response = (block(m1, rows, cols)*z)*h+(block(m2, rows, cols)*z)*h2",
     "response = (block(m1, rows, cols)*z)*arb(0)",
     "test_centered_contraction_and_off_center_response"),
    ("signed_endpoint", "f(-du, kl)-cu-pad", "f(-dl, kl)-cu-pad", "test_signed_gap_endpoints"),
)


def hashes():
    return {name: sha256((ROOT/name).read_bytes()).hexdigest() for name in FILES}


def green():
    suite = unittest.defaultTestLoader.loadTestsFromName("test_detuning_slab")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.testsRun != 6:
        raise ValueError("planted controls did not pass")
    return result.testsRun


def mutate(old, new, test_name):
    source = (ROOT/"detuning_slab.py").read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise ValueError("mutation anchor must occur once")
    module = types.ModuleType("detuning_slab")
    module.__file__ = str(ROOT/"detuning_slab.py")
    exec(compile(source.replace(old, new), "<mutated mechanism>", "exec"), module.__dict__)
    tests = types.ModuleType("planted_test")
    with patch.dict("sys.modules", {"detuning_slab": module}):
        exec(compile((ROOT/"test_detuning_slab.py").read_bytes(), "<planted tests>", "exec"),
             tests.__dict__)
        result = unittest.TestResult()
        tests.PlantedControls(test_name).run(result)
    if result.testsRun != 1 or len(result.failures) != 1 or result.errors:
        raise ValueError(f"mutation did not fail {test_name} by assertion")
    return dict(test=test_name, killed=True, assertion=result.failures[0][1].splitlines()[-1])


def run():
    source_hashes = hashes()
    if source_hashes["SPEC.md"] != SPEC_SHA:
        raise ValueError("frozen specification hash mismatch")
    initial = green()
    mutations = {key: mutate(old, new, test) for key, old, new, test in MUTATIONS}
    return dict(hashes=source_hashes, initial_green=initial, mutations=mutations,
                restored_green=green())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    result = run()
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
