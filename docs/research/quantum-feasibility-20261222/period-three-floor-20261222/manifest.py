from pathlib import Path
import hashlib
import sys

HERE=Path(__file__).resolve().parent
names=("REGISTRATION.md","PROOF.md","RESEARCH-NOTE.md","exact.py","run.py","verify.py","manifest.py",
       "controls.json","period3-n6.json","period3-n12.json","n6-handoff.json","results.json","verification.json")
data="".join(hashlib.sha256((HERE/n).read_bytes()).hexdigest()+"  "+n+"\n" for n in sorted(names)).encode('ascii')
p=HERE/'SHA256SUMS'
if sys.argv[1:]==['--write']:
    assert not p.exists();p.write_bytes(data)
else:
    assert not sys.argv[1:] and p.read_bytes()==data
print(len(names),'files pinned' if sys.argv[1:] else 'files verified')
