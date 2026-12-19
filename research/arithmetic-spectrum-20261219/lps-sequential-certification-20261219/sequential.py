"""Prospective bounded moment-certification phase, no full spectra."""
from fractions import Fraction
from pathlib import Path
from collections import Counter,deque
import hashlib
import importlib.util
import json
import itertools
import subprocess
import sys
import time

from flint import fmpq_poly as P,fmpq
import sector_core as sec

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"receipts"
OUT.mkdir(exist_ok=True)
PREV=ROOT.parent/"lps-arithmetic-study-20261219"
MIXED=ROOT.parent/"lps-mixed-product-study-20261219"
REG="36d464474714f03f723ac3d771f1f637ba63c0c4"
FREEZE=OUT/"EARLY.json"
BUDGETS=(4,6,10,14,20,28,40,60)
T=20
ZERO=P([0]);ONE=P([1])
Q=2**20

def save(path,obj):Path(path).write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
def load(path):return json.loads(Path(path).read_text())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def coeff(a):return [str(v) for v in a]
def pol(a):return P([fmpq(v) for v in a])
def serial(x):
    if isinstance(x,Fraction):return str(x)
    if isinstance(x,dict):return {k:serial(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [serial(v) for v in x]
    return x

def import_file(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def inv(a,f):
    g,s,_=a.xgcd(f)
    assert g==ONE
    return s%f
def dot(a,b,f):return sum((x*y for x,y in zip(a,b)),ZERO)%f


def pivots(A,f):
    """Exact symmetric elimination; an all-zero diagonal with a
    nonzero off-diagonal is an indefinite terminal block."""
    A=[row[:] for row in A];out=[]
    while A:
        i=next((j for j in range(len(A)) if A[j][j]),None)
        if i is None:return out,all(not v for row in A for v in row)
        if i:
            A[0],A[i]=A[i],A[0]
            for row in A:row[0],row[i]=row[i],row[0]
        d=A[0][0];out.append(d);v=inv(d,f)
        A=[[(A[j][k]-A[j][0]*A[0][k]*v)%f for k in range(1,len(A))] for j in range(1,len(A))]
    return out,True


def psd(info,rt):
    values,terminal=info
    return terminal and all(rt.sign(v)>0 for v in values)


def leading_rank(H,f):
    """Leading monomial Gram rank; rank loss must leave zero Schur block."""
    A=[r[:] for r in H];p=[]
    while A:
        d=A[0][0]
        if not d:
            assert all(not v for row in A for v in row)
            return len(p),p
        p.append(d);e=inv(d,f)
        A=[[(A[i][j]-A[i][0]*A[0][j]*e)%f for j in range(1,len(A))] for i in range(1,len(A))]
    return len(p),p


def solve(A,b,f):
    x=[row[:]+[z] for row,z in zip(A,b)];n=len(b)
    for k in range(n):
        i=next(i for i in range(k,n) if x[i][k])
        x[i],x[k]=x[k],x[i]
        a=inv(x[k][k],f)
        x[k]=[(v*a)%f for v in x[k]]
        for i in range(n):
            if i==k:continue
            c=x[i][k]
            if c:x[i]=[(v-c*w)%f for v,w in zip(x[i],x[k])]
    y=[r[-1] for r in x]
    assert all(dot(row,y,f)==v for row,v in zip(A,b))
    return y


def moment_witness(m,f):
    k=len(m)-1;s=k//2
    H=[[m[i+j] for j in range(s+1)] for i in range(s+1)]
    rank,ldl=leading_rank(H,f)
    assert rank>=1
    if rank<s+1:
        J=[r[:rank] for r in H[:rank]]
        h=solve(J,[-m[i+rank] for i in range(rank)],f)+[ONE]
        t=sum((a*b*m[i+j] for i,a in enumerate(h) for j,b in enumerate(h)),ZERO)%f
        assert not t and len(h)==rank+1
        return {"method":"rank","p":h,"pivots":ldl}
    z=[P([T**i]) for i in range(s+1)]
    u=solve(H,z,f)
    den=dot(z,u,f)
    norm=inv(den,f)
    p=[(v*norm)%f for v in u]
    assert dot(z,p,f)==ONE
    trace=sum((a*b*m[i+j] for i,a in enumerate(p) for j,b in enumerate(p)),ZERO)%f
    assert trace==norm
    shifted=sec.shift(p,Fraction(T),f)
    assert shifted[0]==ONE
    return {"method":"polynomial","p":p,"pivots":ldl,"trace":trace,"shifted":shifted}


def decide_witness(w,f,rt):
    assert all(rt.sign(v)>0 for v in w["pivots"])
    if w["method"]=="rank":
        counts=sec.count(w["p"],Fraction(T),f,rt)
        return {"verdict":"fail" if counts[0]>0 else "safe","kind":"rank-closure",
                "annihilator":[coeff(v) for v in w["p"]],"distinct_counts":counts}
    assert rt.sign(w["trace"])>0
    signs=[rt.sign(v) for v in w["shifted"][1:]]
    if all(v>=0 for v in signs) and any(v>0 for v in signs) and rt.sign(w["trace"]-ONE)<=0:
        return {"verdict":"safe","kind":"polynomial-safe","polynomial":[coeff(v) for v in w["p"]],
                "trace":coeff(w["trace"]),"shift_signs":signs}
    return None


def base_proofs(m,f):
    k=len(m)-1;r=(k-1)//2
    K=[[(m[i+j]*T-m[i+j+1])%f for j in range(r+1)] for i in range(r+1)]
    return pivots(K,f),m[k]-P([T**k])


def decide_base(proofs,rt):
    v,raw=proofs
    fail=not psd(v,rt);safe=rt.sign(raw)<=0
    assert not(fail and safe)
    if fail:return {"verdict":"fail","kind":"localizing","pivot_signs":[rt.sign(x) for x in v[0]],
                    "terminal_zero":v[1]}
    if safe:return {"verdict":"safe","kind":"power-safe"}
    return None


def synthetic():
    f=P([0,1]);rt=sec.Root(f,1,(0,0))
    def moments(a):return [P([sum(v**j for v in a)]) for j in range(3)]
    m=moments([9,9,16,16]);w=moment_witness(m,f)
    assert not decide_base(base_proofs(m,f),rt)
    q=decide_witness(w,f,rt)
    assert q and q["verdict"]=="safe" and w["p"]==[P([fmpq(-163,137)]),P([fmpq(15,137)])]
    assert w["trace"]==P([fmpq(98,137)])
    m=moments([9,9,16,21]);bad=decide_witness(moment_witness(m,f),f,rt)
    assert not bad or bad["verdict"]!="safe"
    m=moments([4,4,4,4]);r=decide_witness(moment_witness(m,f),f,rt)
    assert r["kind"]=="rank-closure" and r["verdict"]=="safe"
    assert not psd(pivots([[ZERO,ONE],[ONE,ZERO]],f),rt)
    save(OUT/"synthetic.json",{"safe_control":q,"violating_control":bad,
         "rank_control":r,"zero_diagonal_indefinite_refused":True})


def choose_graphs(data):
    q=29;p=5;V=data[0];full=import_file("lps_reference",PREV/"study.py")
    a,S=full.lps(p,q);assert full.group(p,q)==V
    pairs=sorted(set(tuple(sorted((s,sec.inv(s,q)))) for s in S))
    assert len(pairs)==3
    removed=pairs[0];R=sorted(set(S)-set(removed))
    fixed=lambda s:{x for x in range(q+1) if sec.point(s,x,q)==x}
    occupied=set().union(*(fixed(s) for s in R))
    possible={}
    for h in V:
        u=tuple(sorted(sec.conj(h,s,q) for s in removed))
        possible.setdefault(u,h)
    buckets={"H":[],"L":[]};ex=Counter()
    for pair,h in sorted(possible.items()):
        if pair==removed:ex["original"]+=1;continue
        if len(set(pair))!=2 or sec.I in pair:ex["invalid"]+=1;continue
        if set(pair)&set(R):ex["overlap"]+=1;continue
        o=sorted(fixed(pair[0])&occupied);z="H" if o else "L"
        buckets[z].append({"pair":pair,"conjugator":h,"overlap":o,"generators":sorted(R+list(pair))})
    selected=[]
    for z,cases in buckets.items():
        n=len(cases)
        for i in sorted({j*(n-1)//2 for j in range(3)}) if n else []:
            item={"name":f"{z}-{i}","rank":i,"stratum":z,**cases[i]}
            par,bip=full.levels(item["generators"],q)
            item["connected"]=len(par)==len(V)
            if item["connected"]:assert not bip
            selected.append(item)
    h=next(h for h in V if sorted(sec.conj(h,s,q) for s in S)!=S)
    control=sorted(sec.conj(h,s,q) for s in S)
    for gens in (S,control):
        par,bip=full.levels(gens,q);assert len(par)==len(V) and not bip
    def canonical(gens):
        return min(tuple(sorted(sec.conj(h,s,q) for s in gens)) for h in V)
    seen={}
    for item in sorted(selected,key=lambda a:a["name"]):
        if item["connected"]:
            key=canonical(item["generators"])
            seen.setdefault(key,item["name"]);item["representative"]=seen[key]
    rec={"p":5,"q":29,"quaternions":a,"baseline":S,"removed":removed,"retained":R,
         "candidate_total":len(possible),"excluded":dict(ex),"strata":buckets,
         "selected":selected,"control":{"h":h,"generators":control}}
    save(OUT/"selection.json",rec)
    print("selected",[(a["name"],a["connected"]) for a in selected],"strata",[(k,len(v)) for k,v in buckets.items()],flush=True)
    return rec


def walk_counts(data,S,name,length):
    q=29;V,index,classes,label,e,_=data
    d=len(S);assert d==6 and len(set(S))==d and sec.I not in S
    assert all(sec.inv(t,q) in S and sec.detsign(t,q)==1 for t in S)
    source=index[sec.I];target=next(index[a[0]] for i,a in enumerate(classes) if i!=e)
    c=len(classes);labels=[label[g] for g in V];n=len(V)
    left=[[index[sec.mul(s,g,q)] for s in S] for g in V]
    assert all(len(set(row))==d and i not in row for i,row in enumerate(left))
    assert all(i in left[j] for i,row in enumerate(left) for j in row)
    folder=OUT/f"walks-{length}";folder.mkdir(exist_ok=True)
    cfg=folder/"class-labels.txt"
    cfg.write_text(f"{c} {target}\n"+" ".join(map(str,labels))+"\n",encoding="ascii")
    graph=folder/(name+".graph")
    edges=sorted((i,j) for i,row in enumerate(left) for j in row if i<j)
    assert len(edges)*2==n*d
    graph.write_text(f"{n} {d} {source} {length}\n"+"".join(f"{i} {j}\n" for i,j in edges),encoding="ascii")
    r=subprocess.check_output([str(sec.EXE),str(graph),str(cfg),str(length)],text=True)
    got=[list(map(int,row.split(","))) for row in r.splitlines()]
    assert len(got)==length+1 and all(len(row)==c+2 for row in got)
    # Replay every class count by right multiplication, then retain the
    # independently generated class counts for the final truth phase.
    right=[[index[sec.mul(g,s,q)] for s in S] for g in V]
    x=[int(i==source) for i in range(n)]
    independent=[]
    for ell,row in enumerate(got):
        expected=[0]*c
        for i,v in enumerate(x):expected[labels[i]]+=v
        assert row==expected+[x[source],x[target]] and sum(expected)==d**ell
        independent.append(expected)
        if ell<length:x=[sum(x[j] for j in row) for row in right]
    raw=folder/(name+"-class.csv");raw.write_text(r,encoding="ascii")
    return [a[:c] for a in got],independent,{"name":name,"length":length,"graph_sha256":sha(graph),
                  "walk_sha256":sha(raw),"values":(length+1)*c}


def early_case(data,S,name,prior_predictor):
    W,_,receipt=walk_counts(data,S,name,40)
    rows=[];features={};moments={}
    for a in data[-1]:
        f=a["f"];k=a["id"];m=[sec.moment(a["chi"],row,f) for row in W[::2]]
        assert m[0]==P([a["d"]])
        moments[k]=[coeff(v) for v in m]
        if a["name"]=="trivial":continue
        m10=m[:6];ds=prior_predictor.minor_polys(m10,f)
        local=[{"sector":f'{k}.{rt.ordinal}',"dimension":a["d"],"label":a["name"],"P":None,"W":None}
               for rt in a["roots"]]
        for b in BUDGETS[:-1]:
            if all(r["P"] and r["W"] for r in local):break
            mm=m[:b//2+1]
            old=base_proofs(mm,f)
            witness=None
            for rt,r in zip(a["roots"],local):
                if r["P"] and r["W"]:continue
                val=decide_base(old,rt)
                if val:
                    val={**val,"budget":b}
                    for method in ("P","W"):
                        if r[method] is None:r[method]=val
                        else:assert r[method]["verdict"]==val["verdict"]
                if not r["W"]:
                    if witness is None:witness=moment_witness(mm,f)
                    w=decide_witness(witness,f,rt)
                    if w:r["W"]={**w,"budget":b}
        for rt,r in zip(a["roots"],local):
            features[r["sector"]]=prior_predictor.features(m10,f,rt,ds)
            rows.append(r)
    return {"name":name,"rows":rows,"features":features,"moments":moments,"walk":receipt}


def early():
    assert not FREEZE.exists(), "early ledger already frozen"
    assert sha(sec.SOURCE)==sec.PIN
    assert (sec.ENGINE/"src/walks.rs").read_bytes().startswith(sec.SOURCE.read_bytes())
    synthetic()
    data=sec.class_data(5,29)
    selected=choose_graphs(data)
    old=import_file("prior_predictor",MIXED/"predict.py")
    thresholds=load(MIXED/"receipts/PREDICTION.json")["thresholds"]
    inputs=[("lps-5-29",selected["baseline"]),("whole-conjugation",selected["control"]["generators"])]
    inputs+=[(r["name"],r["generators"]) for r in selected["selected"] if r["connected"]]
    cases=[]
    for name,S in inputs:
        c=early_case(data,sorted(map(tuple,S)),name,old)
        cases.append(c)
        print(name,"P/W moment decisions by 20",
              [sum(r[k] is not None and r[k]["budget"]<=20 for r in c["rows"]) for k in ("P","W")],flush=True)
    for k in ("rows","features","moments"):assert cases[0][k]==cases[1][k]
    for a in selected["selected"]:
        if a["connected"]:
            rows=next(c for c in cases if c["name"]==a["name"])
            for row in rows["rows"]:
                x=rows["features"][row["sector"]];y=cases[0]["features"][row["sector"]]
                den=20*Q-y["a"]
                shifts={"A":None if den<=0 else Fraction(x["a"]-y["a"],den),
                        "B":x["B"],"C":x["C"],"E":x["E"]}
                row["old_fitted"]={k:None if v is None else v>=Fraction(thresholds[k]) for k,v in shifts.items()}
                row["dedup"]=a["name"]==a["representative"]
    record={"register":REG,"selection_sha256":sha(OUT/"selection.json"),
            "class_table_sha256":sha(OUT/"class-table-29.json"),
            "source_hashes":{str(p.relative_to(ROOT)).replace("\\","/"):sha(p) for p in
                             [ROOT/"sequential.py",ROOT/"sector_core.py",sec.ENGINE/"src/main.rs",
                              sec.ENGINE/"src/class_extension.rs",sec.ENGINE/"src/walks_original.rs"]},
            "prior_cutoffs":thresholds,"inputs":inputs,"cases":cases,
            "selected":[{k:v for k,v in a.items() if k!="generators"} for a in selected["selected"]]}
    save(FREEZE,serial(record))
    print("FROZEN early ledger",sha(FREEZE),"cases",len(cases),flush=True)


if __name__=="__main__":
    assert sys.argv[1:]==["early"]
    early()
