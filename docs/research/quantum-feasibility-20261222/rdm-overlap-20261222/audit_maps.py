"""Independent integer tensor reconstruction for the RDM audit."""
from functools import lru_cache
from itertools import product,combinations
import math
import numpy as np


@lru_cache(None)
def basis(m,p):
    cols=[]
    for right in combinations(range(m),p):
        stack=[];pairs=[];ok=True
        for i in range(m):
            if i not in right:stack.append(i)
            elif stack:pairs.append((stack.pop(),i))
            else:ok=False;break
        if not ok:continue
        vec=np.zeros(1<<m,dtype=np.int64)
        for bits in product((0,1),repeat=p):
            index=sum(1<<pair[b] for pair,b in zip(pairs,bits))
            vec[index]=(-1)**(p-sum(bits))
        cols.append((sum(1<<b for b in right),vec))
    cols.sort(key=lambda x:x[0]);B=np.column_stack([x[1] for x in cols])
    assert B.shape[1]==math.comb(m,p)-(math.comb(m,p-1) if p else 0)
    return B


@lru_cache(None)
def ladder(m,p):
    B=basis(m,p);W=[B];q=m-2*p
    for t in range(1,q+1):
        out=np.zeros_like(B)
        for i in range(1<<m):
            for j in range(m):
                if (i>>j)&1==0:out[i|(1<<j)]+=W[-1][i]
        assert not np.any(out%t);W.append(out//t)
    L=math.lcm(*(math.comb(q,t) for t in range(q+1)))
    return W,[L//math.comb(q,t) for t in range(q+1)],(q+1)*(1<<p)*L


@lru_cache(None)
def pair(m,a,b):
    out=np.zeros((1<<m,1<<m),dtype=np.int64)
    for j in range(1<<m):
        same=((j>>a)^(j>>b))&1==0
        out[j,j]+=1 if same else -1
        if not same:out[j^((1<<a)|(1<<b)),j]+=2
    return out


@lru_cache(None)
def observable(m,idx):
    count=0
    for p in range(m//2+1):
        B=basis(m,p)
        for i in range(B.shape[1]):
            for j in range(i,B.shape[1]):
                if count==idx:
                    O=np.outer(B[:,i],B[:,j])
                    return O if i==j else O+O.T
                count+=1
    raise IndexError(idx)


def observable_count(m):
    return sum((d:=basis(m,p).shape[1])*(d+1)//2 for p in range(m//2+1))


@lru_cache(None)
def lifted(pos,idx):
    m=len(pos);O=observable(m,idx);rest=[i for i in range(6) if i not in pos]
    places=[sum(1<<p for j,p in enumerate(pos) if a>>j&1) for a in range(1<<m)]
    out=np.zeros((64,64),dtype=np.int64)
    for r in range(1<<len(rest)):
        a=sum(1<<p for j,p in enumerate(rest) if r>>j&1)
        ids=[a|b for b in places];out[np.ix_(ids,ids)]=O
    return out


def windows(n):return [tuple(sorted((a+j)%n for j in range(6))) for a in range(n)]


def matching_overlaps(win):
    Ls=sorted(set(tuple(sorted(set(a)&set(b))) for a,b in combinations(win,2) if len(set(a)&set(b))>=3))
    out=[]
    for L in Ls:
        group=[i for i,C in enumerate(win) if all(p in C for p in L)]
        for b in group[1:]:out.append((group[0],b,L))
    return out


def residual(block,p):
    W,weights,den=ladder(6,p)
    # Prove fixed-width safety from the vector column norm, or use
    # arbitrary precision for the entire contraction.
    size=max(abs(int(x)) for x in block.flat)
    cols=max(int(np.max(np.sum(abs(w),axis=0))) for w in W)
    limit=size*cols*cols*sum(weights)
    dtype=np.int64 if limit<=np.iinfo(np.int64).max else object
    r=np.zeros((W[0].shape[1],W[0].shape[1]),dtype=dtype);a=block.astype(dtype)
    for w,q in zip(W,weights):
        v=w.astype(dtype)
        r+=q*(v.T@a@v)
    return r,den
