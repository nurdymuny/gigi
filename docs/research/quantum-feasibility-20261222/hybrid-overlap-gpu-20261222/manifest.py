"""Verify bytes sealed by the completed study; --write creates the first manifest."""
from pathlib import Path
import hashlib
import json
import sys

HERE=Path(__file__).resolve().parent
names=['REGISTRATION.md','PROOF.md','RESEARCH-NOTE.md','model.py','quantum_gpu.py','dmrg_worker.py',
       'run.py','verify.py','manifest.py','panel.json','certificates.json','controls.json','results.json','verification.json']
ids=json.loads((HERE/'results.json').read_text())['results']
for i in ids:
    names.extend(p.name for p in HERE.glob(i+'-*') if p.is_file())
assert len(set(names))==len(names)==50
data=''.join(hashlib.sha256((HERE/n).read_bytes()).hexdigest()+'  '+n+'\n' for n in sorted(names)).encode('ascii')
p=HERE/'SHA256SUMS'
if sys.argv[1:]==['--write']:
    assert not p.exists();p.write_bytes(data)
else:
    assert not sys.argv[1:] and p.read_bytes()==data
print(len(names),'files pinned' if sys.argv[1:] else 'files verified')
