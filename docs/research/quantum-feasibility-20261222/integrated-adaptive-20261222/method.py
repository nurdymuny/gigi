"""Matched sparse trial construction and native-backed prefix simulation."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from time import perf_counter
import importlib.util
import math
import sys

import numpy as np
import scipy.linalg as la
from scipy.sparse import csr_matrix

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
ACQ=STUDY/"exact-spin-moments-20261222"
sys.path.insert(0,str(STUDY))
import common as CM
spec=importlib.util.spec_from_file_location("acquisition_reference",ACQ/"run.py")
PREV=importlib.util.module_from_spec(spec);spec.loader.exec_module(PREV)


def matching_solver(n,edges):
    weights={(a,b):j for a,b,j in edges}
    @lru_cache(None)
    def solve(mask,r):
        if not r:return 0,()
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


def singlet_vector(n,states,pairs):
    remaining=sorted(set(range(n))-{i for p in pairs for i in p})
    lookup={b:i for i,b in enumerate(states)}
    v=np.zeros(len(states),dtype=np.int64)
    for mask in range(1<<len(pairs)):
        b=sum(1<<pair[(mask>>i)&1] for i,pair in enumerate(pairs))
        for subset in combinations(remaining,len(remaining)//2):
            v[lookup[b|sum(1<<j for j in subset)]]=(-1)**mask.bit_count()
    return v


def spin_c(n,states):
    up={b:i for i,b in enumerate(b for b in range(1<<n) if b.bit_count()==n//2+1)}
    row=[];col=[]
    for j,b in enumerate(states):
        for i in range(n):
            if not (b>>i)&1:row.append(up[b|(1<<i)]);col.append(j)
    R=csr_matrix((np.ones(len(row),dtype=np.int64),(row,col)),shape=(len(up),len(states)))
    return (R.T@R).tocsr()


def max_row(a):return int(np.max(np.asarray(abs(a).sum(axis=1)).ravel()))


def seed_project(c,n,s,v):
    cmax=max_row(c)
    for j in range(n//2+1):
        if j==s:continue
        assert int(np.max(abs(v)))*(cmax+j*(j+1))<=np.iinfo(np.int64).max
        v=c@v-j*(j+1)*v
    return v


def seed_energy(h,v):
    assert int(np.max(abs(v)))*max_row(h)<=np.iinfo(np.int64).max
    w=h@v
    return F(sum(int(x)*int(y) for x,y in zip(v,w)),sum(int(x)**2 for x in v))


class Setup:
    def __init__(self,case):
        n=case["n"];edges=case["edges"]
        self.n=n;self.states=[b for b in range(1<<n) if b.bit_count()==n//2]
        self.h=PREV.sparse_h(case);self.c=spin_c(n,self.states)
        self.M=3*sum(abs(j) for _,_,j in edges)
        solve=matching_solver(n,edges);full=(1<<n)-1
        cat=np.zeros(len(self.states),dtype=np.int64);cat[int(np.argmin(self.h.diagonal()))]=1
        fixed=tuple((a,a+1) for a in range(0,n,2))
        self.vectors={};self.rows={};self.trials={}
        for s in range(n//2+1):
            p=n//2-s;score,match=solve(full,p)
            candidates={"FIXED":singlet_vector(n,self.states,fixed[:p]),
                        "MATCH":singlet_vector(n,self.states,match),
                        "PROJECTED_CAT":seed_project(self.c,n,s,cat)}
            us={}
            for key,v in candidates.items():
                if not np.any(v):continue
                assert int(np.max(abs(v)))*max_row(self.c)<=np.iinfo(np.int64).max
                assert np.array_equal(self.c@v,s*(s+1)*v)
                us[key]=seed_energy(self.h,v)
            name=min(us,key=us.get);v=candidates[name];u=us[name]
            self.vectors[s]=v;self.trials[s]=u
            self.rows[str(s)]=dict(chosen=name,trial=str(u),quotients={k:str(x) for k,x in us.items()},
                                   support=int(np.count_nonzero(v)),match=match,match_score=score,fixed=fixed[:p])
        assert self.trials[n//2]==sum(j for _,_,j in edges)
        self.match_states=solve.cache_info().currsize


def dyadics(v):
    real=[float(z.real).as_integer_ratio() for z in v]
    imag=[float(z.imag).as_integer_ratio() for z in v]
    den=max(d for _,d in real+imag)
    return [[str(p*(den//d)) for p,d in part] for part in (real,imag)]


class Trajectory:
    def __init__(self,setup,edges,worker):
        self.setup=setup;self.edges=edges;self.worker=worker;self.columns={}
        self.dt=math.pi/setup.M
    def prefix(self,s,r):
        t=perf_counter();n=self.setup.n;h=self.setup.h;c=self.setup.c;st=self.setup.states
        if s not in self.columns:
            v=self.setup.vectors[s].astype(float)
            f=np.zeros(1<<n,dtype=complex);f[st]=v/la.norm(v)
            self.columns[s]=[f]
        cols=self.columns[s]
        while len(cols)<r:cols.append(CM.step(cols[-1],self.edges,self.dt,5))
        V=np.column_stack(cols);w=V[st,:]
        complement=np.ones(1<<n,dtype=bool);complement[st]=False
        leakage=float(np.max(la.norm(V[complement],axis=0)))
        sym=float(np.max(la.norm(c@w-s*(s+1)*w,axis=0)))
        normerr=float(np.max(abs(la.norm(V,axis=0)-1)))
        assert max(leakage,normerr)<1e-10 and sym<1e-9
        hw=h@w
        eig,co,rank,g=CM.gevp(w.conj().T@hw,w.conj().T@w,1e-10,relative=True)
        v=w@co;v/=la.norm(v);hv=h@v
        rq=float(np.vdot(v,hv).real)
        assert abs(rq-eig)<1e-6
        residual=float(la.norm(hv-rq*v))
        numeric=perf_counter()-t
        t=perf_counter()
        real,imag=dyadics(v)
        response=self.worker.ask(dict(op="upper",s=s,real=real,imag=imag))
        upper=None if "upper_num" not in response else F(int(response["upper_num"]),int(response["upper_den"]))
        if upper is not None:assert abs(float(upper)-rq)<1e-8
        projection=perf_counter()-t
        return dict(s=s,r=r,upper=None if upper is None else str(upper),energy=rq,rank=rank,
                    gram_min=float(g[0]),residual=residual,leakage=leakage,symmetry_residual=sym,norm_error=normerr,
                    numeric_seconds=numeric,projection_seconds=projection,native_upper=response,
                    real=[float(z.real).hex() for z in v],imag=[float(z.imag).hex() for z in v])
