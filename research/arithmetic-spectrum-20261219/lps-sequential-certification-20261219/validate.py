"""Read-only independent audit of the final tables and worked witness."""
from pathlib import Path
import json,hashlib,itertools
from fractions import Fraction as F
from math import comb

P=Path(__file__).resolve().parent/"receipts"
load=lambda n:json.loads((P/n).read_text())
freeze=load("EARLY.json")
out=load("OUTCOMES.json")
assert hashlib.sha256((P/"EARLY.json").read_bytes()).hexdigest()==out["freeze_sha256"]
budgets=[4,6,10,14,20,28,40,60]
truth={};graphs={}
for name,_ in freeze["inputs"]:
    a=load("full/"+name+".json");graphs[name]=a
    assert sum(a["nontrivial_counts"])==12179
    assert sum(sum(r["regular"]) for r in a["rows"])==12179
    assert all(sum(r["counts"])==r["dimension"] for r in a["rows"])
    truth.update({(name,r["sector"]):r["counts"][0]>0 for r in a["rows"]})
assert graphs["lps-5-29"]["norm_factors"]==graphs["whole-conjugation"]["norm_factors"]
raw=out["scored_rows"]
dedup=[r for r in raw if r["dedup"]]
assert len(raw)==len(dedup)==96
assert len({(r["name"],r["sector"]) for r in raw})==96
for r in raw:
    assert r["truth"]==truth[r["name"],r["sector"]]
    fallback=next(b for b in budgets if b>=2*r["dimension"])
    assert r["fallback_budget"]==fallback
    for k in ("P","W"):
        z=r[k];cert=z["moment"]
        if cert:assert (cert["verdict"]=="fail")==r["truth"] and cert["budget"] in budgets
        assert z["stop_budget"]==min(fallback,cert["budget"] if cert else 60)
    assert r["W"]["stop_budget"]<=r["P"]["stop_budget"]
for k in ("P","W"):
    got=out["deduplicated"][k]
    assert got["sum_stop"]==sum(r[k]["stop_budget"] for r in dedup)
    assert got["graph_max"]=={n:max(r[k]["stop_budget"] for r in dedup if r["name"]==n)
                              for n in sorted({r["name"] for r in dedup})}
    for row,b in zip(got["coverage"],budgets,strict=True):
        assert row["budget"]==b
        assert row["moment_calls"]==sum(r[k]["moment"] is not None and r[k]["moment"]["budget"]<=b for r in dedup)
        assert row["completed_with_fallback"]==sum(r[k]["stop_budget"]<=b for r in dedup)
        assert row["moment_errors"]==row["stop_errors"]==0

# A completely rational worked example: no algebraic interval library.
c=next(x for x in freeze["cases"] if x["name"]=="H-0")
r=next(x for x in c["rows"] if x["sector"]=="F02.1")
m=[F(v[0]) for v in c["moments"]["F02"][:6]]
u=[F(v[0]) for v in r["W"]["polynomial"]]
assert m==[28,164,1812,23618,330980,4827214]
assert m[5]>20**5
shift=[sum(u[i]*comb(i,j)*20**(i-j) for i in range(j,len(u))) for j in range(len(u))]
assert shift==[F(1),F(19068534,109099619),F(710822,109099619)]
trace=sum(a*b*m[i+j] for i,a in enumerate(u) for j,b in enumerate(u))
assert trace==F(89873412,109099619)<1
assert not truth["H-0","F02.1"]
variants=[n for n in graphs if n not in ("lps-5-29","whole-conjugation")]
duplicates=[(a,b) for a,b in itertools.combinations(variants,2)
            if graphs[a]["norm_factors"]==graphs[b]["norm_factors"]]
assert not duplicates
validation={"frozen_sha_verified":True,"full_sector_rows_verified":len(truth),
            "scored_rows_verified":len(raw),"coverage_rows_verified":2*len(budgets),
            "example":{"graph":"H-0","sector":"F02.1","raw_m5":int(m[5]),
                       "shifted_polynomial":[str(x) for x in shift],"trace":str(trace)},
            "duplicate_full_norm_factor_pairs":duplicates}
(P/"VALIDATION.json").write_text(json.dumps(validation,indent=2)+"\n",encoding="utf-8")
print(validation)
