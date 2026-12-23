"""Integer highest-weight bases and invariant local density embeddings."""
from itertools import combinations,product
from functools import lru_cache
import math
import numpy as np


@lru_cache(None)
def highest(m,p):
    columns=[]
    for close in range(1<<m):
        if close.bit_count()!=p:continue
        stack=[];pairs=[];valid=True
        for j in range(m):
            if not (close>>j)&1:stack.append(j)
            elif stack:pairs.append((stack.pop(),j))
            else:valid=False;break
        if not valid:continue
        v=np.zeros(1<<m,dtype=np.int64)
        for bits in product((0,1),repeat=p):
            # Positive coefficient when down spins are the right endpoints.
            b=sum(1<<pair[x] for pair,x in zip(pairs,bits))
            v[b]=(-1)**(p-sum(bits))
        assert int(np.flatnonzero(v)[-1])==close
        columns.append(v)
    B=np.column_stack(columns)
    d=math.comb(m,p)-(math.comb(m,p-1) if p else 0);assert B.shape==(1<<m,d)
    assert len({int(np.flatnonzero(v)[-1]) for v in B.T})==d
    # Raising on a highest-weight state exactly vanishes.
    R=np.zeros_like(B)
    for b in range(1<<m):
        for i in range(m):
            if b&(1<<i):R[b^(1<<i)]+=B[b]
    assert not np.any(R)
    return B


class BlockMap:
    def __init__(self,m,p):
        self.m=m;self.p=p;self.twoj=m-2*p;B=highest(m,p)
        self.d=B.shape[1];self.G=B.T@B
        self.W=[]
        for t in range(self.twoj+1):
            W=np.zeros_like(B)
            for b in np.flatnonzero(np.any(B,axis=1)):
                available=[i for i in range(m) if not (int(b)>>i)&1]
                for sub in combinations(available,t):W[int(b)|sum(1<<i for i in sub)]+=B[b]
            assert np.array_equal(W.T@W,math.comb(self.twoj,t)*self.G)
            self.W.append(W)
        self.mult=math.lcm(*(math.comb(self.twoj,t) for t in range(self.twoj+1)))
        self.weights=[self.mult//math.comb(self.twoj,t) for t in range(self.twoj+1)]
        self.den=(self.twoj+1)*(1<<p)*self.mult
        self.metric=self.adjoint(np.eye(1<<m,dtype=np.int64))
        assert np.array_equal(self.metric*(1<<p),self.den*self.G)
        # Check the divided lowering relation without floating normalization.
        for t in range(self.twoj):
            up=self.W[t];down=np.zeros_like(up)
            for b in np.flatnonzero(np.any(up,axis=1)):
                for i in range(m):
                    if not (int(b)>>i)&1:down[int(b)|(1<<i)]+=up[b]
            assert np.array_equal(down,(t+1)*self.W[t+1])
    def adjoint(self,O):
        out=np.zeros((self.d,self.d),dtype=np.int64)
        for W,q in zip(self.W,self.weights):out+=q*(W.T@O@W)
        assert np.array_equal(out,out.T)
        return out


@lru_cache(None)
def maps(m):return [BlockMap(m,p) for p in range(m//2+1)]


@lru_cache(None)
def pair_operator(m,a,b):
    out=-np.eye(1<<m,dtype=np.int64)
    for x in range(1<<m):
        y=x^((1<<a)|(1<<b)) if ((x>>a)^(x>>b))&1 else x
        out[y,x]+=2
    return out


@lru_cache(None)
def lift_index(m,pos):
    idx=np.arange(1<<m,dtype=np.int64);local=np.zeros_like(idx);mask=0
    for i,p in enumerate(pos):local|=((idx>>p)&1)<<i;mask|=1<<p
    outside=idx&~mask
    return local,outside[:,None]==outside[None,:]


def lift(m,pos,O):
    local,same=lift_index(m,tuple(pos))
    return O[local[:,None],local[None,:]]*same


@lru_cache(None)
def observables(m):
    out=[]
    for p in range(m//2+1):
        B=highest(m,p)
        for a in range(B.shape[1]):
            for b in range(a,B.shape[1]):
                O=np.outer(B[:,a],B[:,b])
                if a!=b:O+=O.T.copy()
                out.append((p,a,b,O))
    return out


@lru_cache(None)
def pair_adjoints(a,b):
    O=pair_operator(6,a,b)
    return [m.adjoint(O) for m in maps(6)]


@lru_cache(None)
def overlap_adjoints(pos,index):
    O=lift(6,pos,observables(len(pos))[index][3])
    return [m.adjoint(O) for m in maps(6)]


def windows(n):return [tuple(sorted((i+j)%n for j in range(6))) for i in range(n)]


def overlaps(win):
    intersections=sorted({tuple(sorted(set(a)&set(b))) for a,b in combinations(win,2) if len(set(a)&set(b))>=3})
    result=[]
    for L in intersections:
        containing=[i for i,w in enumerate(win) if set(L)<=set(w)]
        for d in containing[1:]:result.append((containing[0],d,L))
    return result


def allowed(n,S):
    if S is None:return list(range(4))
    c=(n-6)//2
    return [p for p in range(4) if max(0,S-c)<=3-p<=S+c]
