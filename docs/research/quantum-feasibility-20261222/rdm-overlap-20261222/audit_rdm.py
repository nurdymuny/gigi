"""Independent dual reconstruction from full physical local operators."""
from fractions import Fraction as F
from itertools import combinations
import numpy as np

from audit_lower import dual_ineq,ldl_minors
from audit_maps import windows,matching_overlaps,observable_count,lifted,residual,pair


def audit(case,cuts,rec):
    if rec["status"]!="certified":
        assert rec["status"]=="refused" and rec["lower"] is None
        return None,0
    n=case["n"];D=rec["denominator"];assert D==1<<24
    spin=rec["spin"];overlap=rec["overlap"]
    allowed=[p for p in range(4) if spin is None or max(0,spin-(n-6)//2)<=3-p<=spin+(n-6)//2]
    assert allowed==rec["allowed_p"]
    theta=rec["dual"];assert all(isinstance(x,int) for x in theta)
    obj=F(0);ix=0;labels=rec["labels"]
    def take(label,beta=F(0)):
        nonlocal ix,obj
        assert labels[ix]==label
        v=theta[ix];ix+=1;obj+=F(v,D)*beta
        return v
    ineq=dual_ineq(n,cuts)
    size=sum(abs(x) for x in theta)
    maxcoef=max(abs(c) for e,_ in ineq for a,b,c in e)
    dtype=np.int64 if 3*D+(2+maxcoef)*size<=np.iinfo(np.int64).max else object
    X=np.zeros((n,n),dtype=dtype)
    for a,b,j in case["edges"]:X[a,b]=X[b,a]=D*j
    for i in range(n):X[i,i]-=2*take(f"y:{i}",F(3))
    if spin is not None and spin>0:X-=2*take("eta",F(4*spin*(spin+1)))
    for l,(coeff,beta) in enumerate(ineq):
        v=take(f"lambda:{l}",beta);assert v>=0
        for a,b,c in coeff:X[a,b]-=c*v;X[b,a]-=c*v
    win=windows(n);loc=[np.zeros((64,64),dtype=dtype) for _ in win]
    for i,C in enumerate(win):
        a=take(f"trace:{i}",F(1))
        loc[i]-=a*np.eye(64,dtype=dtype)
        for l,r in combinations(range(6),2):
            u=take(f"pair:{i}:{l}:{r}")
            X[C[l],C[r]]-=u;X[C[r],C[l]]-=u
            loc[i]+=u*pair(6,l,r).astype(dtype)
    count=0
    if overlap:
        for a,b,L in matching_overlaps(win):
            pa=tuple(win[a].index(v) for v in L);pb=tuple(win[b].index(v) for v in L)
            for i in range(observable_count(len(L))):
                v=take(f"overlap:{a}:{b}:{','.join(map(str,L))}:{i}")
                loc[a]-=v*lifted(pa,i).astype(dtype)
                loc[b]+=v*lifted(pb,i).astype(dtype)
                count+=1
    assert ix==len(theta)==len(labels)==rec["variables"]
    assert count==rec["overlap_equalities"]
    X=X.astype(object)
    if spin==0:X=X[:-1,:-1]-X[:-1,-1,None]-X[None,-1,:-1]+X[-1,-1]
    proofs={"X":ldl_minors(X)}
    for i,K in enumerate(loc):
        for p in allowed:
            R,_=residual(K,p)
            proofs[f"w{i}:p{p}"]=ldl_minors(R)
    assert proofs==rec["principal_minors"]
    assert obj==F(rec["lower"])
    assert F(rec["rounded_before_repair"])-obj==F(rec["repair_loss"])
    assert F(rec["repair_loss"])==F(3*n*rec["global_shift"]+sum(rec["local_trace_shifts"]),D)
    return obj,len(proofs)
