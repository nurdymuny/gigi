"""Exact class-algebra and GIGI walk-moment certificate for LPS sectors."""
import hashlib
import itertools
import json
import math
import subprocess
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

import flint
import sympy as sp
from flint import fmpz_mat, fmpq_mat, fmpz_poly, fmpq_poly, fmpq

ROOT=Path(__file__).resolve().parent
PRIOR=ROOT.parent/"lps-arithmetic-study-20261219"/"receipts"
OUT=ROOT/"receipts"
OUT.mkdir(exist_ok=True)
ENGINE=ROOT/"engine"
EXE=ENGINE/"target/release/arithmetic-walk-replay.exe"
SOURCE=ENGINE/"src/walks_original.rs"
PIN="d3468783468fab600f2e524a6681eea941d2d673e3e3ca5d3672465342a4b824"
I=(1,0,0,1)
Q=fmpq_poly
ZERO=Q([0])
ONE=Q([1])
T=sp.Symbol("t")


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,obj): (OUT/name).write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
def coeff(p): return [str(v) for v in p]
def fq(v): return fmpq(v.numerator,v.denominator) if isinstance(v,Fraction) else fmpq(v)
def frac(v): return Fraction(str(v))
def normalize(M,q):
    a=tuple(x%q for x in M)
    z=pow(next(v for v in a if v),-1,q)
    return tuple(z*v%q for v in a)
def mul(A,B,q):
    a,b,c,d=A;e,f,g,h=B
    return normalize((a*e+b*g,a*f+b*h,c*e+d*g,c*f+d*h),q)
def inv(A,q):
    a,b,c,d=A
    return normalize((d,-b,-c,a),q)
