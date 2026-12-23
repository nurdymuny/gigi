"""Verify the historical packet and pin the reviewed note plus added accounting."""
from hashlib import sha256
from pathlib import Path

here=Path(__file__).resolve().parent
def sha(path):return sha256(path.read_bytes()).hexdigest()
names=[]
for line in (here/"SHA256SUMS").read_text().splitlines():
    digest,name=line.split("  ",1)
    if name!="RESEARCH-NOTE.md":
        assert sha(here/name)==digest
    names.append(name)
names+=["SHA256SUMS","spin_breakdown.py","SPIN-BREAKDOWN.json","review_manifest.py"]
assert len(set(names))==len(names)==46
raw="".join(f"{sha(here/n)}  {n}\n" for n in sorted(names)).encode("ascii")
p=here/"REVIEW-SHA256SUMS"
if p.exists():
    assert p.read_bytes()==raw;print("Verified",len(names),"review hashes")
else:
    with p.open("xb") as f:f.write(raw)
    print("Pinned",len(names),"review hashes")
