"""Run the registered controls and kill two in-memory mechanism removals."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import types
import unittest
from unittest.mock import patch


ROOT = Path(__file__).parent
SPEC = "296f1925b290be85e4cec386894274eb85fb22012d860c23b82fe22ddf1f23df"
SOURCES = ("SPEC.md", "transverse.py", "test_transverse.py", "verify_controls.py")
MUTATIONS = (
    ("slice_motion", "w1 = j @ t1", "w1 = 0 * n", "test_moving_slice_coefficients"),
    ("virtual_correction", "second=direct + virtual", "second=direct",
     "test_virtual_correction_is_not_optional"),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_hashes():
    return {name: sha((ROOT / name).read_bytes()) for name in SOURCES}


def check_mutation(source, original, replacement, test_name):
    if source.count(original) != 1:
        raise ValueError("mutation anchor must be unique")
    module = types.ModuleType("transverse")
    exec(compile(source.replace(original, replacement), "<in-memory mutation>", "exec"), module.__dict__)
    tests = types.ModuleType("planted_mutation")
    with patch.dict("sys.modules", {"transverse": module}):
        exec(compile((ROOT / "test_transverse.py").read_text(), "<planted test>", "exec"), tests.__dict__)
        result = unittest.TestResult()
        tests.PlantedControls(test_name).run(result)
    if result.testsRun != 1 or len(result.failures) != 1 or result.errors:
        raise ValueError(f"{test_name} did not kill its mutation with an assertion")
    return dict(test=test_name, killed=True)


def run():
    hashes = source_hashes()
    if hashes["SPEC.md"] != SPEC:
        raise ValueError("spec hash differs from frozen gate")
    def green():
        log = io.StringIO()
        suite = unittest.defaultTestLoader.loadTestsFromName("test_transverse")
        result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
        if not result.wasSuccessful() or result.testsRun != 6:
            raise ValueError(log.getvalue())
        return result.testsRun

    initial = green()
    source = (ROOT / "transverse.py").read_text()
    mutations = {key: check_mutation(source, old, new, test) for key, old, new, test in MUTATIONS}
    return dict(hashes=hashes, green_before=initial, mutations=mutations, green_after=green())


if __name__ == "__main__":
    report = run()
    with (ROOT / "controls.json").open("x", encoding="utf-8", newline="\n") as file:
        json.dump(report, file, indent=2)
        file.write("\n")
    print(json.dumps(report, indent=2))
