"""Post-freeze complete exact sector certificate and stopping-budget audit."""
import sys
import json
import statistics
from collections import Counter
from fractions import Fraction
from pathlib import Path
from flint import fmpz_poly, fmpq_poly as P

import sector_core as sec
from sequential import (ROOT,OUT,FREEZE,BUDGETS,T,ZERO,ONE,sha,load,save,serial,coeff,pol,
                        walk_counts,base_proofs,decide_base,moment_witness,decide_witness,pivots,psd,
                        leading_rank,dot,import_file,MIXED)

FREEZE_SHA="1760e5fcf5153d6695379011b527118895906be8baa34fbb097c0ba2778edb0c"
FREEZE_COMMIT="3c142e0b7bef156bf412293929e1505fe86a3b21"
FULL=OUT/"full"
FULL.mkdir(exist_ok=True)


def square_from_signed(A,f):
    d=len(A)-1
    res=[ZERO]*(2*d+1)
    for i,a in enumerate(A):
        for j,b in enumerate(A):
            res[i+j]=(res[i+j]+(-1)**(d+j)*a*b)%f
    assert all(not x for x in res[1::2])
    return res[::2]


def integer_sign_count(F):
    a=list(F(fmpz_poly([T,1])))
    sig=[(x>0)-(x<0) for x in a]
    pos=sec.variations(sig);neg=sec.variations([(-1)**i*x for i,x in enumerate(sig)])
    zero=next(i for i,x in enumerate(a) if x)
    assert pos+neg+zero==F.degree()
    return [pos,neg,zero]


def power_sums(F,kmax):
    a=list(F);d=len(a)-1;assert a[-1]==1
    s=[d]
    for j in range(1,kmax+1):
        v=-sum(a[d-k]*s[j-k] for k in range(1,min(j-1,d)+1))
        if j<=d:v-=j*a[d-j]
        s.append(v)
    return s


def verify_witness(cert,m,f,rt):
    # Re-evaluate the early proof against the independently accumulated
    # full count's PREFIX, not an eigenvalue or rounded feature.
    b=cert["budget"];k=b//2;m=m[:k+1];kind=cert["kind"]
    if kind in ("power-safe","localizing"):
        got=decide_base(base_proofs(m,f),rt)
        assert got and got["kind"]==kind and got["verdict"]==cert["verdict"]
        return
    if kind=="polynomial-safe":
        pp=[pol(a) for a in cert["polynomial"]]
        assert len(pp)-1<=k//2
        assert dot(pp,[P([T**i]) for i in range(len(pp))],f)==ONE
        q=sec.shift(pp,Fraction(T),f)
        signs=[rt.sign(v) for v in q[1:]]
        assert all(v>=0 for v in signs) and any(v>0 for v in signs)
        tr=sum((a*c*m[i+j] for i,a in enumerate(pp) for j,c in enumerate(pp)),ZERO)%f
        assert tr==pol(cert["trace"]) and rt.sign(tr-ONE)<=0
        assert cert["verdict"]=="safe"
        return
    assert kind=="rank-closure"
    h=[pol(a) for a in cert["annihilator"]];r=len(h)-1
    assert h[-1]==ONE and 2*r<=k
    assert not sum((a*c*m[i+j] for i,a in enumerate(h) for j,c in enumerate(h)),ZERO)%f
    H=[[m[i+j] for j in range(r)] for i in range(r)]
    rank,diag=leading_rank(H,f)
    assert rank==r and all(rt.sign(v)>0 for v in diag)
    score=sec.count(h,Fraction(T),f,rt)
    assert score==cert["distinct_counts"]
    assert cert["verdict"]==("fail" if score[0]>0 else "safe")


