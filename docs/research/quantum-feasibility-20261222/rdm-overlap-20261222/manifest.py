"""Verify the immutable study packet; --write creates its initial manifest."""
from pathlib import Path
import hashlib
import json
import sys


HERE = Path(__file__).resolve().parent
NAMES = [
    "REGISTRATION.md", "RESEARCH-NOTE.md", "rdm_maps.py", "rdm_dual.py",
    "controls.py", "run.py", "audit_maps.py", "audit_rdm.py", "verify.py",
    "diagnosis.py", "manifest.py", "controls.json", "panel.json",
    "results.json", "verification.json", "DIAGNOSIS.json",
]
NAMES += [row["id"] + ".json" for row in json.loads((HERE / "panel.json").read_text())]
assert len(NAMES) == len(set(NAMES)) == 32
rendered = "".join(
    f"{hashlib.sha256((HERE / name).read_bytes()).hexdigest()}  {name}\n"
    for name in sorted(NAMES)
).encode("ascii")
file = HERE / "SHA256SUMS"
if sys.argv[1:] == ["--write"]:
    assert not file.exists(), "preserve the existing manifest"
    file.write_bytes(rendered)
else:
    assert not sys.argv[1:], "unknown argument"
    assert file.read_bytes() == rendered, "study packet hash mismatch"
print(f"{len(NAMES)} files {'pinned' if sys.argv[1:] else 'verified'}")
