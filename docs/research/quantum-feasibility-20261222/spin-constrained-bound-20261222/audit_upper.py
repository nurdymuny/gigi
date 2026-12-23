"""Independent exchange assembly and exact Krylov witness reconstruction."""
from fractions import Fraction as F
from itertools import combinations,product
import networkx as nx
import numpy as np
from scipy.sparse import csr_matrix


def match_independent(n,edges,p):
    weights={(a,b):j for a,b,j in edges}
    real=list(combinations(range(n),2));base=1<<len(real)
    g=nx.Graph();g.add_nodes_from(range(2*n-2*p))
    for i,(a,b) in enumerate(real):
        g.add_edge(a,b,weight=base*weights.get((a,b),0)+(1<<(len(real)-i-1)))
    for a in range(n):
        for b in range(n,2*n-2*p):g.add_edge(a,b,weight=0)
    ms=nx.max_weight_matching(g,maxcardinality=True,weight="weight")
    assert len(ms)==n-p
    selected=sorted(tuple(sorted((a,b))) for a,b in ms if a<n and b<n)
    assert len(selected)==p
    return [list(x) for x in selected]


def exchange(case,p):
    n=case["n"];st=np.array([b for b in range(1<<n) if b.bit_count()==p],dtype=np.int64)
    ids=np.full(1<<n,-1,dtype=np.int64);ids[st]=np.arange(len(st))
    row=[];col=[];value=[];W=sum(j for _,_,j in case["edges"])
    for a,b,j in case["edges"]:
        diff=((st>>a)^(st>>b))&1
        perm=ids[st^((diff<<a)|(diff<<b))]
        row.append(perm);col.append(np.arange(len(st)));value.append(np.full(len(st),2*j,dtype=np.int64))
    row.append(np.arange(len(st)));col.append(np.arange(len(st)));value.append(np.full(len(st),-W,dtype=np.int64))
    h=csr_matrix((np.concatenate(value),(np.concatenate(row),np.concatenate(col))),shape=(len(st),len(st)))
    h.sum_duplicates();h.eliminate_zeros()
    up=np.array([b for b in range(1<<n) if b.bit_count()==p-1],dtype=np.int64)
    ids[up]=np.arange(len(up));rr=[];cc=[]
    for a in range(n):
        j=np.flatnonzero((st>>a)&1);rr.append(ids[st[j]^(1<<a)]);cc.append(j)
    rr=np.concatenate(rr);cc=np.concatenate(cc)
    raising=csr_matrix((np.ones(len(rr),dtype=np.int64),(rr,cc)),shape=(len(up),len(st)))
    return st,h,raising


def seed(n,st,pairs):
    index={int(b):i for i,b in enumerate(st)};v=np.zeros(len(st),dtype=np.int64)
    for bits in product((0,1),repeat=len(pairs)):
        b=sum(1<<p[a] for p,a in zip(pairs,bits));v[index[b]]=(-1)**sum(bits)
    return v


def dot(a,b):return sum(int(x)*int(y) for x,y in zip(a,b) if x and y)


def verify_upper(case,upper):
    n=case["n"];k=n//2;checked=0
    for s in range(k-1):
        rec=upper["sectors"][str(s)];p=k-s
        assert rec["matched"]==match_independent(n,case["edges"],p)
        assert rec["fixed"]==[[a,a+1] for a in range(0,2*p,2)]
        st,h,R=exchange(case,p)
        assert rec["dimension"]==len(st) and rec["nonzeros"]==h.nnz
        values={}
        for key,pairs in (("FIXED",rec["fixed"]),("MATCH",rec["matched"])):
            v=seed(n,st,pairs);assert not np.any(R@v)
            values[key]=F(dot(v,h@v),dot(v,v))
        assert values==rec["seed_energies"]
        assert min(values,key=values.get)==rec["chosen"]
        assert rec["pairs"]==rec["fixed" if rec["chosen"]=="FIXED" else "matched"]
        v=seed(n,st,rec["pairs"]);g=[dot(v,v)];support=[int(np.count_nonzero(v))]
        assert F(rec["trial"])==min(values.values())
        for j in range(1,7):
            w=h@v;assert not np.any(R@w)
            g.extend((dot(v,w),dot(w,w)))
            support.append(int(np.count_nonzero(w)));v=w
        assert support==rec["supports"] and rec["seed_support"]==support[0]
        assert [str(x) for x in g]==rec["rayleigh_moments"]
        for size in (1,2,4,6):
            z=rec["prefix"][str(size)]
            beta=[F(x) for x in z["polynomial"]]
            den=sum(a*b*g[i+j] for i,a in enumerate(beta) for j,b in enumerate(beta))
            num=sum(a*b*g[i+j+1] for i,a in enumerate(beta) for j,b in enumerate(beta))
            assert den>0 and den==F(z["norm2"]) and num/den==F(z["upper"])
            assert abs(float(num/den)-z["numeric"])<1e-7
            checked+=1
    return checked
