"""Pin or verify review-ready files, not the offline build tree."""
from hashlib import sha256
from pathlib import Path
import json

here=Path(__file__).resolve().parent
panel=json.loads((here/"panel.json").read_text(encoding="utf-8"))
names=["REGISTRATION.md","RESEARCH-NOTE.md","run.py","verify.py","manifest.py",
       "build.json","controls.json","archive-replay.json","panel.json","results.json",
       "verification.json","kernel/.gitignore","kernel/Cargo.toml","kernel/Cargo.lock",
       "kernel/src/main.rs"]+[r["id"]+".json" for r in panel]
assert len(set(names))==len(names)==45
manifest="".join(f"{sha256((here/n).read_bytes()).hexdigest()}  {n}\n" for n in sorted(names))
p=here/"SHA256SUMS"
if p.exists():
    assert p.read_bytes()==manifest.encode("ascii")
    print("Verified",len(names),"exact hashes")
else:
    with p.open("xb") as f:f.write(manifest.encode("ascii"))
    print("Pinned",len(names),"exact hashes")
