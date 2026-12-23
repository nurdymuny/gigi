"""Independent numerical ground and small sector references."""
from time import perf_counter
import math

import numpy as np
import scipy.linalg as la
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh
from upper import h_sparse,states


def reference(case):
    n=case["n"];k=n//2;t=perf_counter()
    st=states(n,k);h=h_sparse(case,st).astype(float)
    assembly=perf_counter()-t;t=perf_counter()
    count=min(8,len(st)-2)
    w,v=eigsh(h,k=count,which="SA",tol=1e-10,v0=np.random.default_rng(20261222).standard_normal(len(st)))
    ix=np.argsort(w);w=w[ix];v=v[:,ix]
    solve=perf_counter()-t
    residuals=np.linalg.norm(h@v-v*w,axis=0);assert max(residuals)<1e-6
    up=states(n,k+1);lookup=np.full(1<<n,-1,dtype=np.int64);lookup[up]=np.arange(len(up))
    r=[];c=[]
    for i in range(n):
        cols=np.flatnonzero((st>>i)&1==0);r.append(lookup[st[cols]|(1<<i)]);c.append(cols)
    ri=np.concatenate(r);ci=np.concatenate(c)
    R=csr_matrix((np.ones(len(ri)),(ri,ci)),shape=(len(up),len(st)))
    group=int(np.sum(w-w[0]<=1e-8))
    if group==count:
        spins=None;casimir=None
    else:
        rv=R@v[:,:group];casimir=la.eigvalsh(rv.T@rv)
        guess=[min(range(k+1),key=lambda s:abs(s*(s+1)-x)) for x in casimir]
        spins=sorted(set(guess)) if max(abs(s*(s+1)-x) for x,s in zip(casimir,guess))<1e-6 else None
        casimir=casimir.tolist()
    dense=None;floors=None
    if n<=12:
        t=perf_counter();C=(R.T@R).toarray()
        a,Q=la.eigh(C);floors={}
        for s in range(k+1):
            V=Q[:,abs(a-s*(s+1))<1e-7]
            assert V.shape[1]==math.comb(n,k-s)-(math.comb(n,k-s-1) if s<k else 0)
            block=V.T@(h@V)
            floors[str(s)]=float(la.eigvalsh((block+block.T)/2,subset_by_index=(0,0))[0])
        dense=perf_counter()-t
        assert abs(min(floors.values())-w[0])<1e-8
        exact_spins=[int(s) for s,x in floors.items() if x-min(floors.values())<=1e-8]
        if spins is not None:assert set(spins)==set(exact_spins)
        spins=exact_spins
    return dict(floor=float(w[0]),levels=w.tolist(),residuals=residuals.tolist(),spins=spins,
                ground_group=group,casimir=casimir,sector_floors=floors,dimension=len(st),assembly_seconds=assembly,
                solve_seconds=solve,dense_check_seconds=dense,ground_seconds=assembly+solve)
