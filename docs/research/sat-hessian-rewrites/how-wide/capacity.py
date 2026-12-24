"""Supplementary, post hoc check of route capacity inside one recorded flat face."""
from check import root, out, digest, table, flat, larger, profile, indices
import networkx as nx
from networkx.algorithms.flow import dinitz
import json
from math import ceil,sqrt

def cube(s):
    # Local bit i records disagreement with the corresponding archived coordinate.
    # The final two bits mark the entrance and exit matchings.
    front=1<<(2*s)
    back=front*2
    G=nx.Graph()
    def face(fixed,directions):
        corners={fixed|sum(1<<v for v in sub) for sub in
                 ([directions[k] for k in indices(t)] for t in range(1<<s))}
        for x in sorted(corners):
            for j in directions:
                G.add_edge(x,x^(1<<j))
        return corners
    A=face(0,list(range(s)))
    match1=[(x,x|front) for x in sorted(A)]
    G.add_edges_from(match1)
    prev=None
    for k in range(s+1):
        dirs=list(range(k,s))+list(range(s,s+k))
        current=face(front|((1<<k)-1),dirs)
        if prev is not None: assert len(prev&current)==1<<(s-1)
        prev=current
    B=face(front|back|((1<<s)-1),list(range(s,2*s)))
    G.add_edges_from((x^back,x) for x in sorted(B))
    assert not A&B and all((x^y).bit_count()==1 for x,y in G.edges)
    return G,A,B,match1

def certify(G,A,B):
    H=nx.DiGraph()
    for x in sorted(G):
        H.add_edge(2*x,2*x+1,capacity=1)
        if x in A: H.add_edge(-1,2*x,capacity=len(G)+1)
        if x in B: H.add_edge(2*x+1,-2,capacity=len(G)+1)
        for y in sorted(G[x]):
            H.add_edge(2*x+1,2*y,capacity=len(G)+1)
    residual=dinitz(H,-1,-2)
    flow=residual.graph['flow_value']
    R=nx.DiGraph()
    R.add_edges_from((i,j) for i,j,r in residual.edges(data=True) if r['flow']<r['capacity'])
    side={-1}|nx.descendants(R,-1)
    cut={x for x in G if 2*x in side and 2*x+1 not in side}
    P=nx.DiGraph()
    P.add_edges_from((i,j) for i,j,r in residual.edges(data=True) if r['flow']>0)
    paths=[]
    for i in sorted(P[-1]):
        path=[i//2]
        while path[-1] not in B:
            child,=P[2*path[-1]+1]
            path.append(child//2)
        paths.append(path)
    assert len(paths)==flow==len(cut)
    return dict(cut=sorted(cut),paths=paths)

def validate(G,A,B,cert):
    # Check the certificate in the original, unsplit graph, without the flow routine.
    cut=set(cert['cut'])
    paths=cert['paths']
    used=set()
    for p in paths:
        assert p[0] in A and p[-1] in B and all(G.has_edge(x,y) for x,y in zip(p,p[1:]))
        assert not used.intersection(p) and len(set(p))==len(p)
        used.update(p)
    assert cut<=set(G) and len(cut)==len(paths)
    reach=A-cut
    todo=list(reach)
    for x in todo:
        for y in G[x]:
            if y not in reach and y not in cut:
                todo.append(y)
                reach.add(y)
    assert not reach&B
    return len(cut)

def main():
    case=flat['large'][0]
    assert (case['n'],case['seed'])==(1000,1)
    sol=case['solutions'][0]
    x=int(sol['bits'],16)
    I=int(sol['face'],16)
    F=larger(1000,1)
    assert I.bit_count()==44 and all(hit&~I for hit in profile(F,x))
    dirs=list(indices(I))[:18]
    details=dict(plan=digest('follow-up.md'),source=digest('capacity.py'),networkx=nx.__version__,
                 variables_one_based=[i+1 for i in dirs],chains={})
    rows=[]
    for s in range(2,9):
        G,A,B,entrance=cube(s)
        entry=dict(nodes=len(G),edges=G.number_of_edges())
        for z in G:
            diff=sum(1<<dirs[i] for i in indices(z))
            assert not diff&~I
        full=certify(G,A,B)
        f=validate(G,A,B,full)
        lower=3*sqrt(2)/16*2**s/sqrt(s)
        assert f>=ceil(lower)
        G.remove_edges_from(entrance[1:])
        thin=certify(G,A,B)
        g=validate(G,A,B,thin)
        assert g==1
        details['chains'][s]=dict(full=full,thin=thin)
        rows.append(dict(s=s,**entry,lower_ceiling=ceil(lower),capacity=f,thin=g))
    (out/'supplement').mkdir(exist_ok=True)
    table('supplement/chains',rows)
    (out/'supplement/chains.json').write_bytes((json.dumps(details,sort_keys=True,indent=2)+'\n').encode())

if __name__=='__main__':
    main()
