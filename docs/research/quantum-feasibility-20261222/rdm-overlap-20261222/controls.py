"""Exact and planted consistency-gate fixtures."""
from itertools import product
import numpy as np
import sympy as sp
from rdm_maps import maps,highest,windows,overlaps,observables,allowed,pair_operator,lift


def partial(rho,n,pos):
    """Explicit tensor contraction, independent of the adjoint lift."""
    pos=tuple(pos);outside=tuple(i for i in range(n) if i not in pos)
    def mask(x,places):return sum(1<<p for i,p in enumerate(places) if x>>i&1)
    local=[mask(a,pos) for a in range(1<<len(pos))]
    result=np.zeros((len(local),len(local)),dtype=object)
    for a in range(1<<len(outside)):
        o=mask(a,outside)
        ix=[x|o for x in local]
        result+=rho[np.ix_(ix,ix)]
    return result


def controls():
    # Four singlets across eight sites: global S=0, exact real state.
    v=np.zeros(256,dtype=np.int64)
    for bit in product((0,1),repeat=4):
        b=sum(1<<(2*i+x) for i,x in enumerate(bit));v[b]=(-1)**sum(bit)
    full=np.outer(v,v).astype(object)
    reduced=[]
    for w in windows(8):
        rho_num=partial(full,8,w)
        rho=sp.Matrix(rho_num.tolist())/16
        reconstructed=sp.zeros(64)
        for m in maps(6):
            B=sp.Matrix(highest(6,m.p).tolist());G=B.T*B
            D=(m.twoj+1)*(1<<m.p)*G.inv()*(B.T*rho*B)*G.inv()
            if m.p not in allowed(8,0):assert D==sp.zeros(m.d)
            for W,q in zip(m.W,m.weights):
                W=sp.Matrix(W.tolist())
                reconstructed+=q*W*D*W.T/m.den
        assert rho==reconstructed
        for i,a in enumerate(w):
            for j,b in enumerate(w[i+1:],i+1):
                x=sum(int(rho_num[u,v])*int(pair_operator(6,i,j)[u,v]) for u in range(64) for v in range(64))
                assert x==(-48 if a//2==b//2 else 0)
        reduced.append(rho_num)
    wins=windows(8);count=0
    for a,b,L in overlaps(wins):
        pa=tuple(wins[a].index(i) for i in L);pb=tuple(wins[b].index(i) for i in L)
        left=partial(reduced[a],6,pa);right=partial(reduced[b],6,pb)
        assert np.array_equal(left,right);count+=1
        for _,_,_,O in observables(len(L)):
            la=int(np.sum(left*O));ra=int(np.sum(right*O))
            assert la==ra==int(np.sum(reduced[a]*lift(6,pa,O)))==int(np.sum(reduced[b]*lift(6,pb,O)))

    # Individually physical invariant 6-site marginals with identical
    # trace and every two-site correlation, but a different 4-site overlap.
    K=pair_operator(6,0,1)@pair_operator(6,2,3)
    plus=10*np.eye(64,dtype=np.int64)+K
    minus=10*np.eye(64,dtype=np.int64)-K
    # Norm(K)<=9 (disjoint products), so both are strictly positive.
    assert np.trace(plus)==np.trace(minus)==640
    for a in range(6):
        for b in range(a+1,6):assert np.sum(plus*pair_operator(6,a,b))==np.sum(minus*pair_operator(6,a,b))==0
    pa=partial(plus.astype(object),6,(0,1,2,3));pb=partial(minus.astype(object),6,(0,1,2,3))
    difference=[int(np.sum((pa-pb)*O)) for _,_,_,O in observables(4)]
    assert any(difference)
    return dict(exact_singlet_windows=8,consistent_overlap_pairs=count,forbidden_blocks_zero=True,
                planted_overlap_different=True,all_planted_pair_expectations_equal=True,
                violated_overlap_observables=sum(x!=0 for x in difference),planted_differences=difference)
