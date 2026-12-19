"""Prospective phase: short walks, development fitting and prediction freeze."""
from collections import Counter
from fractions import Fraction
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import subprocess

import sector_core as sec
from flint import fmpq_poly as P, fmpq

ROOT=Path(__file__).resolve().parent
PREV=ROOT.parent/"lps-arithmetic-study-20261219"
SECT=ROOT.parent/"lps-irreducible-sectors-20261219"
OUT=ROOT/"receipts"
OUT.mkdir(exist_ok=True)
SHORT=OUT/"short"
SHORT.mkdir(exist_ok=True)
SCALE=2**20
ZERO=P([0]);ONE=P([1])
METRICS=("A","B","C","E")
REG="79a35b2cd2d779ee80010fe9f8b935ba34c4fc6d"


def load(path):return json.loads(Path(path).read_text())
def save(path,x):Path(path).write_text(json.dumps(x,indent=2)+"\n",encoding="utf-8")
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pol(x):return P([fmpq(v) for v in x])
def coeff(x):return [str(v) for v in x]


def get_full():
    # Only graph construction and candidate selection helpers are called
    # in this script. No full certificate or eigensolver is invoked here.
    spec=importlib.util.spec_from_file_location("previous_lps",PREV/"study.py")
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod


def tuples(x):return sorted(map(tuple,x))


def short_walk(q,data,S,name):
    V,index,classes,label,e,_=data
    n=len(V);d=len(S);source=index[sec.I]
    target=next(index[a[0]] for i,a in enumerate(classes) if i!=e)
    labels=[label[g] for g in V];c=len(classes)
    S=sorted(S)
    assert len(set(S))==d and sec.I not in S and all(sec.inv(s,q) in S for s in S)
    edges=sorted((i,index[sec.mul(s,g,q)]) for i,g in enumerate(V) for s in S if i<index[sec.mul(s,g,q)])
    assert len(edges)*2==n*d
    cfg=SHORT/f"{q}-class-labels.txt"
    cfg.write_text(f"{c} {target}\n"+" ".join(map(str,labels))+"\n",encoding="ascii")
    graph=SHORT/f"{q}-{name}.graph"
    graph.write_text(f"{n} {d} {source} 10\n"+"".join(f"{i} {j}\n" for i,j in edges),encoding="ascii")
    raw=subprocess.check_output([str(sec.EXE),str(graph),str(cfg),"10"],text=True)
    got=[list(map(int,x.split(","))) for x in raw.splitlines()]
    assert len(got)==11 and all(len(r)==c+2 for r in got)
    right=[[index[sec.mul(g,s,q)] for s in S] for g in V]
    x=[int(i==source) for i in range(n)]
    for l,a in enumerate(got):
        cnt=[0]*c
        for i,v in enumerate(x):cnt[labels[i]]+=v
        assert a==cnt+[x[source],x[target]] and sum(cnt)==d**l
        if l<10:x=[sum(x[j] for j in row) for row in right]
    path=SHORT/f"{q}-{name}-class.csv";path.write_text(raw,encoding="ascii")
    return [r[:c] for r in got],{"name":name,"degree":d,"graph_sha256":sha(graph),
                                 "walk_sha256":sha(path),"values":11*c}


def pmul(a,b,f):
    c=[ZERO for _ in range(len(a)+len(b)-1)]
    for i,u in enumerate(a):
        for j,v in enumerate(b):c[i+j]=(c[i+j]+u*v)%f
    return c


def minor_polys(m,f):
    # Seven determinant polynomials in u for u*H0-H1.
    ds=[]
    for n in (1,2,3):
        for ids in itertools.combinations(range(3),n):
            a=[ZERO for _ in range(n+1)]
            for perm in itertools.permutations(range(n)):
                parity=sum(perm[i]>perm[j] for i in range(n) for j in range(i+1,n))
                prod=[ONE]
                for i,j in enumerate(perm):
                    k=ids[i]+ids[j]
                    prod=pmul(prod,[-m[k+1],m[k]],f)
                a=[(x+(-1)**parity*y)%f for x,y in zip(a,prod)]
            ds.append(a)
    return ds


