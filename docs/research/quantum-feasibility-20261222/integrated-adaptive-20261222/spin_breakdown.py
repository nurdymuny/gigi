"""Post-hoc accounting only; no new eigenspectrum or simulation."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from math import comb
import json

here=Path(__file__).resolve().parent
root=here.parent

def load(p):return json.loads(p.read_text(encoding="utf-8"))
def sha(p):return sha256(p.read_bytes()).hexdigest()
def category(n,s):return "polarized" if s==n//2 else "one_magnon" if s==n//2-1 else "lower_spin"
def dim(n,s):
    p=n//2-s
    return comb(n,p)-(comb(n,p-1) if p else 0)

panel=load(here/"panel.json")
rows=[load(here/(p["id"]+".json")) for p in panel]
primary=rows[:24]
out={}
for arm in ("all","full","cycle2","hybrid"):
    by=Counter();by_order=Counter();dims=Counter();proxy=Counter();jobs=Counter();evolved=Counter()
    for row in primary:
        n=row["n"];r=row["arms"][arm]
        for key,ex in r["exclusions"].items():
            s=int(key);c=category(n,s);by[c]+=1;dims[c]+=dim(n,s)
            by_order[f"{c}:{ex['order']}"]+=1
        for key,rung in r["prefixes"].items():
            c=category(n,int(key));proxy[c]+=2*rung*rung;jobs[c]+=1;evolved[c]+=rung-1
    out[arm]=dict(exclusions=dict(by),excluded_weight_zero_dimensions=dict(dims),
                  by_class_and_order=dict(by_order),matrix_proxy=dict(proxy),jobs=dict(jobs),evolved=dict(evolved),
                  final_holder_classes=dict(Counter(category(r["n"],r["arms"][arm]["holder"]) for r in primary)))
for arm,r in out.items():
    r["lower_spin_matrix_saved_fraction"]=1-r["matrix_proxy"].get("lower_spin",0)/out["all"]["matrix_proxy"]["lower_spin"]
assert out["all"]["matrix_proxy"]["lower_spin"]==14400
assert out["hybrid"]["matrix_proxy"]["lower_spin"]==6304
assert out["hybrid"]["exclusions"]["lower_spin"]==46
assert out["cycle2"]["matrix_proxy"]["lower_spin"]==14200
exception=[dict(case=r["id"],arm=a,spin=int(s),**e) for r in primary for a in ("cycle2","hybrid")
           for s,e in r["arms"][a]["exclusions"].items() if category(r["n"],int(s))=="lower_spin" and e["order"]==2]
assert len(exception)==2 and {r["case"] for r in exception}=={"integrated-n6-01"}
cycle=root/"permutation-cycle-20261222"
cy=[load(cycle/(p["id"]+".json")) for p in load(cycle/"panel.json")]
static={str(k):dict(Counter(category(r["n"],int(s)) for r in cy for s in r["screens"][str(k)]["exclusions"]))
        for k in (2,4,6,12)}
assert static["12"]=={"polarized":17,"one_magnon":5}
old=root/"spin-adaptive-20261222"
ar=[load(old/(p["id"]+".json")) for p in load(old/"panel.json")]
classes=Counter();dimensions=Counter()
for r in ar:
    for s in r["policies"]["spin-adaptive"]["exclusions"]:
        cls=category(r["n"],int(s[1:]));classes[cls]+=1;dimensions[cls]+=r["moments"][s][0]
assert classes=={"polarized":36,"one_magnon":33,"lower_spin":61}
receipt=dict(status="post-hoc accounting, not a changed schedule or new gate",
             original_integrated_result_sha256=sha(here/"results.json"),
             cycle_result_sha256=sha(cycle/"results.json"),adaptive_result_sha256=sha(old/"results.json"),
             primary=out,order_two_lower_spin_exception=exception,
             cycle_static_exclusions=static,old_adaptive_exclusions=dict(classes),
             old_adaptive_excluded_weight_zero_dimensions=dict(dimensions))
path=here/"SPIN-BREAKDOWN.json"
raw=(json.dumps(receipt,indent=2)+"\n").encode("utf-8")
if path.exists():assert path.read_bytes()==raw
else:path.write_bytes(raw)
print("Lower-spin proxy", {k:v["matrix_proxy"].get("lower_spin",0) for k,v in out.items()})
print("Reproduced spin class accounting")
