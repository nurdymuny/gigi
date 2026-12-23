"""Verify the bounded study evidence; --write creates the first manifest."""
from pathlib import Path
import hashlib
import sys

HERE=Path(__file__).resolve().parent
names=["REGISTRATION.md","RESEARCH-NOTE.md","model.py","audit8.py","run.py","verify.py","manifest.py",
       "inputs.json","controls.json","results.json","verification.json"]
names.extend(p.name for p in HERE.glob("sel-*.json"))
names.extend(p.name for p in HERE.glob("sel-*.partial"))
assert len(names)==len(set(names)) and len(names)>=26
payload="".join(hashlib.sha256((HERE/n).read_bytes()).hexdigest()+"  "+n+"\n" for n in sorted(names)).encode("ascii")
p=HERE/"SHA256SUMS"
if sys.argv[1:]==["--write"]:
    assert not p.exists();p.write_bytes(payload)
else:
    assert not sys.argv[1:] and p.read_bytes()==payload
print(len(names),"files pinned" if sys.argv[1:] else "files verified")
