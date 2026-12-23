"""Generate once or verify the exact review-packet bytes."""
from hashlib import sha256
import json
from pathlib import Path

here=Path(__file__).resolve().parent
panel=json.loads((here/"panel.json").read_text())
names=["REGISTRATION.md","RESEARCH-NOTE.md","previous-verification.json",
       "verify_previous.py","run.py","verify.py","manifest.py","controls.json",
       "panel.json","results.json","verification.json"]
names.extend(r["id"]+".json" for r in panel)
assert len(names)==len(set(names))==47
actual="".join(f"{sha256((here/name).read_bytes()).hexdigest()}  {name}\n" for name in sorted(names))
path=here/"SHA256SUMS"
if path.exists():
    assert path.read_bytes()==actual.encode("ascii")
    print("Verified",len(names),"exact file hashes")
else:
    with path.open("xb") as f: f.write(actual.encode("ascii"))
    print("Pinned",len(names),"exact file hashes")
