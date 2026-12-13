"""Reproduce the planted gates without modifying the implementation on disk."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import types
import unittest
from unittest.mock import patch


ROOT = Path(__file__).parent
SPEC_SHA = "09cca5f6d7337afaf380b2eca0b709a75f8e55544fa114d0c61235de81b22c3e"
FILES = ("SPEC.md", "coupling.py", "model.py", "test_coupling.py", "verify_controls.py")
MUTATIONS = (
    ("virtual", "direct*column - left*response", "direct*column",
     "test_cancellation_is_not_a_certified_opening"),
    ("gauge_derivative", "border(h1, g1)", "border(h1, 0*g1)",
     "test_both_moving_gauge_couplings"),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def hashes():
    return {name: sha((ROOT/name).read_bytes()) for name in FILES}


def green():
    log = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromName("test_coupling")
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    if not result.wasSuccessful() or result.testsRun != 6:
        raise ValueError(log.getvalue())
    return result.testsRun


def mutate(old, new, test_name):
    text = (ROOT/"coupling.py").read_text()
    if text.count(old) != 1:
        raise ValueError("mutation anchor must occur once")
    mutated = types.ModuleType("coupling")
    exec(compile(text.replace(old, new), "<mutated mechanism>", "exec"), mutated.__dict__)
    tests = types.ModuleType("planted_check")
    with patch.dict("sys.modules", {"coupling": mutated}):
        exec(compile((ROOT/"test_coupling.py").read_text(), "<designated test>", "exec"), tests.__dict__)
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT/"controls.json")
    args = parser.parse_args()
    report = run()
    with args.output.open("x", encoding="utf-8", newline="\n") as file:
        json.dump(report, file, indent=2)
        file.write("\n")
    print(json.dumps(report, indent=2))
