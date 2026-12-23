"""Independent eight-site physical residual/implication reconstruction."""
from fractions import Fraction as F
from itertools import combinations
import numpy as np
from scipy.sparse import csr_matrix

from audit_maps import basis,ladder,pair,observable,observable_count,matching_overlaps
from audit_selection import edges,path
from audit_lower import dual_ineq,ldl_minors


def window_sets(n):
    return [tuple(i for i in range(n) if (i-a)%n<8) for a in range(0,n,2)]


def verify_plan(n,record):
    win=window_sets(n);full=matching_overlaps(win);kept=edges(record["kept"])
    assert [tuple(w) for w in record["windows"]]==win and edges(record["full"])==full
    assert kept==[e for e in full if e in kept] and len(set(kept))==len(kept)
    assert record["full_equalities"]==sum(observable_count(len(L)) for _,_,L in full)
    assert record["kept_equalities"]==sum(observable_count(len(L)) for _,_,L in kept)
    assert all(any({(i+j)%n for j in range(6)}<=set(w) for w in win) for i in range(n))
    for S in range(n//2+1):
        for j8 in range(5):
            if abs(S-j8)>(n-8)//2:continue
            for j6 in range(4):
                if abs(j6-j8)<=1:assert abs(S-j6)<=(n-6)//2
    proofs=[]
    for e in full:
        if e not in kept:
            route=path(kept,e);assert route is not None
            proofs.append(dict(omitted=e,path=route))
    return proofs


def lift8(pos,i):
    m=len(pos);O=observable(m,i);rest=[j for j in range(8) if j not in pos]
    places=[sum(1<<p for k,p in enumerate(pos) if a>>k&1) for a in range(1<<m)]
    out=np.zeros((256,256),dtype=np.int64)
    for r in range(1<<len(rest)):
        anchor=sum(1<<p for j,p in enumerate(rest) if r>>j&1)
        ids=[anchor|b for b in places];out[np.ix_(ids,ids)]=O
    return out


def residual(K,p):
    W,weights,den=ladder(8,p)
    # l1 column bound also bounds each partial sum of the integer contraction.
    size=max(abs(int(x)) for x in K.flat)
    cn=max(int(np.max(np.sum(abs(w),axis=0))) for w in W)
    limit=size*cn*cn*sum(weights);t=np.int64 if limit<=np.iinfo(np.int64).max else object
    R=np.zeros((W[0].shape[1],W[0].shape[1]),dtype=t)
    M=csr_matrix(K,dtype=np.int64) if t is np.int64 else K.astype(object)
    for A,q in zip(W,weights):
        A=A.astype(t);R+=q*(A.T@(M@A))
    return R,den


def audit(case,cuts,record,selected):
    if record["status"]!="certified":
        assert record["status"]=="refused" and record["lower"] is None
        return None,0
    n=case["n"];S=record["spin"];D=record["denominator"];assert D==1<<24 and record["overlap"]
    local=[p for p in range(5) if abs(S-(4-p))<=(n-8)//2];assert local==record["allowed_p"]
    theta=record["dual"];labels=record["labels"];assert all(type(x) is int for x in theta)
    q=0;obj=F(0)
    def take(label,beta=F(0)):
        nonlocal q,obj
        assert labels[q]==label;v=theta[q];q+=1;obj+=F(v,D)*beta;return v
    ineq=dual_ineq(n,cuts)
    bound=3*D+max(2,max(abs(c) for e,_ in ineq for a,b,c in e))*sum(abs(z) for z in theta)
    # Outer products of link columns have entries in {-2,-1,0,1,2};
    # all other physical operator entries have magnitude at most two.
    t=np.int64 if bound<=np.iinfo(np.int64).max else object
    X=np.zeros((n,n),dtype=t)
    for a,b,j in case["edges"]:X[a,b]=X[b,a]=D*j
    for i in range(n):X[i,i]-=2*take(f"y:{i}",F(3))
    if S>0:X-=2*take("eta",F(4*S*(S+1)))
    for l,(coef,beta) in enumerate(ineq):
        v=take(f"lambda:{l}",beta);assert v>=0
        for a,b,c in coef:X[a,b]-=v*c;X[b,a]-=v*c
    win=window_sets(n);K=[np.zeros((256,256),dtype=t) for _ in win]
    for i,w in enumerate(win):
        K[i]-=take(f"trace:{i}",F(1))*np.eye(256,dtype=t)
        for a,b in combinations(range(8),2):
            v=take(f"pair:{i}:{a}:{b}");X[w[a],w[b]]-=v;X[w[b],w[a]]-=v
            K[i]+=v*pair(8,a,b).astype(t)
    num=0
    for a,b,L in edges(selected["kept"]):
        pa=tuple(win[a].index(x) for x in L);pb=tuple(win[b].index(x) for x in L)
        for i in range(observable_count(len(L))):
            v=take(f"overlap:{a}:{b}:{','.join(map(str,L))}:{i}");num+=1
            K[a]-=v*lift8(pa,i).astype(t);K[b]+=v*lift8(pb,i).astype(t)
    assert q==len(labels)==len(theta)==record["variables"] and num==record["overlap_equalities"]
    X=X.astype(object)
    if S==0:X=X[:-1,:-1]-X[:-1,-1,None]-X[None,-1,:-1]+X[-1,-1]
    proof={"X":ldl_minors(X)}
    for i,A in enumerate(K):
        # Physical residuals are sparse; use sparse action only with the
        # safe int64 bound above and independent ladder vectors.
        for p in local:
            r,_=residual(A,p);proof[f"w{i}:p{p}"]=ldl_minors(r)
    assert proof==record["principal_minors"] and obj==F(record["lower"])
    assert F(record["rounded_before_repair"])-obj==F(record["repair_loss"])
    assert F(record["repair_loss"])==F(3*n*record["global_shift"]+sum(record["local_trace_shifts"]),D)
    return obj,len(proof)
