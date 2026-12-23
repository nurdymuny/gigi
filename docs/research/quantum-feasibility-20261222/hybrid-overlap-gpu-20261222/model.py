"""Frozen instances, rational preparation receipts, sparse exchange action."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import math
import random
from time import perf_counter
import numpy as np
from scipy.sparse import coo_matrix

DELTA=F(1,40)
SHOTS=101


def panel():
    rng=random.Random(2026122219);out=[]
    for L in (2,3,4):
        d=2*L
        edges=sorted([(i,i+1) for i in range(d) if i%L<L-1]+[(i,i+L) for i in range(L)])
        z=max(sum(i in e for e in edges) for i in range(d));g=F(4)-F(z,2)
        template=[(i,j,rng.choice((0,1)),rng.choice((0,1)),rng.choice((-1,1))) for i,j in edges]
        for name,eps in (('weak',g/(4*len(edges))),('stress',F(1,4))):
            H0=defaultdict(F)
            for i in range(d):H0[2*i,2*i+1]+=1
            for i,j in edges:
                for a,b in product(range(2),repeat=2):H0[2*i+a,2*j+b]+=F(1,8)
            V={(2*i+a,2*j+b):eps*sgn for i,j,a,b,sgn in template}
            H=H0.copy()
            for edge,w in V.items():H[edge]+=w
            serial=lambda A:[[a,b,str(w)] for (a,b),w in sorted(A.items()) if w]
            out.append(dict(id=f'L{L}-{name}',L=L,n=2*d,dimers=d,edges=edges,template=template,z=z,
                            epsilon=str(eps),H0=serial(H0),V=serial(V),H=serial(H)))
    return out


def certify(c):
    d=c['dimers'];g=F(4)-F(c['z'],2);V=[F(w) for a,b,w in c['V']]
    b=3*sum(map(abs,V));r2=3*sum(v*v for v in V);D=2*g-b;E0=F(-3*d)
    conditional=D>0;global_ok=b<g
    p=max(F(0),1-r2/(D*D)) if conditional else None
    lo=E0-r2/D if conditional else None
    prob=3*p/4 if global_ok and p is not None else None
    tail=sum(F(math.comb(SHOTS,k))*prob**k*(1-prob)**(SHOTS-k) for k in range(SHOTS//2+1)) if prob and prob>F(1,2) else None
    # For fixed delta choose M exactly by comparison to a conservative
    # rational upper bound on pi; report actual alpha, shifted LCU terms.
    W=sum(F(w) for a,b,w in c['H']);identity=-(W+E0)
    alpha=2*sum(abs(F(w)) for a,b,w in c['H'])+abs(identity)
    M=1
    while F(M)<6*F(355,113)*alpha/DELTA:M*=2
    return dict(id=c['id'],g=str(g),b=str(b),D=str(D),r2=str(r2),E0=str(E0),conditional=conditional,global_ok=global_ok,
                overlap_lower=str(p) if p is not None else None,energy_lower=str(lo) if lo is not None else None,
                per_shot_lower=str(prob) if prob is not None else None,median_failure=float(tail) if tail is not None else None,
                identity=str(identity),alpha=str(alpha),M=M,lcu_terms=len(c['H'])+(identity!=0))


def seed_dict(d):
    out={}
    for bits in product((0,1),repeat=d):out[sum(1<<(2*i+b) for i,b in enumerate(bits))]=(-1)**sum(bits)
    return out


def swap(b,a,c):return b^((1<<a)|(1<<c)) if ((b>>a)^(b>>c))&1 else b


def exact_action(edges,v):
    w=defaultdict(F)
    for a,b,c in edges:
        c=F(c)
        for x,q in v.items():w[swap(x,a,b)]+=2*c*q;w[x]-=c*q
    return {k:z for k,z in w.items() if z}


def control(c,cert):
    v=seed_dict(c['dimers']);E0=F(cert['E0']);norm=F(len(v));h=exact_action(c['H0'],v)
    assert h=={x:E0*q for x,q in v.items()}
    r=exact_action(c['V'],v);mu=sum(v.get(x,0)*z for x,z in r.items())/norm
    r2=sum(z*z for z in r.values())/norm;assert mu==0 and r2==F(cert['r2'])
    changed=[list(z) for z in c['V']];changed[0][2]=str(2*F(changed[0][2]));bad=exact_action(changed,v)
    assert sum(z*z for z in bad.values())/norm!=r2
    return dict(seed_norm=str(norm),H0_exact=True,residual_squared=str(r2),mean=str(mu),mutation_detected=True)


def sparse_case(c):
    n=c['n'];st=np.array([b for b in range(1<<n) if b.bit_count()==n//2],dtype=np.int64)
    index=np.full(1<<n,-1,dtype=np.int64);index[st]=np.arange(len(st));ix=np.arange(len(st));diag=np.zeros(len(st))
    row=[];col=[];dat=[];maps=[];weights=[]
    for a,b,w in c['H']:
        w=float(F(w));opp=((st>>a)^(st>>b))&1;perm=index[st^(opp*((1<<a)|(1<<b)))]
        assert np.all(perm>=0);diag+=w*(1-2*opp);mask=opp.astype(bool)
        row.append(perm[mask]);col.append(ix[mask]);dat.append(np.full(mask.sum(),2*w));maps.append(perm);weights.append(2*w)
    row.append(ix);col.append(ix);dat.append(diag)
    H=coo_matrix((np.concatenate(dat),(np.concatenate(row),np.concatenate(col))),shape=(len(st),len(st))).tocsr()
    seed=np.zeros(len(st));s=seed_dict(c['dimers'])
    for b,v in s.items():seed[index[b]]=v/math.sqrt(len(s))
    neel=np.zeros(len(st));neel[index[sum(1<<(2*i) for i in range(c['dimers']))]]=1
    return H,st,index,seed,neel,maps,weights
