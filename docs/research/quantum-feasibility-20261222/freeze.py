"""Materialize the preregistered panel and pinned walk source, before outcomes."""
import json
import random
from common import HERE,save,sha
from screens import prepare

assert json.loads((HERE/"baseline-receipt.json").read_text())["pass_gate"]
assert json.loads((HERE/"helike-replay.json").read_text())["pass_gate"]
rng=random.Random(20261222)
panel=[]
for n in (6,8):
    edges=sorted({tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)})
    for case in range(12):
        panel.append(dict(id=f"n{n}-{case:02}",n=n,
                          edges=[[i,j,rng.choice([-3,-2,-1,1,2,3])] for i,j in edges]))
assert len(panel)==24 and len({str(p['edges']) for p in panel})==24
save("panel.json",panel)
print("Panel SHA256",sha(HERE/"panel.json"))
print("Pinned GIGI walk SHA256",prepare())