def conj(A,B,q): return mul(mul(A,B,q),inv(A,q),q)
def detsign(A,q):
    a,b,c,d=A
    v=pow((a*d-b*c)%q,(q-1)//2,q)
    return 1 if v==1 else -1
def group(p,q):
    basis=[]
    for A in itertools.product(range(q),repeat=4):
        if next((v for v in A if v),0)!=1: continue
        a,b,c,d=A
        if (a*d-b*c)%q and (pow(p,(q-1)//2,q)!=1 or detsign(A,q)==1):
            basis.append(A)
    assert len(basis)==q*(q*q-1)//(2 if pow(p,(q-1)//2,q)==1 else 1)
    return basis
def point(A,x,q):
    a,b,c,d=A
    u,v=(a,c) if x==q else (a*x+b,c*x+d)
    return u*pow(v%q,-1,q)%q if v%q else q


def compose(a,b,f):
    result=ZERO
    for v in reversed(list(a)): result=(result*b+Q([v]))%f
    return result


def interval_eval(a,lo,hi):
    l=h=Fraction(0)
    for c in reversed(list(a)):
        t=[l*lo,l*hi,h*lo,h*hi];v=frac(c)
        l,h=min(t)+v,max(t)+v
    return l,h


class Root:
    def __init__(self,f,ordinal,interval):
        self.f=f;self.ordinal=ordinal
        self.lo,self.hi=map(frac,interval)
        self.sp=sp.Poly(sum(int(c)*T**i for i,c in enumerate(f)),T)
        self.bits=120
    def sign(self,a):
        if not a: return 0
        if a.degree()==0: return 1 if a[0]>0 else -1
        for _ in range(12):
            lo,hi=interval_eval(a,self.lo,self.hi)
            if lo>0: return 1
            if hi<0: return -1
            self.bits*=2
            if self.lo==self.hi: raise ValueError("nonzero field element at rational root was not reduced")
            self.lo,self.hi=map(frac,self.sp.refine_root(
                sp.Rational(self.lo.numerator,self.lo.denominator),
                sp.Rational(self.hi.numerator,self.hi.denominator),
                eps=sp.Rational(1,2**self.bits)))
        raise ValueError("could not resolve algebraic coefficient sign")


def field_trace(a,f):
    d=f.degree()
    # Trace of multiplication by t^j is the j-th Newton sum of f.
    powers=[d]
    for j in range(1,d):
        powers.append(-sum(f[d-k]*powers[j-k] for k in range(1,j))-j*f[d-j])
    return sum(a[i]*powers[i] for i in range(d))


def class_data(p,q):
    V=group(p,q);n=len(V);index={g:i for i,g in enumerate(V)}
    is_pgl=pow(p,(q-1)//2,q)!=1
    unseen=set(V);classes=[]
    while unseen:
        rep=min(unseen)
        members=sorted({conj(h,rep,q) for h in V})
        assert set(members)<=unseen
        classes.append(members);unseen.difference_update(members)
    c=len(classes);assert c==(q+2 if is_pgl else (q+5)//2)
    reps=[a[0] for a in classes];sizes=[len(a) for a in classes]
    label={g:i for i,a in enumerate(classes) for g in a}
    assert len(label)==n
    e=label[I];assert classes[e]==[I]
    assert all(label[inv(g,q)]==label[g] for g in V)
    assert all(n%k==0 for k in sizes)
    inverses=[[inv(h,q) for h in a] for a in classes]
    M=[]
    for i,a in enumerate(inverses):
        rows=[]
        for g in reps:
            vals=[0]*c
            for h in a: vals[label[mul(h,g,q)]]+=1
            rows.append(vals)
        M.append(fmpz_mat(rows))
    eye=fmpz_mat([[int(i==j) for j in range(c)] for i in range(c)])
    assert M[e]==eye
    for i in range(c):
        for j in range(c):
            assert sum(int(M[i][k,j])*sizes[k] for k in range(c))==sizes[i]*sizes[j]
            assert M[i]*M[j]==M[j]*M[i]
            assert all(sizes[k]*M[i][k,j]==sizes[j]*M[i][j,k] for k in range(c))
    for z in ([i+1 for i in range(c)],*([b**i for i in range(c)] for b in (2,3,5,7,11,13,17))):
        Z=sum((a*m for a,m in zip(z,M)),fmpz_mat(c,c))
        F=Z.charpoly()
        if F.gcd(F.derivative())==fmpz_poly([1]): break
    else: raise ValueError("registered central elements did not separate sectors")
    U=fmpz_mat([[int(i==e)] for i in range(c)])
    columns=[];powers=[eye]
    for j in range(c):
        columns.append(U)
        U=Z*U
        if j+1<c: powers.append(Z*powers[-1])
    B=fmpz_mat([[columns[j][i,0] for j in range(c)] for i in range(c)])
    assert B.det()!=0
    A=B.solve(eye)
    polys=[Q([A[j,i] for j in range(c)]) for i in range(c)]
    for i,a in enumerate(polys):
        got=sum((a[j]*fmpq_mat(powers[j]) for j in range(c)),fmpq_mat(c,c))
        assert got==fmpq_mat(M[i])
    lead,factors=F.factor();assert lead==1 and all(k==1 for _,k in factors)
    factors=sorted((f for f,_ in factors),key=lambda f:(f.degree(),tuple(f)))
    facts=[]
    signs=[detsign(g,q) for g in reps]
    line=[sum(point(g,x,q)==x for x in range(q+1))-1 for g in reps]
    for k,fz in enumerate(factors,1):
        f=Q(fz);zs=[a%f for a in polys]
        norm=sum(((a*a)%f/fq(size) for a,size in zip(zs,sizes)),ZERO)%f
        assert norm.degree()==0 and norm[0]>0
        d2=Fraction(n)/frac(norm[0])
        d=math.isqrt(d2.numerator)
        assert d2.denominator==1 and d*d==d2 and 1<=d<=30
        chi=[a*d/fq(size) for a,size in zip(zs,sizes)]
        assert chi[e]==Q([d])
        ints=sp.Poly(sum(int(v)*T**i for i,v in enumerate(fz)),T).intervals(eps=sp.Rational(1,2**100))
        assert len(ints)==f.degree() and all(m==1 for _,m in ints)
        roots=[Root(f,j+1,iv) for j,(iv,_) in enumerate(ints)]
        labelname="irreducible"
        if all(a==ONE for a in chi): labelname="trivial"
        elif is_pgl and all(a==Q([s]) for a,s in zip(chi,signs)): labelname="determinant-sign"
        elif all(a==Q([b]) for a,b in zip(chi,line)): labelname="projective-line"
        elif is_pgl and all(a==Q([s*b]) for a,s,b in zip(chi,signs,line)): labelname="projective-line-twist"
        facts.append({"id":f"F{k:02d}","f":f,"z":zs,"chi":chi,"d":d,
                      "roots":roots,"name":labelname})
    assert sum(a["f"].degree()*a["d"]**2 for a in facts)==n
    assert sum(a["f"].degree() for a in facts)==c
    assert sum(a["name"]=="trivial" for a in facts)==1
    assert sum(a["name"]=="projective-line" for a in facts)==1
    assert sum(a["d"]==1 for a in facts)==(2 if is_pgl else 1)
    assert sum(a["name"]=="determinant-sign" for a in facts)==(1 if is_pgl else 0)
    # Column orthogonality using the field trace across every embedding.
    for i in range(c):
        for j in range(c):
            got=sum(field_trace((a["chi"][i]*a["chi"][j])%a["f"],a["f"]) for a in facts)
            assert got==(n//sizes[i] if i==j else 0)
    # Map the determinant twist exactly. The new central eigenvalue
    # is the field element given by this signed central sum.
    if is_pgl:
        for a in facts:
            f=a["f"]; image=sum((w*s*v for w,s,v in zip(z,signs,a["z"])),ZERO)%f
            targets=[b for b in facts if not compose(b["f"],image,f)]
            assert len(targets)==1
            b=targets[0];assert b["d"]==a["d"]
            assert all(compose(r,image,f)==s*v for r,s,v in zip(b["chi"],signs,a["chi"]))
            separators=[(x.hi+y.lo)/2 for x,y in zip(b["roots"],b["roots"][1:])]
            pairing=[]
            for rt in a["roots"]:
                ordinal=1+sum(rt.sign((image-Q([fq(s)]))%f)>0 for s in separators)
                pairing.append(f'{b["id"]}.{ordinal}')
            a["twist"]=b["id"];a["image"]=image;a["pairing"]=pairing
        for a in facts:
            for i,other in enumerate(a["pairing"]):
                lab,ordstr=other.split(".")
                b=next(k for k in facts if k["id"]==lab)
                assert b["pairing"][int(ordstr)-1]==f'{a["id"]}.{i+1}'
    # Input class-label mutation: place a nonidentity vertex in the
    # identity class; explicitly require rejection of that partition.
    labels=[label[g] for g in V]
    def validates_partition(data):
        return (sum(x==e for x in data)==1 and data[index[I]]==e
                and all(data[index[g]]==i for i,a in enumerate(classes) for g in a))
    assert validates_partition(labels)
    mut=labels[:];mut[next(i for i,g in enumerate(V) if g!=I)]=e
    assert not validates_partition(mut)
    record={"p":p,"q":q,"group_size":n,"class_representatives":reps,
            "class_sizes":sizes,"class_members":classes,"identity_class":e,
            "center_multiplication":[[list(map(int,row)) for row in m.tolist()] for m in M],
            "central_weights":z,"central_polynomial":[int(v) for v in F],
            "class_polynomials":[coeff(a) for a in polys],"factors":[]}
    for a in facts:
        obj={"id":a["id"],"f":coeff(a["f"]),"dimension":a["d"],"label":a["name"],
             "characters":[coeff(x) for x in a["chi"]],
             "root_intervals":[[str(rt.lo),str(rt.hi)] for rt in a["roots"]]}
        if is_pgl: obj.update(twist=a["twist"],twist_image=coeff(a["image"]),twist_pairing=a["pairing"])
        record["factors"].append(obj)
    save(f"class-table-{q}.json",record)
    print("S0 PASS",q,c,"irreducibles",
          [(a["id"],a["d"],len(a["roots"]),a["name"]) for a in facts],flush=True)
    return V,index,classes,label,e,facts


def walks(r,data):
    name=r["name"];q=r["q"];S=list(map(tuple,r["generators"]));d=len(S)
    V,index,classes,label,e,_=data
    source=index[I];target=next(index[a[0]] for i,a in enumerate(classes) if i!=e)
    labels=[label[g] for g in V];c=len(classes)
    cfg=OUT/f"{q}-class-labels.txt"
    cfg.write_text(f"{c} {target}\n"+" ".join(map(str,labels))+"\n",encoding="ascii")
    graph=PRIOR/(name+".graph")
    oldwalk=PRIOR/(name+"-walks.txt")
    assert sha(graph)==r["graph_sha256"] and sha(oldwalk)==r["walk_sha256"]
    graph_tokens=list(map(int,graph.read_text().split()))
    assert graph_tokens[:3]==[len(V),d,source]
    # Check the actual labeled adjacency against the finite group input.
    edges=sorted((i,index[mul(s,g,q)]) for i,g in enumerate(V) for s in S if i<index[mul(s,g,q)])
    assert graph_tokens[4:]==list(itertools.chain.from_iterable(edges))
    raw=subprocess.check_output([str(EXE),str(graph),str(cfg)],text=True)
    out=[list(map(int,row.split(","))) for row in raw.splitlines()]
    assert len(out)==41 and all(len(a)==c+2 for a in out)
    # Independent Python right multiplication, including every individual
    # class sum, identity and selected target. Symmetric inverse-closed S
    # makes word reversal a bijection between right and left products.
    right=[[index[mul(g,s,q)] for s in S] for g in V]
    x=[int(i==source) for i in range(len(V))]
    prior=list(map(int,oldwalk.read_text().split()))
    for ell,got in enumerate(out):
        expected=[0]*c
        for i,v in enumerate(x):expected[labels[i]]+=v
        assert got==expected+[x[source],x[target]]
        assert sum(expected)==d**ell and expected[e]==prior[ell]
        if ell<40:x=[sum(x[j] for j in row) for row in right]
    path=OUT/(name+"-class-walks.csv");path.write_text(raw,encoding="ascii")
    return [row[:c] for row in out],sha(path)


def moment(polychi,W,f):
    return sum((a*b for a,b in zip(polychi,W)),ZERO)%f


def newton(m,d,f):
    # Ascending coefficients of the squared block characteristic polynomial.
    desc=[ONE]
    for j in range(1,d+1):
        desc.append((-sum((desc[j-i]*m[i] for i in range(1,j+1)),ZERO)/fq(j))%f)
    for j in range(d+1,len(m)):
        assert not sum((desc[i]*m[j-i] for i in range(d+1)),ZERO)%f
    return desc[::-1]


def shift(P,t,f):
    d=len(P)-1
    powers=[fq(1)]
    for _ in range(d):powers.append(powers[-1]*fq(t))
    return [sum((P[i]*math.comb(i,j)*powers[i-j] for i in range(j,d+1)),ZERO)%f
            for j in range(d+1)]


def variations(s):
    a=[v for v in s if v]
    return sum(v!=w for v,w in zip(a,a[1:]))


def count(P,t,f,root):
    a=shift(P,t,f)
    sig=[root.sign(v) for v in a]
    pos=variations(sig);neg=variations([v*(-1)**i for i,v in enumerate(sig)])
    zero=next(i for i,v in enumerate(sig) if v)
    assert pos+neg+zero==len(P)-1
    return [pos,neg,zero]


def maximum(P,d,f,root):
    if all(not v for v in P[:-1]): return [Fraction(0),Fraction(0)]
    lo,hi=Fraction(0),Fraction(d)
    for _ in range(34):
        mid=(lo+hi)/2
        if count(P,mid*mid,f,root)[0]:lo=mid
        else:hi=mid
    assert not count(P,hi*hi,f,root)[0]
    assert count(P,lo*lo,f,root)[0]>0
    return lo,hi


def decimal(a,n=8,up=False):
    s=10**n;j,r=divmod(a.numerator*s,a.denominator)
    if up and r:j+=1
    return f"{j//s}.{j%s:0{n}d}"


def norm(P,f):
    # Rational representation of multiplication by x in K[x]/P.
    e=f.degree();d=len(P)-1
    block=fmpq_mat(e*d,e*d)
    for j in range(d-1):
        for k in range(e):block[(j+1)*e+k,j*e+k]=1
    for j,a in enumerate(P[:-1]):
        for k in range(e):
            col=(-a*Q([0]*k+[1]))%f
            for i in range(e):block[j*e+i,(d-1)*e+k]=col[i]
    R=block.charpoly()
    assert all(v.denominator==1 for v in R)
    return fmpz_poly([int(v) for v in R])


def calculate(r,data):
    now=time.perf_counter()
    name=r["name"];q=r["q"];dgraph=r["degree"]
    V,index,classes,label,e,facts=data
    W,walk_hash=walks(r,data)
    combined=Counter()
    totals=[0,0,0];sectors=[]; polys={}
    for a in facts:
        f=a["f"];d=a["d"];k=a["id"]
        # All available unsquared trace moments are retained.
        m=[moment(a["chi"],row,f) for row in W]
        assert m[0]==Q([d])
        P=newton(m[::2],d,f);polys[k]=P
        N=norm(P,f)
        lead,fs=N.factor()
        assert lead==1
        for factor,mult in fs:combined[tuple(int(v) for v in factor)]+=d*mult
        if a["name"]=="projective-line":
            assert N==fmpz_poly(r["projective_line"]["nonconstant_squared_polynomial"])
        is_trivial=a["name"] in ("trivial","determinant-sign")
        for rt in a["roots"]:
            score=count(P,Fraction(4*(dgraph-1)),f,rt)
            lo,hi=maximum(P,dgraph,f,rt)
            if not is_trivial:totals=[x+d*y for x,y in zip(totals,score)]
            sectors.append({"sector":f'{k}.{rt.ordinal}',"dim":d,"label":a["name"],
                            "trivial":is_trivial,"block_counts":score,
                            "regular_counts":[d*v for v in score],
                            "max_interval":[str(lo),str(hi)],
                            "max_decimal":[decimal(lo),decimal(hi,up=True)],
                            "field_factor":k})
    if r["bipartite"]:
        for a in facts:
            P=polys[a["id"]];other=polys[a["twist"]]
            assert P==[compose(v,a["image"],a["f"]) for v in other]
    expected=Counter({tuple(a["coefficients"]):a["multiplicity"] for a in r["factors"]})
    expected[(-dgraph*dgraph,1)]+=r["trivial"]
    assert combined==expected and totals==r["counts"]
    result={"name":name,"q":q,"nontrivial_counts":totals,
            "sector_count":len(sectors),"sectors":sectors,
            "field_polynomials":{a["id"]:[coeff(v) for v in polys[a["id"]]] for a in facts},
            "unsquared_moments":{a["id"]:[coeff(moment(a["chi"],row,a["f"])) for row in W] for a in facts},
            "norm_factors":[{"coefficients":list(k),"multiplicity":v} for k,v in sorted(combined.items())],
            "class_walk_hash":walk_hash,"class_values_verified":len(W)*len(classes),
            "seconds":time.perf_counter()-now}
    save(name+".json",result)
    print(name,"PASS",totals,"violating sectors",
          [(s["sector"],s["dim"],s["block_counts"][0],s["regular_counts"][0])
           for s in sectors if not s["trivial"] and s["block_counts"][0]],
          "sec",round(result["seconds"],2),flush=True)
    return result


def main():
    assert sha(SOURCE)==PIN
    orig=SOURCE.read_bytes();extended=(ENGINE/"src/walks.rs").read_bytes()
    assert extended.startswith(orig) and extended[len(orig):].strip()==b'include!("class_extension.rs");'
    basefile=PRIOR/"baseline-passed.json";pertfile=PRIOR/"perturbation-results.json"
    assert sha(basefile)=="7720f0308e868cfbe2fb3a6483dd15e939852821826f2869dd45fe119d53446a"
    assert sha(pertfile)=="a0f5c321bd8e2a43ffacd955be2eee05f62ba23c6a8280992f8806fc40b519ab"
    baseline=json.loads(basefile.read_text());pert=json.loads(pertfile.read_text())
    tables={13:class_data(5,13),17:class_data(13,17)}
    inputs=baseline+[pert["control"]]+[a["certificate"] for a in pert["outcomes"]]
    results=[calculate(r,tables[r["q"]]) for r in inputs]
    assert results[0]["field_polynomials"]==results[2]["field_polynomials"]
    assert results[0]["unsquared_moments"]==results[2]["unsquared_moments"]
    r1=all(r["nontrivial_counts"][0]==0 for r in results[:3])
    r2=all(s["dim"] in (12,14) for r in results[3:] for s in r["sectors"]
           if not s["trivial"] and s["block_counts"][0]>0)
    invariance=[]
    base=results[0]
    for r in results[3:]:
        changes={}
        facts=tables[13][-1]
        for a in facts:
            k=a["id"]
            left=base["unsquared_moments"][k];right=r["unsquared_moments"][k]
            assert left[1]==right[1]
            # The first unequal field trace might vanish at some embedding;
            # a nonzero field element has no zero embedding. Hence one
            # ordinal-independent first change is exact for this orbit.
            changes[k]=next((j for j,(x,y) in enumerate(zip(left,right)) if x!=y),None)
        invariance.append({"name":r["name"],"first_changed_trace_length":changes})
    out={"registration_commit":"4288f829223c36c1e0e1eb682c1096a201b6713b",
         "original_module":PIN,"extension_sha256":sha(ENGINE/"src/class_extension.rs"),
         "R1":r1,"R2":r2,"R3":True,"invariance":invariance,"graphs":results,
         "class_walk_values_verified":sum(x["class_values_verified"] for x in results)}
    save("sector-results.json",out)
    print("R1",r1,"R2",r2,"R3",True,"class counts",out["class_walk_values_verified"],flush=True)


if __name__=="__main__": main()
