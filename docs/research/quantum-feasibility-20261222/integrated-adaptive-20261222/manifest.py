"""Pin or verify the complete review packet, excluding build artifacts."""
from hashlib import sha256
from pathlib import Path
import json

here=Path(__file__).resolve().parent
panel=json.loads((here/"panel.json").read_text(encoding="utf-8"))
names=["REGISTRATION.md","RESEARCH-NOTE.md","run.py","method.py","verify.py","manifest.py",
       "build.json","controls.json","panel.json","results.json","verification.json",
       "kernel/.gitignore","kernel/Cargo.toml","kernel/Cargo.lock","kernel/src/main.rs",
       "kernel/src/sturm.rs"]+[r["id"]+".json" for r in panel]
assert len(set(names))==len(names)==42
data="".join(f"{sha256((here/n).read_bytes()).hexdigest()}  {n}\n" for n in sorted(names))
p=here/"SHA256SUMS"
if p.exists():
    assert p.read_bytes()==data.encode("ascii")
    print("Verified",len(names),"exact hashes")
else:
    with p.open("xb") as f:f.write(data.encode("ascii"))
    print("Pinned",len(names),"exact hashes")
