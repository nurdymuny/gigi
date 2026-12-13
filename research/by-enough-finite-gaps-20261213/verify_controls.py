"""Require the planted checks and designated mechanism removals before scoring."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import types
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent
SPEC_SHA = "f8c5c3df4d9b3cd7ca7ad00c16409e22d69abfc2d1a0fb7b7849ca70930c92a6"
FILES = ("SPEC.md", "finite_gaps.py", "test_finite_gaps.py", "verify_controls.py")
MUTATIONS = (
    ("cross_response", "+ cross + adj(cross)", "", "test_remainder_against_exact_schur_oracle"),
    ("lower_mode_exclusion", "n_complement == gauge", "True", "test_refuses_hidden_lower_mode"),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def hashes():
    return {name: sha((ROOT/name).read_bytes()) for name in FILES}


def green():
    log = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromName("test_finite_gaps")
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    if not result.wasSuccessful() or result.testsRun != 6:
        raise ValueError(log.getvalue())
    return result.testsRun


def mutate(old, new, test_name):
    text = (ROOT/"finite_gaps.py").read_text()
    if text.count(old) != 1:
        raise ValueError("mutation anchor must occur once")
    mutated = types.ModuleType("finite_gaps")
    mutated.__file__ = str(ROOT/"finite_gaps.py")
    exec(compile(text.replace(old, new), "<mutated mechanism>", "exec"), mutated.__dict__)
    tests = types.ModuleType("planted_check")
    with patch.dict("sys.modules", {"finite_gaps": mutated}):
        exec(compile((ROOT/"test_finite_gaps.py").read_text(), "<designated test>", "exec"), tests.__dict__)
        result = unittest.TestResult()
        tests.PlantedControls(test_name).run(result)
    if result.testsRun != 1 or len(result.failures) != 1 or result.errors:
        raise ValueError(f"mechanism removal did not fail {test_name} by assertion")
    return dict(test=test_name, killed=True)


def run():
    source_hashes = hashes()
    if source_hashes["SPEC.md"] != SPEC_SHA:
        raise ValueError("frozen spec hash mismatch")
    first = green()
    mutations = {key: mutate(old, new, test) for key, old, new, test in MUTATIONS}
    return dict(hashes=source_hashes, initial_green=first, mutations=mutations, restored_green=green())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    report = run()
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print(json.dumps(report, indent=2))
