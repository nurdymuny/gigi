"""Check the named manuscript inputs and the H8 replay inputs in the code ZIP."""

import hashlib
import re
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = "six-shapes-code-and-data/"
FROZEN_T8 = {
    "scripts/h8_step3_certify.py": "70d66ef1510e061a958a0319dade6c26efbe6b798398e0e510d4332cbbfe6851",
    "research/h8-step3-certified-20261128/receipt.json": "a2ed357f56db5ecdfa08cd043f872e7d2c967ed5f96b1963c6443d4cb2a9be2a",
}
MANDATORY = {
    "scripts/check_six_shapes_switch_unique.py",
    "scripts/test_six_shapes_switch_unique.py",
    "scripts/check_six_shapes_instanton.py",
    "scripts/check_six_shapes_minimum_window.py",
    "scripts/check_h8_origin_quartic.py",
    "research/lowest-note-threshold-20261127/receipt.json",
    "docs/research/helike-flux-background-registration-2026-11-24.md",
    "research/h8-registered-closure-20261129/receipt.json",
    "research/six-shapes-v2-audit-20261203/switch.json",
    "research/six-shapes-v2-audit-20261203/quartic.json",
    *(f"research/h8-charge-{charge}-geometric-20261129/receipt.json"
      for charge in ("one", "two", "three", "four", "five", "six")),
}
LOCAL_FILE = re.compile(r"\\(?:path|nolinkurl|url)\{((?:scripts|research|docs/research)/[^{}\s]+"
                        r"\.(?:py|json|md|lean))\}")


def missing_files(available, required):
    return sorted(required - available)


def main(latex, code):
    with ZipFile(latex) as tex, ZipFile(code) as archive:
        available = {e.filename[len(ROOT):] for e in archive.infolist()
                     if e.filename.startswith(ROOT) and not e.is_dir() and e.file_size > 0}
        required = MANDATORY | FROZEN_T8.keys() | {
            path for name in tex.namelist() if name.endswith(".tex")
            for path in LOCAL_FILE.findall(tex.read(name).decode("utf-8"))
        }
        missing = missing_files(available, required)
        if missing:
            raise SystemExit("missing/empty archive inputs:\n" + "\n".join(missing))
        for name, expected in FROZEN_T8.items():
            if hashlib.sha256(archive.read(ROOT + name)).hexdigest() != expected:
                raise SystemExit(f"frozen T8 byte hash changed: {name}")
        for key in sorted(MANDATORY):
            if missing_files(available - {key}, required) != [key]:
                raise SystemExit(f"omission mutation did not fail: {key}")
        print(f"checked {len(required)} archive inputs, {len(FROZEN_T8)} frozen hashes, "
              f"and {len(MANDATORY)} omission controls")


if __name__ == "__main__":
    main(*(Path(p) for p in sys.argv[1:]))