def eval_poly(a,t,f):
    out=ZERO
    for x in a[::-1]:out=(out*fmpq(t.numerator,t.denominator)+x)%f
    return out


def ceiling(test):
    # test(k/SCALE) iff the proposed rational number is >= the value.
    lo,hi=0,36*SCALE
    assert test(Fraction(hi,SCALE))
    while lo<hi:
        mid=(lo+hi)//2
        if test(Fraction(mid,SCALE)):hi=mid
        else:lo=mid+1
    assert test(Fraction(lo,SCALE))
    if lo:assert not test(Fraction(lo-1,SCALE))
    return lo


def features(m,f,root,ds):
    assert all(root.sign(x)>=0 for x in m)
    def psd(t):return all(root.sign(eval_poly(a,t,f))>=0 for a in ds)
    a=ceiling(psd)
    failure=not psd(Fraction(20))
    safe=root.sign((m[5]-P([20**5]))%f)<=0
    assert not(failure and safe)
    def ratio(x,y):
        if not y:
            assert not x
            return Fraction(0)
        assert root.sign(y)>0
        return Fraction(ceiling(lambda t:root.sign((x-y*sec.fq(t))%f)<=0),SCALE)
    return {"a":a,"B":Fraction(a,SCALE),"C":ratio(m[5],m[4]),
            "E":ratio(m[1],m[0]),"selective":"fail" if failure else "safe" if safe else "unresolved"}


def orbits(facts):
    ans={}
    for a in facts:
        if a["name"] in ("trivial","determinant-sign"):continue
        for rt,other in zip(a["roots"],a["pairing"]):
            k=f'{a["id"]}.{rt.ordinal}'
            ans[k]=min(k,other)
    assert set(ans.values())<=set(ans)
    return ans


def compute_case(q,data,S,R,U,name,previous_short=None):
    # Even if R or U does not generate the full group, every group element
    # remains a vertex of the exact regular weighted graph.
    assert set(R).isdisjoint(U) and sorted(R+U)==sorted(S)
    W,hw=short_walk(q,data,S,name+"-full")
    Wr,hr=short_walk(q,data,R,name+"-retained")
    Wu,hu=short_walk(q,data,U,name+"-pair")
    if previous_short is not None:
        old=[list(map(int,r.split(",")))[:len(data[2])] for r in previous_short.read_text().splitlines()[:11]]
        assert W==old
    mix=[[0]*len(W[0])]+[[a-b-c for a,b,c in zip(W[l],Wr[l],Wu[l])] for l in range(1,11)]
    assert all(v>=0 for a in mix for v in a)
    assert all(sum(mix[l])==6**l-4**l-2**l for l in range(1,11))
    fts={};moments={};mixed={}
    for fact in data[-1]:
        f=fact["f"];k=fact["id"];chi=fact["chi"]
        ms=[sec.moment(chi,row,f) for row in W]
        mixmom=[sec.moment(chi,row,f) for row in mix]
        # Including the two-fold overlap of empty pure words only at l=0.
        assert all(ms[l]==(sec.moment(chi,Wr[l],f)+sec.moment(chi,Wu[l],f)+mixmom[l])%f
                   for l in range(1,11))
        moments[k]=[coeff(x) for x in ms]
        mixed[k]=[coeff(x) for x in mixmom]
        if fact["name"] in ("trivial","determinant-sign"):continue
        m=ms[::2];ds=minor_polys(m,f)
        assert m[0]==P([fact["d"]])
        for rt in fact["roots"]:
            sector=f'{k}.{rt.ordinal}'
            feat=features(m,f,rt,ds)
            fts[sector]={**feat,"dim":fact["d"]}
    return {"name":name,"full":W,"pure_R":Wr,"pure_U":Wu,"mixed":mix,
            "moments":moments,"mixed_moments":mixed,"features":fts,
            "hashes":[hw,hr,hu]}


def compare(base,case,facts):
    assert base["pure_R"]==case["pure_R"] and base["pure_U"]==case["pure_U"]
    changes={}
    for a in facts:
        k=a["id"];f=a["f"]
        for l in range(1,11):
            dm=(pol(case["moments"][k][l])-pol(base["moments"][k][l]))%f
            dmx=(pol(case["mixed_moments"][k][l])-pol(base["mixed_moments"][k][l]))%f
            assert dm==dmx
            if l==1:assert not dm
        changes[k]=next((l for l in range(1,11) if case["moments"][k][l]!=base["moments"][k][l]),None)
    return changes


