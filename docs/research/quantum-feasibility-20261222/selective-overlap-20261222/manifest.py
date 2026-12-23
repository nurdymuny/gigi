"""Check archived study bytes, or create the one-time checksum manifest."""
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
names = ["REGISTRATION.md", "RESEARCH-NOTE.md", "selection.py", "audit_selection.py",
         "run.py", "verify.py", "manifest.py", "panel.json", "controls.json",
         "results.json", "verification.json"]
for row in json.loads((HERE / "panel.json").read_text()):
    names.extend((row["id"] + ".json", row["id"] + "-targets.json"))
assert len(set(names)) == len(names) == 43
payload = "".join(f"{hashlib.sha256((HERE/name).read_bytes()).hexdigest()}  {name}\n"
                  for name in sorted(names)).encode("ascii")
dest = HERE / "SHA256SUMS"
if sys.argv[1:] == ["--write"]:
    assert not dest.exists(), "keep the original manifest"
    dest.write_bytes(payload)
else:
    assert not sys.argv[1:] and dest.read_bytes() == payload, "manifest mismatch"
print(f"{len(names)} files {'pinned' if sys.argv[1:] else 'verified'}")
