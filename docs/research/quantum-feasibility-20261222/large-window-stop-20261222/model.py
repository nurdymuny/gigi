"""Eight-site invariant RDMs on an exact compressed overlap graph."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from unittest.mock import patch
import sys
import numpy as np
from scipy.sparse import csr_matrix

STUDY=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(STUDY/"selective-overlap-20261222"),str(STUDY/"rdm-overlap-20261222"),
             str(STUDY/"spin-constrained-bound-20261222"),str(STUDY)]
import rdm_dual
from rdm_dual import Block
from rdm_maps import maps, pair_operator, lift, observables, overlaps
from lower import constraints
from selection import select


def windows(n):
    return [tuple(sorted((a+j)%n for j in range(8))) for a in range(0,n,2)]


def plan(n):
    win=windows(n); full=overlaps(win); kept=select(win)
    assert all(any(set((i+j)%n for j in range(6))<=set(w) for w in win) for i in range(n))
    count=lambda groups:sum(len(observables(len(L))) for _,_,L in groups)
    return dict(windows=win,full=full,kept=kept,full_equalities=count(full),kept_equalities=count(kept))


def allowed(n,S):
    c=(n-8)//2
    return [p for p in range(5) if max(0,S-c)<=4-p<=S+c]


def adjoints(O):
    # Sparse exact action avoids dense products with the lifted observable.
    A=csr_matrix(O,dtype=np.int64);out=[]
    for m in maps(8):
        r=np.zeros((m.d,m.d),dtype=np.int64)
        for W,q in zip(m.W,m.weights):r+=q*(W.T@(A@W))
        assert np.array_equal(r,r.T);out.append(r)
    return out


@lru_cache(None)
def pair_adj(a,b):return adjoints(pair_operator(8,a,b))


@lru_cache(None)
def over_adj(pos,i):return adjoints(lift(8,pos,observables(len(pos))[i][3]))


class Layout:
    def __init__(self,case,cuts,spin,overlap):
        assert overlap and spin is not None
        n=case["n"];self.n=n;self.spin=spin;self.win=windows(n)
        self.labels=[];self.objective=[];self.nonnegative=[];self.y=[];self.a=[]
        self.blocks={};self.local_p=allowed(n,spin);assert self.local_p
        C=np.zeros((n,n),dtype=np.int64)
        for a,b,j in case["edges"]:C[a,b]=C[b,a]=j
        X=Block("X",n,2,C);self.blocks["X"]=X
        for i in range(n):
            q=self.var(f"y:{i}",F(3));self.y.append(q);X.entry(i,i,q,-2)
        if spin>0:
            q=self.var("eta",F(4*spin*(spin+1)));X.matrix(q,-2*np.ones((n,n),dtype=np.int64))
        for l,(coef,beta) in enumerate(constraints(n,cuts)):
            q=self.var(f"lambda:{l}",beta,True)
            for a,b,c in coef:X.entry(a,b,q,-c);X.entry(b,a,q,-c)
        for i,w in enumerate(self.win):
            a=self.var(f"trace:{i}",F(1));self.a.append(a)
            for p in self.local_p:
                m=maps(8)[p];key=f"w{i}:p{p}"
                block=Block(key,m.d,m.den,metric=m.metric);block.matrix(a,m.metric,-1);self.blocks[key]=block
            for l,r in combinations(range(8),2):
                q=self.var(f"pair:{i}:{l}:{r}",F(0));X.entry(w[l],w[r],q,-1);X.entry(w[r],w[l],q,-1)
                arr=pair_adj(l,r)
                for p in self.local_p:self.blocks[f"w{i}:p{p}"].matrix(q,arr[p])
        self.overlap_count=0
        for a,b,L in select(self.win):
            pa=tuple(self.win[a].index(x) for x in L);pb=tuple(self.win[b].index(x) for x in L)
            for idx,_ in enumerate(observables(len(L))):
                q=self.var(f"overlap:{a}:{b}:{','.join(map(str,L))}:{idx}",F(0));self.overlap_count+=1
                la=over_adj(pa,idx);ra=over_adj(pb,idx)
                for p in self.local_p:
                    self.blocks[f"w{a}:p{p}"].matrix(q,la[p],-1)
                    self.blocks[f"w{b}:p{p}"].matrix(q,ra[p],1)
        for block in self.blocks.values():block.finish(len(self.labels))

    def var(self,label,beta,nonneg=False):
        i=len(self.labels);self.labels.append(label);self.objective.append(beta)
        if nonneg:self.nonnegative.append(i)
        return i


def solve(case,cuts,spin):
    # Same original solver, repair, normalization and fallback. Only the
    # local representation and selected window layout differ.
    with patch.object(rdm_dual,"Layout",Layout):
        return rdm_dual.solve(case,cuts,spin,True)