def canonical(V,S,q):
    return min(tuple(sorted(sec.conj(h,s,q) for s in S)) for h in V)


def rows_for(cases,base,facts,V,q,truth=None):
    orb=orbits(facts);seen={};duplicate={};rows=[]
    for item,case in sorted(cases,key=lambda x:x[0]["name"]):
        name=item["name"]
        key=canonical(V,tuples(item["generators"]),q)
        if key in seen:duplicate[name]=seen[key]
        else:seen[key]=name;duplicate[name]=name
        for s in sorted(orb):
            a=case["features"][s];b=base["features"][s]
            den=20*SCALE-b["a"]
            score=None if den<=0 else Fraction(a["a"]-b["a"],den)
            obs={"name":name,"sector":s,"orbit":orb[s],"dedup":duplicate[name]==name and s==orb[s],
                 "dimension":a["dim"],"A":score,"B":a["B"],"C":a["C"],"E":a["E"],
                 "a":a["a"],"a_baseline":b["a"],"selective":a["selective"]}
            if truth is not None:obs["truth"]=truth[name,s]
            rows.append(obs)
    by={(r["name"],r["sector"]):r for r in rows}
    for r in rows:
        other=by[r["name"],r["orbit"]]
        assert all(r[k]==other[k] for k in (*METRICS,"selective"))
        if truth is not None:assert r["truth"]==other["truth"]
        same=by[duplicate[r["name"]],r["sector"]]
        assert all(r[k]==same[k] for k in (*METRICS,"selective"))
        if truth is not None:assert r["truth"]==same["truth"]
    return rows,duplicate


def confusion(ys,ps):
    assert len(ys)==len(ps)
    tp=sum(y and p for y,p in zip(ys,ps));fp=sum(not y and p for y,p in zip(ys,ps))
    tn=sum(not y and not p for y,p in zip(ys,ps));fn=sum(y and not p for y,p in zip(ys,ps))
    b=(Fraction(tp,tp+fn)+Fraction(tn,tn+fp))/2 if (tp+fn and tn+fp) else None
    return {"TP":tp,"FP":fp,"TN":tn,"FN":fn,"balanced":b}


def fit(rows):
    thresholds={};scores={}
    for k in METRICS:
        data=[r for r in rows if r["dedup"] and r[k] is not None]
        values=sorted({a[k] for a in data})
        ys=[a["truth"] for a in data]
        assert any(ys) and not all(ys)
        candidates=values+[values[-1]+1]
        options=[(confusion(ys,[r[k]>=v for r in data]),v) for v in candidates]
        best,t=max(options,key=lambda a:(a[0]["balanced"],a[1]))
        thresholds[k]=t;scores[k]=best
    return thresholds,scores


def serial(o):
    if isinstance(o,Fraction):return str(o)
    if isinstance(o,dict):return {k:serial(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)):return [serial(v) for v in o]
    return o


