"""Amended protocol. python study.py OUTDIR, with a new output directory."""
import hashlib
import sys
from pathlib import Path
import first_attempt as core

def control(clauses,n,first):
    if n==48:
        return core_binary(clauses,n,first)
    # Relabel 49 to 1 so the unchanged search visits it first.
    def rename(x):
        return (1 if x>0 else -1)*(1 if abs(x)==49 else abs(x)+1)
    model,stats = core_binary([tuple(map(rename,c)) for c in clauses],n,first)
    return model[1:]+model[:1],stats

core_binary = core.dpll

def main():
    path = Path(__file__).parent/"evidence"/"panel.json"
    data = path.read_bytes().replace(b"\r\n",b"\n")
    assert hashlib.sha256(data).hexdigest()=="0b71d0402f38bfd719690507ee728c28940fa5d8c5771cf123e230136f34e18e"
    panel = core.json.loads(data)
    assert panel==core.json.loads(core.json.dumps([core.panel(i) for i in range(72)]))
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=False)
    core.save(folder/"panel.json",panel)
    core.dpll = control
    rows = core.run(panel)
    core.save(folder/"rows.json",rows)
    scores = {str(k)+"_"+order:core.analyze(rows,k,order) for k in (2,3) for order in ("false","true")}
    core.save(folder/"scores.json",scores)
    print(core.json.dumps(scores,indent=2))

if __name__=="__main__": main()
