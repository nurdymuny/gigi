"""Pin and check the exact lower-bound review packet."""
from hashlib import sha256
from pathlib import Path
import json

here=Path(__file__).resolve().parent
panel=json.loads((here/"panel.json").read_text(encoding="utf-8"))
names=["REGISTRATION.md","RESEARCH-NOTE.md","exact.py","lower.py","reference.py","run.py","upper.py",
       "audit_lower.py","audit_upper.py","verify.py","diagnosis.py","manifest.py","controls.json",
       "panel.json","results.json","verification.json","DIAGNOSIS.json"]+[r["id"]+".json" for r in panel]
assert len(set(names))==len(names)==37
data="".join(f"{sha256((here/n).read_bytes()).hexdigest()}  {n}\n" for n in sorted(names)).encode("ascii")
p=here/"SHA256SUMS"
if p.exists():
    assert p.read_bytes()==data
    print("Verified",len(names),"exact hashes")
else:
    with p.open("xb") as f:f.write(data)
    print("Pinned",len(names),"exact hashes")
