"""Hash gate and mutation tests for the exact symmetry replacement."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "by-enough-detuning-slab-20261213"
SPEC_SHA = "0ab3b0df465c7bba3299d6d7e4c894170d0e00cf6ffd9a33f3581447c582fc3d"
FILES = ("SPEC.md", "symmetry_offset.py", "test_symmetry_offset.py",
         "verify_symmetry_controls.py", "run_symmetry_slab.py")
BASE_PINS = {
    "SPEC.md": "ac58b2aa3f9e1abea6f7688e57470e264976010cd7e66c2705264bcc41339ce7",
    "receipt.json": "09b8146b74b0dc3c2fa326f2ccdd4aef292861b07e6156cb9b01a69dfa860a6d",
    "run_detuning_slab.py": "8c0b4128af8d59cbceb8efd0c25a0af33748b2fe5b45e7c7d27631c9b466c169",
    "detuning_slab.py": "0cd01a4dc9577b5f4d042d0527092a3720e6a616d9173ef6579e8ff8c38971e1",
    "test_detuning_slab.py": "3850fe6099c59180452260eb4d58080cc1a54174b914231260f0fd1679c49211",
    "verify_wide_controls.py": "b240d019e48eeec8e09ee212f25cebb391488584a5dca1f8342ccb6fdb0995c1",
    "controls.json": "a7daf449f0c7f95a263f73089caaec771df69644a7e5a6b5732ff2f165d61e77",
}
MUTATIONS = (
    ("signed_virtual_support", 'require(same_charge_sign or sp.expand(w[i, k]) == 0,',
     'require(True,', "test_refuses_cross_sign_response"),
    ("virtual_equivariance", "and zero(w*st-sj*w)", "", "test_refuses_unequal_virtual_response"),
)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def hashes():
    return {name: digest(ROOT/name) for name in FILES}


def check_base_pins():
    for name, expected in BASE_PINS.items():
        if digest(BASE/name) != expected:
            raise ValueError(f"base artifact identity failed: {name}")


def green():
    suite = unittest.defaultTestLoader.loadTestsFromName("test_symmetry_offset")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.testsRun != 5:
        raise ValueError("symmetry controls did not pass")
    return result.testsRun


def mutate(old, new, test):
    path = ROOT/"symmetry_offset.py"
    source = path.read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise ValueError("mutation anchor must occur once")
    module = types.ModuleType("symmetry_offset")
    module.__file__ = str(path)
    exec(compile(source.replace(old, new), "<mutated symmetry>", "exec"), module.__dict__)
    tests = types.ModuleType("planted_test")
    with patch.dict("sys.modules", {"symmetry_offset": module}):
        exec(compile((ROOT/"test_symmetry_offset.py").read_bytes(), "<symmetry control>", "exec"),
             tests.__dict__)
        result = unittest.TestResult()
        tests.SymmetryControls(test).run(result)
    if result.testsRun != 1 or len(result.failures) != 1 or result.errors:
        raise ValueError(f"mutation did not fail {test} by assertion")
    return dict(test=test, killed=True, assertion=result.failures[0][1].splitlines()[-1])


def run():
    h = hashes()
    if h["SPEC.md"] != SPEC_SHA:
        raise ValueError("frozen symmetry spec identity failed")
    check_base_pins()
    sys.path.append(str(BASE))
    from verify_wide_controls import run as run_inherited

    inherited = run_inherited()
    initial = green()
    mutations = {key: mutate(old, new, test) for key, old, new, test in MUTATIONS}
    restored = green()
    return dict(hashes=h, base_pins=BASE_PINS, inherited=inherited, initial_green=initial,
                mutations=mutations, restored_green=restored)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    evidence = run()
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(evidence, f, indent=2, allow_nan=False)
        f.write("\n")
