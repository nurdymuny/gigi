"""Independent symbolic checks and finite graph examples. No network or solver service."""
from itertools import product, combinations
from heapq import heappop, heappush
from fractions import Fraction
import json
import sympy as S
import networkx as nx

def symbolic():
    x,y,z,t=S.symbols('x y z t',real=True)
    v=(x,y,z)
    def penalty(signs):
        return S.prod((1-a*b)/2 for a,b in zip(signs,v))**2
    signs=list(product((-1,1),repeat=3))
    E=sum(penalty(s) for s in signs if abs(sum(s))==1)
    H=S.hessian(E,v)
    u=sum(v)/3
    D=sum((a-u)**2 for a in v)
    P=S.prod(a-u for a in v)
    A=-8*sum(H[i,j] for i,j in combinations(range(3),2))
    assert S.expand(A-3*(1-u**2)*(1+3*u**2)-(1+9*u**2)*D/2+9*u*P)==0
    assert S.expand((1-3*t+12*t**2)/2-S.Rational(13,32)-3*(8*t-1)**2/32)==0
    k=(1-t**2)*(1+3*t**2)/8
    for i,j in combinations(range(3),2):
        assert S.factor(H[i,j].subs(dict.fromkeys(v,t))+k)==0
        assert S.factor(H[i,j].subs({v[i]:1,v[j]:1})-(1-v[3-i-j])**2/4)==0
    assert S.integrate(3*k,(t,-1,1))==S.Rational(4,5)
    assert S.factor(k-S.Rational(1,6))==-(3*t**2-1)**2/24
    for s in signs:
        h=S.hessian(penalty(s),v)
        f=[(1-a*b)/2 for a,b in zip(s,v)]
        for i,j in combinations(range(3),2):
            assert S.expand(h[i,j]-s[i]*s[j]*f[i]*f[j]*f[3-i-j]**2)==0
        for a in signs:
            assert penalty(s).subs(dict(zip(v,a)))==int(all(c!=d for c,d in zip(s,a)))
    assert S.factor(A.subs({x:t,y:t,z:t})-24*k)==0
    # The signed aggregate is essential. Check the full incidence count.
    assert sum(abs(sum(s))==1 for s in signs)==6
    assert S.expand(E-3*S.prod(1+a*a for a in v)/32+(x*y+x*z+y*z+x*y*z*(x+y+z))/8)==0
    return dict(diagonal="4/5",peak="1/6",variance_coefficient="13/32")

def probability_check():
    # Rational certificates via log x = 2 atanh((x-1)/(x+1)).
    def log_bounds(x):
        t=(x-1)/(x+1)
        s=2*sum(t**(2*i+1)/(2*i+1) for i in range(100))
        return s,s+2*t**201/(201*(1-t**2))
    lo,hi=log_bounds(Fraction(2))
    entropy=log_bounds(Fraction(100))[1]/100+99*log_bounds(Fraction(100,99))[1]/100
    assert entropy<lo/10
    assert Fraction(199,200)**1000<Fraction(1,100)
    # Positive Taylor terms bound exp(2) from below.
    e2=sum(Fraction(2**j,S.factorial(j)) for j in range(12))
    bound=hi+entropy+Fraction(1,50)-Fraction(4,5)*lo*Fraction(199,100)*(1-1/e2)
    assert bound< -Fraction(18,100)
    return dict(entropy_upper=float(entropy),pair_exponent_upper=float(bound))

def shortest(violations,peak):
    n=(len(violations)-1).bit_length()
    target=(1<<n)-1
    best=[10**9]*(1<<n)
    best[0]=0
    frontier=[(0,0)]
    while frontier:
        d,x=heappop(frontier)
        if d!=best[x]:
            continue
        if x==target:
            return d
        for j in range(n):
            y=x^(1<<j)
            # For a single flip the sets of violated clauses on the
            # two sides need not be nested. Use their actual union.
            a,b=violations[x],violations[y]
            w=max(d,a.bit_count(),b.bit_count()) if peak else d+(a|b).bit_count()
            if w<best[y]:
                best[y]=w
                heappush(frontier,(w,y))
    raise AssertionError("disconnected Boolean cube")

def example(G,name):
    edges=list(G.edges())
    n=len(edges)
    triples=[tuple(i for i,e in enumerate(edges) if v in e) for v in G]
    assert all(len(e)==3 for e in triples)
    assert all(sum(i in e for e in triples)==2 for i in range(n))
    clauses=[tuple((i,a) for i,a in zip(e,s)) for e in triples
             for s in product((-1,1),repeat=3) if abs(sum(s))==1]
    assert len(clauses)==4*n and len(set(clauses))==len(clauses)
    masks=[]
    for clause in clauses:
        pos=sum(1<<i for i,a in clause if a==1)
        neg=sum(1<<i for i,a in clause if a==-1)
        masks.append((pos,neg))
    violations=[sum(1<<i for i,(p,q) in enumerate(masks) if not (x&p) and x&q==q)
                for x in range(1<<n)]
    assert [i for i,v in enumerate(violations) if not v]==[0,(1<<n)-1]
    B=S.Matrix([[int(v in e) for e in edges] for v in G])
    L=6*S.eye(n)-B.T*B
    assert B*B.T==3*S.eye(len(G))+S.Matrix(nx.to_numpy_array(G,dtype=int))
    assert L*S.ones(n,1)==S.zeros(n,1)
    assert tpoly(L)==S.expand(tpoly(6*S.eye(len(G))-B*B.T)*(S.Symbol('z')-6)**(n-len(G)))
    w,b=shortest(violations,False),shortest(violations,True)
    return dict(name=name,n=n,clauses=len(clauses),W=w,peak=b,
                edges=[list(x) for x in edges],line_laplacian=str(S.factor(tpoly(L))))

def tpoly(M):
    return S.expand(M.charpoly(S.Symbol('z')).as_expr())

def prism_check():
    for L in range(3,40):
        order=[(i,j) for i in range(L) for j in range(3)]
        triples=[{(i,2),(i,j),((i-1)%L,j)} for i in range(L) for j in range(2)]
        done=set()
        for e in order:
            active=sum(bool(t&done) and bool(t-done) or e in t for t in triples)
            assert active<=6
            done.add(e)
    return "L=3 through 39; at most six active triples"

if __name__=='__main__':
    print(json.dumps(dict(symbolic=symbolic(),probability=probability_check(),prism=prism_check(),
        examples=[example(nx.circular_ladder_graph(5),"pentagonal prism"),
                  example(nx.petersen_graph(),"Petersen")]),indent=2))
