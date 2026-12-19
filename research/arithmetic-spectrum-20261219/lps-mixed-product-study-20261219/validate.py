"""Read-only validation of frozen features and exact outcome scoring."""
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import json

from flint import fmpq_poly as P, fmpq
from sector_core import Root, fq
from predict import sha,load,confusion

OUT=Path(__file__).resolve().parent/"receipts"
SCALE=2**20
ZERO=P([0])


def poly(a):return P([fmpq(x) for x in a])


def direct_psd(m,u,f,rt):
    # Independent of the pre-expanded minor polynomials in predict.py:
    # apply the explicit principal determinant formulas to the matrix
    # entries at one rational endpoint.
    A=[[((m[i+j]*fq(u)-m[i+j+1])%f) for j in range(3)] for i in range(3)]
    determinants=[A[i][i] for i in range(3)]
    determinants.extend((A[i][i]*A[j][j]-A[i][j]*A[j][i])%f for i,j in combinations(range(3),2))
    a,b,c=A[0];d,e=A[1][1:];g=A[2][2]
    determinants.append((a*d*g+2*b*c*e-a*e*e-d*c*c-g*b*b)%f)
    return all(rt.sign(x)>=0 for x in determinants)


def moments(case,factor):
    f=poly(factor["f"])
    chars=[poly(v) for v in factor["characters"]]
    m=[sum((a*b for a,b in zip(chars,row)),ZERO)%f for row in case["full"]]
    assert [[str(v) for v in x] for x in m]==case["moments"][factor["id"]]
    return m[::2],f


def check_feature(case,factor,ordn,feat):
    m,f=moments(case,factor)
    rt=Root(f,ordn,factor["root_intervals"][ordn-1])
    a=feat["a"]
    assert direct_psd(m,Fraction(a,SCALE),f,rt)
    if a:assert not direct_psd(m,Fraction(a-1,SCALE),f,rt)
    def check_ratio(num,den,score):
        k=int(Fraction(score)*SCALE)
        assert Fraction(k,SCALE)==Fraction(score)
        if not den:assert not num and not k;return
        assert rt.sign((num-den*fq(Fraction(k,SCALE)))%f)<=0
        if k:assert rt.sign((num-den*fq(Fraction(k-1,SCALE)))%f)>0
    check_ratio(m[5],m[4],feat["C"])
    check_ratio(m[1],m[0],feat["E"])
    fail=not direct_psd(m,Fraction(20),f,rt)
    safe=rt.sign((m[5]-P([20**5]))%f)<=0
    assert not(fail and safe)
    assert feat["selective"]==("fail" if fail else "safe" if safe else "unresolved")


def validate_short():
    frozen=load(OUT/"PREDICTION.json")
    dev=load(OUT/"development.json");hold=load(OUT/"holdout-short.json")
    assert sha(OUT/"development.json")==frozen["development_sha256"]
    assert sha(OUT/"holdout-short.json")==frozen["holdout_short_sha256"]
    nchecks=0
    for q,packet in ((13,dev),(17,hold)):
        table=load(OUT/f"class-table-{q}.json")
        factors={a["id"]:a for a in table["factors"]}
        cases=[packet["baseline"]]+packet["cases"]
        if q==17:cases.append(packet["control"])
        for r in cases:
            for sector,feat in r["features"].items():
                k,j=sector.split(".")
                check_feature(r,factors[k],int(j),feat)
                nchecks+=1
            assert all(a>=0 for row in r["mixed"] for a in row)
            for l in range(1,11):
                assert r["full"][l]==[x+y+z for x,y,z in zip(r["pure_R"][l],r["pure_U"][l],r["mixed"][l])]
                assert r["pure_R"][l]==packet["baseline"]["pure_R"][l]
                assert r["pure_U"][l]==packet["baseline"]["pure_U"][l]
        if q==17:
            for row in frozen["rows"]:
                r=next(a for a in packet["cases"] if a["name"]==row["name"])
                feat=r["features"][row["sector"]]
                b=packet["baseline"]["features"][row["sector"]]
                assert row["a"]==feat["a"] and row["a_baseline"]==b["a"]
                assert Fraction(row["A"])==Fraction(feat["a"]-b["a"],20*SCALE-b["a"])
                for k in ("B","C","E"):assert Fraction(row[k])==Fraction(feat[k])
                for k,t in frozen["thresholds"].items():
                    assert row["predictions"][k]==(Fraction(row[k])>=Fraction(t))
                assert row["selective"]==feat["selective"]
    # Recompute threshold selections with independent integer fitness
    # 2*BA*P*N = TP*N + TN*P, then highest threshold on ties.
    for k in ("A","B","C","E"):
        rows=[r for r in dev["rows"] if r["dedup"] and r[k] is not None]
        ts=sorted({Fraction(r[k]) for r in rows});ts+=[ts[-1]+1]
        p=sum(r["truth"] for r in rows);n=len(rows)-p
        best=max(ts,key=lambda t:(
            sum(r["truth"] and Fraction(r[k])>=t for r in rows)*n+
            sum(not r["truth"] and Fraction(r[k])<t for r in rows)*p,t))
        assert best==Fraction(frozen["thresholds"][k])
    return nchecks


def main():
    nchecks=validate_short()
    outcome=load(OUT/"OUTCOMES.json")
    pred=load(OUT/"PREDICTION.json")
    truth={(a["name"],s["sector"]):s["block_counts"][0]>0 for a in
           load(OUT/"full-sector/sector-results.json")[2:] for s in a["sectors"] if not s["trivial"]}
    assert len(truth)==len(pred["rows"])
    by={(a["name"],a["sector"]):a for a in outcome["scored_rows"]}
    for row in pred["rows"]:
        key=row["name"],row["sector"]
        assert by[key]["truth"]==truth[key] and by[key]["predictions"]==row["predictions"]
    dedup=[r for r in pred["rows"] if r["dedup"]]
    for k in ("A","B","C","E","always-safe"):
        stats=confusion([truth[r["name"],r["sector"]] for r in dedup],[r["predictions"][k] for r in dedup])
        for key,value in stats.items():
            assert str(value)==str(outcome["scores"]["deduplicated"][k][key])
    decisions=[r for r in dedup if r["selective"]!="unresolved"]
    assert all(truth[r["name"],r["sector"]]==(r["selective"]=="fail") for r in decisions)
    record={"frozen_feature_checks":nchecks,"frozen_thresholds_verified":4,
            "all_frozen_predictions_recomputed":len(pred["rows"]),
            "outcome_row_map_verified":len(truth),"selective_decisions_verified":len(decisions),
            "method":"direct principal minors at exact rational endpoints, exact re-scoring"}
    (OUT/"VALIDATION.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
    print(record)


if __name__=="__main__":main()
