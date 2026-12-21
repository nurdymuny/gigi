"""Independent rational arithmetic replay of stored certificates; no spectra."""

import hashlib
import itertools
import json
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf8"))


def mat(a):
    return [[F(x) for x in r] for r in a]


def T(a):
    return [list(r) for r in zip(*a)]


def mul(a, b):
    return [[sum(x*y for x,y in zip(r,c)) for c in T(b)] for r in a]


def add(a, b):
    return [[x+y for x,y in zip(r,s)] for r,s in zip(a,b)]


def scale(k, a):
    return [[k*x for x in r] for r in a]


def eye(n):
    return [[F(int(i==j)) for j in range(n)] for i in range(n)]


def solve(a, b):
    n = len(a)
    m = [r[:] + s[:] for r,s in zip(a,b)]
    for k in range(n):
        i = next(i for i in range(k,n) if m[i][k])
        m[i],m[k] = m[k],m[i]
        p = m[k][k]
        m[k] = [v/p for v in m[k]]
        for i in range(n):
            if i != k:
                c = m[i][k]
                m[i] = [u-c*v for u,v in zip(m[i],m[k])]
    return [r[n:] for r in m]


def det(a):
    a=[r[:] for r in a]
    n=len(a); d=F(1)
    for k in range(n):
        i=next((i for i in range(k,n) if a[i][k]),None)
        if i is None:
            return F(0)
        if i != k:
            a[i],a[k]=a[k],a[i];d=-d
        p=a[k][k];d*=p
        for i in range(k+1,n):
            c=a[i][k]/p
            for j in range(k+1,n):
                a[i][j]-=c*a[k][j]
            a[i][k]=F(0)
    return d


def sub(a, ii):
    return [[a[i][j] for j in ii] for i in ii]


def leading(a):
    return [det(sub(a,list(range(i)))) for i in range(1,len(a)+1)]


def sign(x):
    return int(x>0)-int(x<0)


def verify():
    exact=load("exact-j0.json"); numeric=load("numeric.json"); summary=load("summary.json")
    cases=0; entries=0; witnesses=[]; named="t=4,x=-2,y=3,j=0"
    for k,e in exact.items():
        P,Q,H,G,Tm,C,K,D0=map(lambda name: mat(e[name]),("P","Q","H","G","T","C","K","D0"))
        mu=F(e["mu"]); R=add(H,scale(-mu,eye(len(H))))
        assert mul(T(P),Q)==[[F(0)]*len(Q[0]) for _ in range(len(P[0]))]
        assert mul(T(G),P)==[[F(0)]*len(P[0]) for _ in range(len(G[0]))]
        assert Tm==mul(mul(T(P),R),P)
        assert C==mul(mul(T(P),H),Q)
        assert D0==mul(mul(T(Q),R),Q)
        GG=mul(G,T(G))
        assert K==mul(mul(T(Q),GG),Q)
        assert leading(Tm)==list(map(F,e["T_leading_minors"])) and all(x>0 for x in leading(Tm))
        assert all(x>0 for x in leading(K))
        N=mul(T(C),solve(Tm,C))
        for delta,audit in e["tolerances"].items():
            d=F(delta)
            for entry in audit["weights"]+audit["bracket"]:
                a=F(entry["alpha"]); D=add(D0,scale(a,K)); M=add(D,scale(-(1+d)/d,N))
                mins=leading(D); full=leading(add(D,scale(-1,N)))
                assert mins==list(map(F,entry["D_leading_minors"]))
                assert full==list(map(F,entry["full_schur_leading_minors"]))
                dpos=all(x>0 for x in mins); fullpos=all(x>0 for x in full)
                assert dpos==entry["D_positive"] and fullpos==entry["full_shifted_positive"]
                plist=[]
                for n in range(1,len(M)+1):
                    for ii in itertools.combinations(range(len(M)),n):
                        z=det(sub(M,ii)); plist.append([list(ii),str(z),sign(z)])
                assert plist==entry["M_principal_minors"]
                psd=all(row[2]>=0 for row in plist)
                assert psd==entry["M_psd"] and (dpos and psd)==entry["accept"]
                entries+=1
            lo,hi=audit["bracket"]
            assert hi["accept"] and (not lo["accept"] or F(lo["alpha"])==F(hi["alpha"])==0)
            candidate=numeric[k]["thresholds"][delta]
            assert float(F(lo["alpha"]))-1e-8*(1+abs(candidate))<=candidate<=float(F(hi["alpha"]))+1e-8*(1+abs(candidate))
        # Explicit direct rational forcing witness from the existing matrix,
        # independent of the tolerance-matrix certificate. Scan only the saved
        # slice basis columns, not new field backgrounds or spectra.
        if k==named:
            shifted=add(R,GG)
            for i,col in enumerate(T(P)):
                f=[[x] for x in col]; fc=mul(T(P),f)
                q0=mul(T(fc),solve(Tm,fc))[0][0]
                qa=mul(T(f),solve(shifted,f))[0][0]
                excess=qa/q0-1
                if excess>F(1,100):
                    witnesses.append({"case":k,"basis_column":i,"force":[str(c) for c in col],"slice_compliance":str(q0),"penalty_compliance":str(qa),"relative_excess":str(excess),"decimal":float(excess)})
                    break
        cases+=1
    assert len(witnesses)==1
    for i,a in enumerate(("1/4","1","4","16","64","256")):
        assert summary["admissible_counts"][a]==sum(v["weights"][i]["admissible"] for v in numeric.values())
        for d in ("1/100","1/20"):
            assert summary["tolerance_pass_counts"][a][d]==sum(v["weights"][i]["admissible"] and v["weights"][i]["direct_excess"]<=float(F(d)) for v in numeric.values())
    maxima={"direct_vs_schur":max(abs(r["direct_excess"]-r["schur_excess"]) for v in numeric.values() for r in v["weights"] if r["admissible"]),
            "direct_vs_worst_force":max(abs(r["direct_excess"]-r["worst_force_excess"]) for v in numeric.values() for r in v["weights"] if r["admissible"]),
            "relative_solve_residual":max(r["solve_residual"] for v in numeric.values() for r in v["weights"] if r["admissible"])}
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob("*.json") if p.name!="verification.json"}
    return {"cases":cases,"exact_matrix_checks":entries,"direct_rational_force_witness":witnesses[0],"numeric_maxima":maxima,"hashes":hashes}


if __name__=="__main__":
    result=verify()
    with (HERE/"verification.json").open("x",encoding="utf8") as f:
        json.dump(result,f,indent=2); f.write("\n")
    print(json.dumps(result,indent=2))