def calculate(data,S,name,old):
    W,ind,receipt=walk_counts(data,S,name,60)
    oldfile=OUT/"walks-40"/(name+"-class.csv")
    assert sha(oldfile)==old["walk"]["walk_sha256"]
    prefix=[list(map(int,r.split(",")))[:len(data[2])] for r in oldfile.read_text().splitlines()]
    assert W[:41]==prefix==ind[:41]
    N=len(data[0]);e=data[4]
    oldrows={a["sector"]:a for a in old["rows"]}
    fields={};rows=[];allfactors=Counter();globaltrace=[0]*61
    for a in data[-1]:
        f=a["f"];d=a["d"];k=a["id"]
        # Independent Python right-walk class sums are the outcome input.
        signed_m=[sec.moment(a["chi"],row,f) for row in ind]
        m=signed_m[::2]
        assert [coeff(x) for x in m[:21]]==old["moments"][k]
        C=sec.newton(m,d,f)
        signed=sec.newton(signed_m,d,f)
        assert square_from_signed(signed,f)==C
        norm=sec.norm(C,f)
        assert norm.degree()==d*f.degree()
        sums=power_sums(norm,30)
        assert all(sums[j]==sec.field_trace(m[j],f) for j in range(31))
        lead,factors=norm.factor();assert lead==1
        for G,mult in factors:allfactors[tuple(int(v) for v in G)]+=mult*d
        for j,t in enumerate(signed_m):globaltrace[j]+=d*sec.field_trace(t,f)
        fields[k]={"dimension":d,"factor_degree":f.degree(),
                   "squared_polynomial":[coeff(v) for v in C],
                   "signed_polynomial":[coeff(v) for v in signed],
                   "norm":[int(v) for v in norm]}
        if a["name"]=="trivial":
            assert C==[P([-36]),ONE]
            continue
        # Complete true counts before deciding final comparison. All
        # early calls remain the frozen calls; additional b=60 moment-only
        # decisions are computed only for unresolved units.
        proofs=None;witness=None
        for rt in a["roots"]:
            lab=f'{k}.{rt.ordinal}';r=oldrows[lab]
            score=sec.count(C,Fraction(T),f,rt)
            truth=score[0]>0
            fallback=next(b for b in BUDGETS if b>=2*d)
            obj={"sector":lab,"dimension":d,"counts":score,"regular":[d*v for v in score],
                 "truth":truth,"fallback_budget":fallback,"dedup":r.get("dedup",False),
                 "old_fitted":r.get("old_fitted")}
            for method in ("P","W"):
                c=r[method]
                if c:verify_witness(c,m,f,rt)
                if c is None:
                    if proofs is None:proofs=base_proofs(m,f)
                    p=decide_base(proofs,rt)
                    if not p and method=="W":
                        if witness is None:witness=moment_witness(m,f)
                        p=decide_witness(witness,f,rt)
                    if p:c={**p,"budget":60}
                if c:
                    verify_witness(c,m,f,rt)
                moment_ok=(c is None or (c["verdict"]=="fail")==truth)
                stop=min(c["budget"] if c else 60,fallback)
                kind=c["kind"] if c and c["budget"]<=fallback else "full-newton"
                obj[method]={"moment":c,"moment_correct":moment_ok,"stop_budget":stop,
                             "stop_kind":kind,"stop_correct":moment_ok if kind!="full-newton" else True}
            rows.append(obj)
    assert all(v==N*ind[j][e] for j,v in enumerate(globaltrace))
    assert sum((len(f)-1)*m for f,m in allfactors.items())==N
    # Independent rational root count of the complete (factored) regular
    # polynomial, including the single trivial +d eigenvalue.
    total=[0,0,0]
    for f,m in allfactors.items():
        sc=integer_sign_count(fmpz_poly(list(f)))
        total=[x+y*m for x,y in zip(total,sc)]
    nontrivial=[sum(r["regular"][j] for r in rows) for j in range(3)]
    assert total==[nontrivial[0]+1,nontrivial[1],nontrivial[2]]
    assert sum(nontrivial)==N-1
    obj={"name":name,"rows":rows,"nontrivial_counts":nontrivial,
         "fields":fields,"norm_factors":[{"factor":list(f),"multiplicity":m} for f,m in sorted(allfactors.items())],
         "global_trace":[int(v) for v in globaltrace],"walk":receipt}
    save(FULL/(name+".json"),obj)
    print(name,"full",nontrivial,"early calls by 20",
          [sum(r[k]["moment"] is not None and r[k]["moment"]["budget"]<=20 for r in rows) for k in ("P","W")],
          "graph stops",[max(r[k]["stop_budget"] for r in rows) for k in ("P","W")],flush=True)
    return obj


