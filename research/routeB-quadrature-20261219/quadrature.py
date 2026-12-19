"""Exact rational root isolation and outward dyadic interval quadrature; no repo imports."""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product, permutations
from math import factorial, prod
import sympy as sp
PERMS=list(permutations(range(4)))
def exact_moment(a): return F(6*prod(factorial(x) for x in a),factorial(sum(a)+3))
def beta(n,a): return F(factorial(n)*factorial(a),factorial(n+a+1))
@dataclass(frozen=True)
class Ball:
    lo:int; hi:int; bits:int
    @property
    def S(self): return 1<<self.bits
    @classmethod
    def rational(cls,x,bits):
        x=F(x)*(1<<bits);return cls(x.__floor__(),x.__ceil__(),bits)
    def cast(self,x):
        if isinstance(x,Ball):
            assert x.bits==self.bits;return x
        return Ball.rational(x,self.bits)
    def __add__(self,x):
        x=self.cast(x);return Ball(self.lo+x.lo,self.hi+x.hi,self.bits)
    __radd__=__add__
    def __neg__(self):return Ball(-self.hi,-self.lo,self.bits)
    def __sub__(self,x):return self+-self.cast(x)
    def __rsub__(self,x):return self.cast(x)+-self
    def __mul__(self,x):
        x=self.cast(x);v=[a*b for a in (self.lo,self.hi) for b in (x.lo,x.hi)]
        return Ball(min(v)//self.S,-((-max(v))//self.S),self.bits)
    __rmul__=__mul__
    def __truediv__(self,x):
        x=self.cast(x)
        if x.lo<=0<=x.hi:raise ZeroDivisionError('interval crosses zero')
        v=[F(a*self.S,b) for a in (self.lo,self.hi) for b in (x.lo,x.hi)]
        return Ball(min(v).__floor__(),max(v).__ceil__(),self.bits)
    def __pow__(self,n):
        assert n>=0;r=self.cast(1);x=self
        while n:
            if n&1:r=r*x
            n//=2
            if n:x=x*x
        return r
    def contains(self,x):return self.lo<=F(x)*self.S<=self.hi
    def abs_upper(self):return F(max(abs(self.lo),abs(self.hi)),self.S)
    def width(self):return F(self.hi-self.lo,self.S)
    def midpoint(self):return F(self.lo+self.hi,2*self.S)

def gauss(a,bits,n=4):
    """Weight (1-t)^a on [0,1]; monic orthogonal polynomial via exact moments."""
    t=sp.Symbol('t');m=[sp.Rational(beta(k,a).numerator,beta(k,a).denominator) for k in range(2*n+1)]
    c=sp.Matrix(n,n,lambda i,j:m[i+j]).inv()*sp.Matrix([-m[n+i] for i in range(n)])
    p=sp.Poly(t**n+sum(c[j]*t**j for j in range(n)),t,domain=sp.QQ)
    assert all(sum(p.nth(j)*m[j+i] for j in range(n+1))==0 for i in range(n))
    brackets=p.intervals(eps=sp.Rational(1,2**(bits+8)));assert len(brackets)==n
    roots=[]
    for (l,r),mult in brackets:
        assert mult==1 and 0<l<=r<1
        assert p.eval(l)*p.eval(r)<=0
        roots.append(Ball(Ball.rational(F(l),bits).lo,Ball.rational(F(r),bits).hi,bits))
    assert all(x.hi<y.lo for x,y in zip(roots,roots[1:]))
    weights=[]
    for i,x in enumerate(roots):
        pol=[x.cast(1)];den=x.cast(1)
        for j,y in enumerate(roots):
            if i==j:continue
            q=[x.cast(0)]*(len(pol)+1)
            for k,v in enumerate(pol):q[k]=q[k]-v*y;q[k+1]=q[k+1]+v
            pol=q;den=den*(x-y)
        w=sum(v*beta(k,a) for k,v in enumerate(pol))/den
        assert w.lo>0;weights.append(w)
    assert sum(weights).contains(beta(0,a))
    return roots,weights

def certified_rule(bits=128):
    r=[gauss(a,bits) for a in (2,1,0)];base=[]
    for i,j,k in product(range(4),repeat=3):
        x,y,z=[r[q][0][v] for q,v in enumerate((i,j,k))]
        w=r[0][1][i]*r[1][1][j]*r[2][1][k]/4
        l=((1-x)*(1-y)*(1-z),x,(1-x)*y,(1-x)*(1-y)*z)
        assert all(v.lo>0 for v in l) and sum(l).contains(1) and w.lo>0
        base.append((l,w))
    return [(tuple(l[i] for i in p),w) for p in PERMS for l,w in base]

def binary64_rule():
    """Same operations and order as pinned routeB_m2c.py symmetric_rule(4)."""
    import numpy as np
    from scipy.special import roots_jacobi,roots_legendre
    n=4;x1,w1=roots_jacobi(n,2,0);x2,w2=roots_jacobi(n,1,0);x3,w3=roots_legendre(n)
    t1,t2,t3=(1+x1)/2,(1+x2)/2,(1+x3)/2;w1,w2,w3=w1/8,w2/4,w3/2
    L,W=[],[]
    for a,b,c in product(range(n),repeat=3):
        l1=t1[a];l2=t2[b]*(1-t1[a]);l3=t3[c]*(1-t1[a])*(1-t2[b])
        L.append([1-l1-l2-l3,l1,l2,l3]);W.append(6*w1[a]*w2[b]*w3[c])
    L,W=np.array(L),np.array(W)
    return np.concatenate([L[:,list(p)] for p in PERMS]),np.concatenate([W/24 for _ in PERMS])

def partitions(d):return [a for a in product(range(d+1),repeat=4) if sum(a)==d and tuple(sorted(a,reverse=True))==a]
def audit_binary(maxdegree=9):
    L,W=binary64_rule();assert len(W)==1536 and min(W)>0
    rows=[tuple(F(float(x)) for x in l)+(F(float(w)),) for l,w in zip(L,W)]
    from collections import Counter
    ref=Counter(rows);assert all(Counter(tuple(l[i] for i in p)+(l[4],) for l in rows)==ref for p in PERMS)
    K=max(v.denominator.bit_length()-1 for row in rows for v in row);S=1<<K
    ints=[[int(v*S) for v in row] for row in rows];pw=[[[x**j for j in range(maxdegree+1)] for x in row[:4]] for row in ints]
    return [max(abs(F(sum(row[4]*prod(pw[i][j][a[j]] for j in range(4)) for i,row in enumerate(ints)),S**(d+1))/exact_moment(a)-1) for a in partitions(d)) for d in range(maxdegree+1)]
def audit_certified(bits=128,maxdegree=9):
    base=certified_rule(bits)[:64];pw=[[[x**j for j in range(maxdegree+1)] for x in l] for l,w in base];out=[]
    for d in range(maxdegree+1):
        worst=F(0);width=F(0);covered=True
        for a in partitions(d):
            q=Ball.rational(0,bits)
            for al in permutations(a):
                q+=sum(w*prod(pw[i][j][al[j]] for j in range(4)) for i,(l,w) in enumerate(base))
            ref=exact_moment(a);rel=q/ref-1;worst=max(worst,rel.abs_upper());width=max(width,rel.width());covered &= q.contains(ref)
        out.append((worst,width,covered))
    return out
if __name__=='__main__':
    import argparse,json,platform,time,numpy,scipy
    p=argparse.ArgumentParser();p.add_argument('--bits',nargs='+',type=int,default=[64,96,128]);p.add_argument('--out',default='results.json');args=p.parse_args()
    t=time.perf_counter();b=audit_binary();result={'environment':dict(python=platform.python_version(),numpy=numpy.__version__,scipy=scipy.__version__,sympy=sp.__version__),'binary64':[float(x) for x in b],'binary64_exact':[str(x) for x in b],'certified':{}}
    for bits in args.bits:
        a=audit_certified(bits);result['certified'][bits]=[dict(degree=d,relative_error_upper=float(e),relative_interval_width=float(w),all_exact_references_contained=c,upper_rational=str(e),width_rational=str(w)) for d,(e,w,c) in enumerate(a)];print(bits,'max bound through degree 7',float(max(x[0] for x in a[:8])),flush=True)
    result['seconds']=time.perf_counter()-t
    with open(args.out,'w') as f:json.dump(result,f,indent=2)
