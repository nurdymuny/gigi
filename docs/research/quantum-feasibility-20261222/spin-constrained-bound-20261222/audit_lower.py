"""Reconstruct lower-bound proofs without optimizer or primary PSD checker."""
from fractions import Fraction as F
from itertools import combinations
import math

import numpy as np
import sympy as sp


def ldl_minors(matrix):
    a=[[F(int(x)) for x in r] for r in matrix]
    det=F(1);out=[]
    for k in range(len(a)):
        p=a[k][k];assert p>0
        det*=p;assert det.denominator==1
        out.append(str(det.numerator))
        for i in range(k+1,len(a)):
            f=a[i][k]/p
            for j in range(i,len(a)):
                a[i][j]-=f*a[k][j]
                a[j][i]=a[i][j]
    return out


def swap_local(vertices,coeff):
    n=len(vertices);loc={v:i for i,v in enumerate(vertices)}
    st=[b for b in range(1<<n) if b.bit_count()==n//2];ix={b:i for i,b in enumerate(st)}
    a=[[0]*len(st) for _ in st]
    for j,b in enumerate(st):
        for p,q,w in coeff:
            i=loc[p];k=loc[q]
            dest=b^((1<<i)|(1<<k)) if ((b>>i)^(b>>k))&1 else b
            a[ix[dest]][j]+=2*w;a[j][j]-=w
    return a


def verify_local(record):
    a=swap_local(record["vertices"],record["coefficients"])
    assert record["dimension"]==len(a)
    P=[[record["lower_den"]*v-(record["lower_num"] if i==j else 0) for j,v in enumerate(r)] for i,r in enumerate(a)]
    assert ldl_minors(P)==record["leading_minors"]
    return F(record["lower_num"],record["lower_den"])


def all_cuts(row):
    n=row["n"];w={(a,b):j for a,b,j in row["edges"]}
    cuts=iter(row["local_cuts"]);count=0
    for width in (4,6):
        windows=[tuple(sorted((i+j)%n for j in range(width))) for i in range(n)]
        for vertices in windows:
            for kappa in (-1,0,1):
                rec=next(cuts)
                want=[[a,b,2*w.get((a,b),0)+kappa] for a,b in combinations(vertices,2) if 2*w.get((a,b),0)+kappa]
                assert rec["vertices"]==list(vertices) and rec["coefficients"]==want
                assert (rec["width"],rec["kappa"])==(width,kappa)
                verify_local(rec);count+=1
        A=next(a for a in row["anderson"] if a["width"]==width)
        split={e:sum(set(e)<=set(v) for v in windows) for e in w}
        assert A["scale"]==math.lcm(*split.values()) and len(A["windows"])==len(windows)
        total=F(0)
        for vertices,record in zip(windows,A["windows"]):
            want=[[a,b,j*A["scale"]//split[a,b]] for (a,b),j in w.items() if a in vertices and b in vertices]
            assert record["vertices"]==list(vertices) and record["coefficients"]==want
            total+=verify_local(record)/A["scale"];count+=1
        assert total==F(A["lower"])
    assert next(cuts,None) is None
    return count


def dual_ineq(n,cuts):
    inequalities=[]
    for a,b in combinations(range(n),2):
        inequalities.extend(( ([(a,b,1)],F(-3)), ([(a,b,-1)],F(-1)) ))
    for a,b,c in combinations(range(n),3):
        inequalities.append(([(a,b,1),(b,c,1),(a,c,1)],F(-3)))
    for r in cuts:inequalities.append((r["coefficients"],F(r["lower_num"],r["lower_den"])))
    return inequalities


def verify_dual(case,record,cuts,spin):
    if record["status"]!="certified":
        assert record["status"]=="refused" and record["lower"] is None
        return None
    n=case["n"];D=record["denominator"];assert D==1<<24
    y=record["dual_y"];eta=record["dual_eta"];lam=record["dual_lambda"]
    mode="global" if spin is None else "singlet" if spin==0 else "positive"
    assert record["mode"]==mode and record["s"]==spin
    assert len(y)==n and (mode=="positive" or eta==0) and all(x>=0 for x in lam)
    ineq=dual_ineq(n,cuts);assert len(ineq)==len(lam)
    K=[[F(-eta,D) for _ in range(n)] for _ in range(n)]
    for i,v in enumerate(y):K[i][i]-=F(v,D)
    for a,b,j in case["edges"]:K[a][b]+=F(j,2);K[b][a]+=F(j,2)
    value=F(3*sum(y)+(0 if spin is None else 4*spin*(spin+1))*eta,D)
    for (coeff,beta),v in zip(ineq,lam):
        mult=F(v,D);value+=mult*beta
        for a,b,q in coeff:K[a][b]-=mult*F(q,2);K[b][a]-=mult*F(q,2)
    assert value==F(record["lower"])
    K=[[x*2*D for x in r] for r in K]
    assert all(x.denominator==1 for r in K for x in r)
    if mode=="singlet":
        K=[[K[i][j]-K[i][-1]-K[-1][j]+K[-1][-1] for j in range(n-1)] for i in range(n-1)]
    assert ldl_minors(K)==record["leading_minors"]
    assert F(record["repair_energy_loss"])==F(3*n*record["repair_delta"],D)
    return value


def verify_magnon(case,r):
    n=case["n"];L=sp.zeros(n)
    W=sum(j for a,b,j in case["edges"])
    for a,b,j in case["edges"]:
        L[a,a]+=j;L[b,b]+=j;L[a,b]-=j;L[b,a]-=j
    assert L.tolist()==r["L"] and W==r["W"]
    p=L.charpoly().as_poly()
    assert [str(x) for x in p.all_coeffs()]==r["polynomial"]
    q=p.exquo(sp.Poly(p.gen,p.gen,domain=sp.ZZ))
    assert [str(x) for x in q.all_coeffs()]==r["restricted"]
    factors=q.sqf_list()[1];total=0;last=None
    for interval in r["intervals"]:
        lo=sp.Rational(interval["lo"]);hi=sp.Rational(interval["hi"])
        assert lo<=hi and hi-lo<=sp.Rational(1,1<<24)
        if last is not None:assert last<=lo
        count=0
        for factor,m in factors:
            root=(1 if factor.eval(lo)==0 else 0) if lo==hi else int(factor.count_roots(lo,hi))
            count+=root*m
        assert count==interval["multiplicity"];total+=count;last=hi
    assert total==n-1
    # Remove possible root exactly at the upper endpoint only for the strict-above test.
    f=q.sqf_part();hi=sp.Rational(r["root_hi"])
    if f.eval(hi)==0:f=f.exquo(sp.Poly(q.gen-hi,q.gen))
    assert f.count_roots(hi,sp.oo)==0
    assert r["root_lo"]==r["intervals"][-1]["lo"] and r["root_hi"]==r["intervals"][-1]["hi"]
    assert F(r["lower"])==W-2*F(r["root_hi"]) and F(r["upper"])==W-2*F(r["root_lo"])
    return n-1