def stats(rows):
    out={}
    for me in ("P","W"):
        coverage=[]
        for b in BUDGETS:
            a=[r for r in rows if r[me]["moment"] and r[me]["moment"]["budget"]<=b]
            done=[r for r in rows if r[me]["stop_budget"]<=b]
            coverage.append({"budget":b,"moment_calls":len(a),"moment_errors":sum(not r[me]["moment_correct"] for r in a),
                             "completed_with_fallback":len(done),"stop_errors":sum(not r[me]["stop_correct"] for r in done)})
        stop=[r[me]["stop_budget"] for r in rows]
        out[me]={"coverage":coverage,"mean_stop":str(Fraction(sum(stop),len(stop))),
                 "median_stop":statistics.median(stop),"sum_stop":sum(stop),
                 "stop_kinds":dict(Counter(r[me]["stop_kind"] for r in rows)),
                 "strictly_before_fallback":sum(r[me]["stop_budget"]<r["fallback_budget"] for r in rows),
                 "graph_max":{name:max(r[me]["stop_budget"] for r in rows if r["name"]==name)
                              for name in sorted({r["name"] for r in rows})}}
    out["full_only"]={"sum_budget":sum(r["fallback_budget"] for r in rows),
                      "mean_budget":str(Fraction(sum(r["fallback_budget"] for r in rows),len(rows))),
                      "graph_max":{name:max(r["fallback_budget"] for r in rows if r["name"]==name)
                                   for name in sorted({r["name"] for r in rows})}}
    out["n"]=len(rows);out["failing"]=sum(r["truth"] for r in rows)
    old=import_file("prior_score",MIXED/"predict.py")
    out["old_fitted"]={}
    for k in ("A","B","C","E"):
        a=[r for r in rows if r["old_fitted"][k] is not None]
        out["old_fitted"][k]={"n":len(a),**serial(old.confusion([r["truth"] for r in a],[r["old_fitted"][k] for r in a]))}
    return out


def main():
    assert sys.argv[1:]==[FREEZE_COMMIT]
    assert sha(FREEZE)==FREEZE_SHA
    rec=load(FREEZE)
    assert sha(OUT/"selection.json")==rec["selection_sha256"]
    assert sha(OUT/"class-table-29.json")==rec["class_table_sha256"]
    for path,h in rec["source_hashes"].items():assert sha(ROOT/path)==h
    sec.OUT=FULL
    data=sec.class_data(5,29)
    assert sha(FULL/"class-table-29.json")==rec["class_table_sha256"]
    results=[]
    for (name,S),old in zip(rec["inputs"],rec["cases"],strict=True):
        assert name==old["name"]
        v=calculate(data,sorted(map(tuple,S)),name,old)
        if name in ("lps-5-29","whole-conjugation"):assert v["nontrivial_counts"][0]==0
        results.append(v)
    assert results[0]["fields"]==results[1]["fields"] and results[0]["norm_factors"]==results[1]["norm_factors"]
    raw=[{"name":x["name"],**r} for x in results[2:] for r in x["rows"]]
    dedup=[r for r in raw if r["dedup"]]
    s=stats(dedup);r=stats(raw)
    def b20(side):return next(x for x in s[side]["coverage"] if x["budget"]==20)["moment_calls"]
    q1=all(x[k]["moment_correct"] and x[k]["stop_correct"] for graph in results for x in graph["rows"] for k in ("P","W"))
    q2=b20("W")>b20("P")
    record={"freeze_commit":FREEZE_COMMIT,"freeze_sha256":FREEZE_SHA,"Q0":True,"Q1":q1,"Q2":q2,"Q3":True,
            "deduplicated":s,"raw":r,"graph_counts":[{"name":v["name"],"counts":v["nontrivial_counts"]} for v in results],
            "early_class_values_verified":sum(a["walk"]["values"] for a in rec["cases"]),
            "full_class_values_verified":sum(a["walk"]["values"] for a in results),
            "scored_rows":raw}
    save(OUT/"OUTCOMES.json",record)
    print("SCORES",q1,q2,json.dumps(s,indent=2),flush=True)


if __name__=="__main__":main()
