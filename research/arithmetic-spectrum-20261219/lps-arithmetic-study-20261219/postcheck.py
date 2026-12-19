"""Post-scoring validation of saved certificates; no new graph selection."""
import hashlib
import json
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path

from study import group, conj

ROOT=Path(__file__).resolve().parent
ART=ROOT/"receipts"


def poly_mul(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            c[i+j]+=x*y
    return c


def factor_moments(a,kmax):
    """Newton sums of the roots of one monic factor, not the resolvent."""
    d=len(a)-1
    assert a[-1]==1
    u=[d]
    for k in range(1,kmax+1):
        value=-sum(a[d-i]*u[k-i] for i in range(1,min(k-1,d)+1))
        if k<=d:
            value-=k*a[d-k]
        u.append(value)
    return u


def signvariations(a):
    a=[v for v in a if v]
    return sum((x<0)!=(y<0) for x,y in zip(a,a[1:]))


def shifted_counts(a,t):
    """Integer coefficients of b^r f((x+a0)/b), t=a0/b."""
    r=len(a)-1
    A,B=t.numerator,t.denominator
    shifted=[sum(a[i]*comb(i,j)*A**(i-j)*B**(r-i)
                 for i in range(j,r+1)) for j in range(r+1)]
    z=next(i for i,v in enumerate(shifted) if v)
    pos=signvariations(shifted)
    neg=signvariations([v*(-1)**i for i,v in enumerate(shifted)])
    assert pos+neg+z==r
    return [pos,neg,z]


def decimal_bound(x,places,upper=False):
    scale=10**places
    n,rem=divmod(x.numerator*scale,x.denominator)
    if upper and rem:n+=1
    return f"{n//scale}.{n%scale:0{places}d}"


def check(r):
    name=r["name"]; n=r["vertices"];d=r["degree"];t=r["trivial"]
    path=ART/(name+"-walks.txt")
    assert hashlib.sha256(path.read_bytes()).hexdigest()==r["walk_sha256"]
    graphfile=ART/(name+".graph")
    assert hashlib.sha256(graphfile.read_bytes()).hexdigest()==r["graph_sha256"]
    W=list(map(int,path.read_text().split()))
    moments=[n*W[2*j]-t*d**(2*j) for j in range(len(W)//2+1)]
    R=[0]*len(moments);P=[1];counts=[0,0,0]
    for f in r["factors"]:
        a=f["coefficients"];m=f["multiplicity"]
        u=factor_moments(a,len(moments)-1)
        R=[x+m*y for x,y in zip(R,u)]
        P=poly_mul(P,a)
        T=shifted_counts(a,Fraction(4*(d-1)))
        assert T==f["counts"]
        counts=[x+m*y for x,y in zip(counts,T)]
    assert R==moments and P==r["polynomial"] and counts==r["counts"]
    # Fix 44 rational bisections in magnitude (not squared magnitude).
    lo,hi=Fraction(0),Fraction(d)
    for _ in range(44):
        mid=(lo+hi)/2
        if any(shifted_counts(f["coefficients"],mid*mid)[0] for f in r["factors"]):
            lo=mid
        else:
            hi=mid
    assert hi-lo==Fraction(d,2**44)
    assert any(shifted_counts(f["coefficients"],lo*lo)[0] for f in r["factors"])
    assert not any(shifted_counts(f["coefficients"],hi*hi)[0] for f in r["factors"])
    return {"name":name,"verified_moments":len(moments),
            "exact_max_magnitude_interval":[str(lo),str(hi)],
            "outward_decimal":[decimal_bound(lo,9),decimal_bound(hi,9,True)]}


def canon(S,V,q):
    return min(tuple(sorted(conj(h,tuple(s),q) for s in S)) for h in V)


def main():
    # Exact constructed control: one squared root each below/on/above
    # threshold with different multiplicities, and a zero eigenvalue.
    assert shifted_counts([0,-168,101,-18,1],Fraction(7))==[1,2,1]
    assert factor_moments([0,28,-11,1],3)==[3,11,65,407]
    b=json.loads((ART/"baseline-passed.json").read_text())
    a=json.loads((ART/"perturbation-results.json").read_text())
    rs=b+[a["control"]]+[o["certificate"] for o in a["outcomes"]]
    verified=[check(r) for r in rs]
    for v in verified: print(v["name"],v["outward_decimal"],flush=True)
    selected=[o["certificate"] for o in a["outcomes"]]
    V=group(5,13)
    signatures={r["name"]:canon(r["generators"],V,13) for r in selected}
    conjugate_pairs=[];isospectral_pairs=[]
    for u,v in combinations(selected,2):
        pair=[u["name"],v["name"]]
        if signatures[pair[0]]==signatures[pair[1]]:
            conjugate_pairs.append(pair)
        if u["factors"]==v["factors"]:
            isospectral_pairs.append(pair)
    assert all(pair in isospectral_pairs for pair in conjugate_pairs)
    basew=list(map(int,(ART/"lps-5-13-walks.txt").read_text().split()))
    first_differences={}
    for r in selected:
        w=list(map(int,(ART/(r["name"]+"-walks.txt")).read_text().split()))
        j=next((i for i,(a,b) in enumerate(zip(basew,w)) if a!=b),None)
        first_differences[r["name"]]=None if j is None else [j,basew[j],w[j]]
    out={"validation":verified,"conjugate_pairs":conjugate_pairs,
         "isospectral_squared_pairs":isospectral_pairs,
         "first_differences_from_baseline":[first_differences]}
    (ART/"postcheck.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
    print("Conjugate pairs",conjugate_pairs,"same squared spectrum",isospectral_pairs)
    print("First walk-count differences:",first_differences)


if __name__=="__main__":
    main()
