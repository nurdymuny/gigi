"""Post-scoring signed-root check from already saved unsquared moments."""
import json
import math
from pathlib import Path
from fractions import Fraction
from flint import fmpq_poly as Q, fmpq
from sector_study import Root,newton,count

OUT=Path(__file__).resolve().parent/"receipts"
ZERO=Q([0])
def pol(x): return Q([fmpq(v) for v in x])
def load(name):return json.loads((OUT/name).read_text())


def squared(P,f):
    # If P_signed(x)=prod(x-lambda), then
    # (-1)^d P_signed(x) P_signed(-x)=prod(x^2-lambda^2).
    d=len(P)-1
    a=[ZERO for _ in range(2*d+1)]
    for i,u in enumerate(P):
        for j,v in enumerate(P):
            a[i+j]=(a[i+j]+(-1)**(d+j)*u*v)%f
    assert all(not x for x in a[1::2])
    return a[::2]


def main():
    result=load("sector-results.json")
    tables={q:load(f"class-table-{q}.json") for q in (13,17)}
    names={x["sector"]:x["standard_name"] for x in load("torus-check.json")["matches"]}
    records=[]
    for graph in result["graphs"]:
        q=graph["q"];T=Fraction(20 if q==13 else 52)
        scale=10**10
        lower=Fraction(math.isqrt(T.numerator*scale**2//T.denominator),scale)
        upper=lower+Fraction(1,scale)
        assert lower**2<T<upper**2
        sectors={s["sector"]:s for s in graph["sectors"]}
        for a in tables[q]["factors"]:
            k=a["id"];f=pol(a["f"]);d=a["dimension"]
            m=[pol(u) for u in graph["unsquared_moments"][k]]
            P=newton(m,d,f)
            assert squared(P,f)==[pol(u) for u in graph["field_polynomials"][k]]
            for j,iv in enumerate(a["root_intervals"],1):
                rt=Root(f,j,iv)
                pos0=count(P,lower,f,rt);pos1=count(P,upper,f,rt)
                neg0=count(P,-upper,f,rt);neg1=count(P,-lower,f,rt)
                assert pos0==pos1 and neg0==neg1 and pos0[2]==neg0[2]==0
                pos,neg=pos0[0],neg0[1]
                sector=f"{k}.{j}"
                assert pos+neg==sectors[sector]["block_counts"][0]
                records.append({"graph":graph["name"],"sector":sector,
                                "standard_name":names.get(sector) if q==13 else None,
                                "positive_violations":pos,"negative_violations":neg,
                                "dimension":d,"trivial":sectors[sector]["trivial"]})
    (OUT/"signed-check.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
    print("signed Newton/squared consistency PASS",len(records),"individual sectors")
    for r in records:
        if not r["trivial"] and r["positive_violations"]+r["negative_violations"]:
            print(r["graph"],r["standard_name"],r["positive_violations"],r["negative_violations"])


if __name__=="__main__":main()
