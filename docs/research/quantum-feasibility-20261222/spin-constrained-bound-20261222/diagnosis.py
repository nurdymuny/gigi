"""Retrospective accounting of recorded data only; no new optimization."""
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
from hashlib import sha256

here=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding="utf-8"))
def sha(p):return sha256(p.read_bytes()).hexdigest()
panel=load(here/"panel.json");result=load(here/"results.json")
rows=[load(here/(x["id"]+".json")) for x in panel];out={}
for key,group in (("primary",rows[:16]),("scale",rows[16:])):
    count=0;oracle_only=0;unique=0;by=Counter();actual=0;improved=0;cases=[]
    for r in group:
        k=r["n"]//2;arm=r["policies"]["arms"]["spin-local"]
        exclusions=[int(s) for s in arm["excluded"] if int(s)<k-1]
        by.update(k-s for s in exclusions);actual+=len(exclusions)
        floor=r["reference"]["floor"]+1e-7
        possible=[int(s) for s,L in arm["lower_bounds"].items() if float(F(L))>floor]
        low=[s for s in possible if s<k-1];count+=len(low)
        oracle_only+=len(set(low)-set(exclusions));unique+=len(possible)==k
        global_only=r["policies"]["arms"]["global-local"]["lower_bounds"]
        improved+=sum(F(arm["lower_bounds"][str(s)])>F(global_only[str(s)]) for s in range(k-1))
        cases.append(dict(id=r["id"],actual_lower_spin=exclusions,numerical_oracle_lower_spin=low,
                          oracle_remaining=k+1-len(possible)))
    assert actual==result[key]["arms"]["spin-local"]["lower_spin_exclusions"]
    assert improved==result[key]["strictly_improved_lower_spin_bounds"]
    out[key]=dict(actual=actual,excluded_magnon_counts=dict(sorted(by.items())),
                  oracle_possible_lower_spin=count,oracle_additional_lower_spin=oracle_only,
                  oracle_unique_spin_count=unique,strictly_improved_bounds=improved,cases=cases)
assert (out["primary"]["oracle_possible_lower_spin"],out["scale"]["oracle_possible_lower_spin"])==(9,8)
assert out["primary"]["oracle_unique_spin_count"]==out["scale"]["oracle_unique_spin_count"]==0
data=dict(status="descriptive numerical oracle ceiling, not a proof or rerun",
          margin=1e-7,results_sha256=sha(here/"results.json"),**out)
path=here/"DIAGNOSIS.json";raw=(json.dumps(data,indent=2)+"\n").encode("utf-8")
if path.exists():assert path.read_bytes()==raw
else:path.write_bytes(raw)
print({key:{k:v for k,v in x.items() if k!="cases"} for key,x in out.items()})
