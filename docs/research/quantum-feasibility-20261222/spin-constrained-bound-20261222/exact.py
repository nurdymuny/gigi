"""Exact PSD witnesses, local spectral cuts and easy spin brackets."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from time import perf_counter
import math
import sys

import numpy as np
import scipy.linalg as la
import sympy as sp

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
sys.path.insert(0,str(STUDY))
from common import h_bit

LOCAL_D=1<<20


def pd_minors(a):
    """Fraction-free Schur complements give leading principal minors."""
    a=[list(map(int,r)) for r in a]
    n=len(a);previous=1;out=[]
    for k in range(n):
        pivot=a[k][k]
        if pivot<=0:return None
        out.append(pivot)
        for i in range(k+1,n):
            for j in range(i,n):
                value,rem=divmod(pivot*a[i][j]-a[i][k]*a[k][j],previous)
                assert rem==0
                a[i][j]=a[j][i]=value
        previous=pivot
    return out


def local_floor(vertices,coeff):
    w=len(vertices);index={v:i for i,v in enumerate(vertices)}
    edges=[(index[a],index[b],j) for a,b,j in coeff if j]
    st=[x for x in range(1<<w) if x.bit_count()==w//2]
    h=h_bit(w,edges,st)
    numeric=float(la.eigvalsh(h,subset_by_index=(0,0))[0])
    guess=math.floor(numeric*LOCAL_D)-1;step=1
    while True:
        a=LOCAL_D*h.astype(object)-guess*np.eye(len(h),dtype=object)
        minors=pd_minors(a)
        if minors is not None:break
        guess-=step;step*=2
    return dict(vertices=list(vertices),coefficients=[list(x) for x in coeff if x[2]],
                dimension=len(h),lower_num=guess,lower_den=LOCAL_D,
                numerical_floor=numeric,leading_minors=[str(x) for x in minors])


def windows(n,width):
    return [tuple(sorted((i+j)%n for j in range(width))) for i in range(n)]


def local_cuts(case):
    n=case["n"];w={(a,b):j for a,b,j in case["edges"]};cuts=[];anderson=[]
    for width in (4,6):
        group=windows(n,width)
        for v in group:
            for kappa in (-1,0,1):
                coeff=[(a,b,2*w.get((a,b),0)+kappa) for a,b in combinations(v,2)]
                cut=local_floor(v,coeff);cut.update(width=width,kappa=kappa);cuts.append(cut)
        counts={e:sum(set(e)<=set(v) for v in group) for e in w}
        assert min(counts.values())>0
        scale=math.lcm(*counts.values());records=[]
        for v in group:
            coeff=[(a,b,j*(scale//counts[a,b])) for (a,b),j in w.items() if a in v and b in v]
            records.append(local_floor(v,coeff))
        lower=sum(F(r["lower_num"],r["lower_den"]*scale) for r in records)
        anderson.append(dict(width=width,scale=scale,lower=str(lower),windows=records))
    return cuts,anderson


def symfrac(x):
    x=sp.Rational(x);return F(int(x.p),int(x.q))


def one_magnon(case):
    t=perf_counter();n=case["n"];edges=case["edges"]
    W=sum(j for _,_,j in edges)
    L=np.zeros((n,n),dtype=np.int64)
    for a,b,j in edges:
        L[a,a]+=j;L[b,b]+=j;L[a,b]-=j;L[b,a]-=j
    assert np.array_equal(L.sum(axis=1),np.zeros(n,dtype=np.int64))
    assert np.array_equal(h_bit(n,edges,[1<<i for i in range(n)]),W*np.eye(n,dtype=np.int64)-2*L)
    p=sp.Matrix(L.tolist()).charpoly().as_poly()
    poly=p.exquo(sp.Poly(p.gen,p.gen,domain=sp.ZZ))
    intervals=poly.intervals(eps=sp.Rational(1,1<<24))
    assert sum(m for _,m in intervals)==n-1
    lo,hi=map(symfrac,intervals[-1][0])
    assert hi-lo<=F(1,1<<24)
    return dict(W=W,L=L.tolist(),polynomial=[str(x) for x in p.all_coeffs()],
                restricted=[str(x) for x in poly.all_coeffs()],
                intervals=[dict(lo=str(symfrac(a)),hi=str(symfrac(b)),multiplicity=m) for (a,b),m in intervals],
                root_lo=str(lo),root_hi=str(hi),lower=str(W-2*hi),upper=str(W-2*lo),seconds=perf_counter()-t)


def elementary(case):
    return F(sum(-3*j if j>0 else j for _,_,j in case["edges"]))
