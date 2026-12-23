"""Classical exact-integer Krylov upper certificates in highest weight."""
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from time import perf_counter
import math

import numpy as np
import scipy.linalg as la
from scipy.sparse import csr_matrix

RUNGS=(1,2,4,6)


def matching_solver(n,edges):
    weights={(a,b):j for a,b,j in edges}
    @lru_cache(None)
    def solve(mask,r):
        if r==0:return 0,()
        if mask.bit_count()<2*r:return None
        i=(mask&-mask).bit_length()-1;rest=mask^(1<<i)
        options=[]
        if rest.bit_count()>=2*r:options.append(solve(rest,r))
        tail=rest
        while tail:
            bit=tail&-tail;j=bit.bit_length()-1;tail-=bit
            sub=solve(rest^bit,r-1)
            if sub is not None:options.append((sub[0]+weights.get((i,j),0),((i,j),)+sub[1]))
        return min(options,key=lambda x:(-x[0],x[1]))
    return solve


def seed_formula(n,edges,pairs):
    pairset=set(pairs);paired={x for p in pairs for x in p}
    return sum(-3*j if (a,b) in pairset else j if a not in paired and b not in paired else 0 for a,b,j in edges)


def states(n,p):
    return np.array([b for b in range(1<<n) if b.bit_count()==p],dtype=np.int64)


def h_sparse(case,st):
    n=case["n"];ix=np.full(1<<n,-1,dtype=np.int64);ix[st]=np.arange(len(st))
    row=[];col=[];val=[];diag=np.zeros(len(st),dtype=np.int64)
    for a,b,j in case["edges"]:
        diff=((st>>a)^(st>>b))&1
        diag+=j*(1-2*diff)
        z=np.flatnonzero(diff)
        row.append(z);col.append(ix[st[z]^(1<<a)^(1<<b)]);val.append(np.full(len(z),2*j,dtype=np.int64))
    row.append(np.arange(len(st)));col.append(np.arange(len(st)));val.append(diag)
    h=csr_matrix((np.concatenate(val),(np.concatenate(row),np.concatenate(col))),shape=(len(st),len(st)))
    h.sum_duplicates();h.eliminate_zeros();return h


def seed_vector(n,st,pairs):
    lookup={int(b):i for i,b in enumerate(st)}
    v=np.zeros(len(st),dtype=np.int64)
    for mask in range(1<<len(pairs)):
        b=sum(1<<pair[(mask>>i)&1] for i,pair in enumerate(pairs))
        v[lookup[b]]=(-1)**mask.bit_count()
    # A set bit denotes a down spin here. Total raising clears a down bit.
    up={}
    for i in np.flatnonzero(v):
        b=int(st[i]);x=b
        while x:
            bit=x&-x;x-=bit
            target=b^bit;up[target]=up.get(target,0)+int(v[i])
    assert all(value==0 for value in up.values())
    return v


def exact_dot(a,b):
    return int(a.astype(object)@b.astype(object))


def quad(a,b,m,shift=0):
    return sum(x*y*m[i+j+shift] for i,x in enumerate(a) if x for j,y in enumerate(b) if y)


def ritz(m,r):
    # Gram-Schmidt in the exact polynomial coordinate basis. Positive norms
    # or an exact zero determine rank, not a floating threshold.
    pol=[];norm=[]
    for j in range(r):
        p=[F(int(i==j)) for i in range(r)]
        for a,d in zip(pol,norm):
            z=quad(p,a,m)/d
            p=[x-z*y for x,y in zip(p,a)]
        q=quad(p,p,m)
        assert q>=0
        if q==0:break
        pol.append(p);norm.append(q)
    scales=[math.sqrt(float(x)) for x in norm]
    h=np.array([[float(quad(a,b,m,1))/scales[i]/scales[j] for j,b in enumerate(pol)] for i,a in enumerate(pol)])
    eig,v=la.eigh((h+h.T)/2,subset_by_index=(0,0))
    coeff=[F(float(v[i,0]/scales[i])) for i in range(len(pol))]
    beta=[sum(c*a[i] for c,a in zip(coeff,pol)) for i in range(r)]
    den=quad(beta,beta,m);assert den>0
    u=quad(beta,beta,m,1)/den
    assert abs(float(u)-float(eig[0]))<1e-7
    return dict(upper=str(u),rank=len(pol),numeric=float(eig[0]),polynomial=[str(x) for x in beta],
                norm2=str(den))


def upper_study(case):
    start=perf_counter();n=case["n"];k=n//2
    t=perf_counter();solve=matching_solver(n,case["edges"])
    seeds={}
    for s in range(k-1):
        p=k-s;fixed=tuple((i,i+1) for i in range(0,2*p,2))
        matched=solve((1<<n)-1,p)[1]
        us={"FIXED":seed_formula(n,case["edges"],fixed),"MATCH":seed_formula(n,case["edges"],matched)}
        best=min(us,key=us.get);pairs=fixed if best=="FIXED" else matched
        seeds[s]=dict(fixed=fixed,matched=matched,chosen=best,pairs=pairs,trial=us[best],seed_energies=us)
    seed_seconds=perf_counter()-t
    records={}
    for s,seed in seeds.items():
        begin=perf_counter();p=k-s
        st=states(n,p);h=h_sparse(case,st);v=seed_vector(n,st,seed["pairs"])
        dim=len(st);M=3*sum(abs(j) for _,_,j in case["edges"])
        B=int(np.max(np.asarray(abs(h).sum(axis=1)).ravel()))
        assert B<=M and B**6<=np.iinfo(np.int64).max
        initial=exact_dot(v,v);g=[initial];prev=v;times={};supports=[int(np.count_nonzero(v))]
        t0=perf_counter();prefix={}
        for j in range(1,7):
            # The induced absolute row sum bounds every integer intermediate.
            assert int(np.max(abs(prev)))*B<=np.iinfo(np.int64).max
            w=h@prev;g.append(exact_dot(prev,w));g.append(exact_dot(w,w))
            supports.append(int(np.count_nonzero(w)))
            prev=w
            if j in RUNGS:
                if j==1:assert F(g[1],g[0])==seed["trial"]
                t1=perf_counter();rr=ritz([F(x) for x in g],j);rr["small_solve_seconds"]=perf_counter()-t1
                prefix[str(j)]=rr;times[str(j)]=perf_counter()-t0
        records[str(s)]=dict(**seed,dimension=dim,nonzeros=h.nnz,seed_support=supports[0],supports=supports,
                             rayleigh_moments=[str(x) for x in g],prefix=prefix,prefix_seconds=times,
                             total_seconds=perf_counter()-begin)
    return dict(sectors=records,matching_states=solve.cache_info().currsize,seed_seconds=seed_seconds,
                elapsed=perf_counter()-start)
