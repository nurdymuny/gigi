"""Descriptive calculations from frozen receipts, no new solver runs."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
import json

here=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding="utf-8"))
panel=load(here/"panel.json");rows=[load(here/(p["id"]+".json")) for p in panel]
result=load(here/"results.json");out={}
for group,arr in (("primary",rows[:12]),("scale",rows[12:])):
    by={}
    for name in ("baseline","pair","overlap"):
        mag=Counter();oracle_unique=0;oracle_lower=0;certs=[]
        for r in arr:
            arm=r["policies"]["arms"][name];k=r["n"]//2
            mag.update(k-int(s) for s in arm["excluded"] if int(s)<k-1)
            floor=r["reference"]["floor"]+1e-7
            possible=[int(s) for s,L in arm["lower_bounds"].items() if float(F(L))>floor]
            oracle_unique+=len(possible)==k
            oracle_lower+=sum(s<k-1 for s in possible)
            if arm["certified_spin"] is not None:
                s=arm["certified_spin"]
                certs.append(dict(id=r["id"],spin=s,ground_spin_numeric=r["reference"]["spins"],magnons=k-s,
                                  energy_error=arm["error"],
                                  margin=str(min(F(z["lower"])-F(z["U"]) for z in arm["excluded"].values()))))
        by[name]=dict(excluded_magnon_counts=dict(sorted(mag.items())),oracle_unique=oracle_unique,
                      oracle_lower_spin_exclusions=oracle_lower,certified=certs)
    all_duals=[z for x in arr for z in [x["rdm"]["global-overlap"],*x["rdm"]["pair"].values(),*x["rdm"]["overlap"].values()]]
    costs={}
    for a in ("global-overlap","pair","overlap"):
        zs=[z for x in arr for z in ([x["rdm"][a]] if a=="global-overlap" else x["rdm"][a].values())]
        costs[a]=sum(z["setup_seconds"]+z["solve_seconds"]+z.get("repair_seconds",0) for z in zs)
    out[group]=dict(arms=by,rdm_cost_seconds=costs,
                    statuses=dict(Counter(t["status"] for z in all_duals for t in z["attempts"])),
                    largest_repair_loss=max(float(F(z["repair_loss"])) for z in all_duals if z["status"]=="certified"))
assert len(out["primary"]["arms"]["overlap"]["certified"])==7
assert out["primary"]["arms"]["overlap"]["oracle_unique"]==9
assert out["primary"]["arms"]["pair"]["oracle_unique"]==8
assert all(not z["certified"] for z in out["scale"]["arms"].values())
gap=result["primary"]["mean_gap"]
data=dict(status="descriptive oracle comparison is not a new certificate",
          results_sha256=sha256((here/"results.json").read_bytes()).hexdigest(),
          overlap_gap_reduction=1-gap["overlap"]/gap["pair"],**out)
path=here/"DIAGNOSIS.json";raw=(json.dumps(data,indent=2)+"\n").encode("utf-8")
if path.exists():assert path.read_bytes()==raw
else:path.write_bytes(raw)
print("Incremental overlap gap reduction",data["overlap_gap_reduction"])
print("Certified spin counts", {k:len(z["certified"]) for k,z in out["primary"]["arms"].items()})