def main():
    assert sha(sec.SOURCE)==sec.PIN
    assert (sec.ENGINE/"src/walks.rs").read_bytes().startswith(sec.SOURCE.read_bytes())
    assert not (OUT/"PREDICTION.json").exists(), "prediction already frozen"
    full=get_full()
    # DEVELOPMENT: no held-out group spectra or walks read before fitting.
    q=13;data=sec.class_data(5,q);V=data[0]
    oldtable=load(SECT/"receipts/class-table-13.json")
    newtable=load(OUT/"class-table-13.json")
    for k in ("class_representatives","class_sizes","central_weights","central_polynomial","class_polynomials"):
        assert oldtable[k]==newtable[k]
    prior=load(PREV/"receipts/perturbations-pinned.json")
    oldresult=load(SECT/"receipts/sector-results.json")
    truths={(g["name"],s["sector"]):s["block_counts"][0]>0
            for g in oldresult["graphs"] if g["q"]==13 for s in g["sectors"] if not s["trivial"]}
    S=full.lps(5,q)[1];R=tuples(prior["retained"]);U=tuples(prior["removed"])
    base=compute_case(q,data,S,R,U,"lps-5-13",SECT/"receipts/lps-5-13-class-walks.csv")
    dev=[]
    for item in prior["selected"]:
        v=compute_case(q,data,tuples(item["generators"]),R,tuples(item["pair"]),item["name"],
                       SECT/("receipts/"+item["name"]+"-class-walks.csv"))
        v["changes"]=compare(base,v,data[-1]);dev.append((item,v))
    devrows,devdups=rows_for(dev,base,data[-1],V,13,truths)
    thresholds,devscores=fit(devrows)
    print("development",sum(r["dedup"] for r in devrows),serial(thresholds),serial(devscores),flush=True)
    save(OUT/"development.json",serial({"rows":devrows,"duplicates":devdups,"thresholds":thresholds,
                                         "scores":devscores,"baseline":base,"cases":[v for _,v in dev]}))
    # HOLDOUT phase: short data only, using pre-fit thresholds.
    q=17;data=sec.class_data(5,q);V=data[0];S=full.lps(5,q)[1]
    selection=OUT/"selection";selection.mkdir(exist_ok=True);full.ART=selection
    selected,conjS=full.perturbations(5,q,V,S)
    chosen=load(selection/"perturbations-pinned.json")
    R=tuples(chosen["retained"]);U=tuples(chosen["removed"])
    basehold=compute_case(q,data,S,R,U,"lps-5-17")
    h=tuple(chosen["conjugation"]["h"])
    Rc=sorted(sec.conj(h,s,q) for s in R);Uc=sorted(sec.conj(h,s,q) for s in U)
    control=compute_case(q,data,conjS,Rc,Uc,"whole-conjugation")
    for k in ("full","pure_R","pure_U","mixed","moments","mixed_moments","features"):
        assert control[k]==basehold[k]
    hold=[]
    for item in selected:
        v=compute_case(q,data,tuples(item["generators"]),R,tuples(item["pair"]),item["name"])
        v["changes"]=compare(basehold,v,data[-1]);hold.append((item,v))
    rows,dups=rows_for(hold,basehold,data[-1],V,17)
    for r in rows:
        r["predictions"]={k:None if r[k] is None else r[k]>=thresholds[k] for k in METRICS}
        r["predictions"]["always-safe"]=False
    data_out={"baseline":basehold,"control":control,"cases":[v for _,v in hold]}
    save(OUT/"holdout-short.json",serial(data_out))
    # The prospective file has no full-graph or sector ground truth.
    records={"registration":REG,"thresholds":serial(thresholds),"development_scores":serial(devscores),
             "development_duplicate_map":devdups,"heldout_duplicate_map":dups,
             "holdout_graph":{"p":5,"q":17,"vertices":len(V),"degree":6,"generators":S},
             "conjugation_control":chosen["conjugation"],"selected":selected,
             "rows":serial(rows),"development_sha256":sha(OUT/"development.json"),
             "holdout_short_sha256":sha(OUT/"holdout-short.json"),
             "selection_sha256":sha(selection/"perturbations-pinned.json"),
             "class_table_sha256":sha(OUT/"class-table-17.json"),
             "source_hashes":{str(x.relative_to(ROOT)).replace("\\","/"):sha(x) for x in
                              [ROOT/"predict.py",ROOT/"sector_core.py",sec.ENGINE/"src/main.rs",
                               sec.ENGINE/"src/class_extension.rs",sec.ENGINE/"src/walks_original.rs"]},
             "prior_full_source_sha256":sha(PREV/"study.py"),
             "prior_sector_source_sha256":sha(SECT/"sector_study.py")}
    save(OUT/"PREDICTION.json",records)
    count=sum(r["dedup"] for r in rows)
    print("FROZEN",len(selected),"raw cases",count,"deduplicated orbit units",
          {k:sum(r["predictions"][k] is True for r in rows if r["dedup"]) for k in (*METRICS,"always-safe")},
          Counter(r["selective"] for r in rows if r["dedup"]),sha(OUT/"PREDICTION.json"),flush=True)


if __name__=="__main__":main()
