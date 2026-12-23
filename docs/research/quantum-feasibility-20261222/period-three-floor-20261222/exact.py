"""Exact local kernel equations and spin-sector pencil, no floating spectra."""
from itertools import combinations,product
from fractions import Fraction as F
import sympy as sp

PRIMES=(1000003,1000033)


def basis(n,k):return sorted(sum(1<<j for j in c) for c in combinations(range(n),k))


def rows(n,k,x):
    states=basis(n,k);index={b:i for i,b in enumerate(states)};out=[]
    for i in range(n):
        tri=[i,(i+1)%n,(i+2)%n];mask=sum(1<<j for j in tri)
        outside=[j for j in range(n) if j not in tri];a,b=x[i],x[(i+1)%n]
        for count in (1,2):
            if not 0<=k-count<=len(outside):continue
            for c in combinations(outside,k-count):
                fixed=sum(1<<j for j in c)
                bits=[1<<j if count==1 else mask^(1<<j) for j in tri]
                out.append({index[fixed|bit]:v for bit,v in zip(bits,(b,-a-b,a))})
    return states,out


def echelon(rows,p=None):
    piv={}
    for src in rows:
        r={i:(int(v)%p if p else F(v)) for i,v in src.items() if v}
        while r:
            i=min(r);a=r[i]
            if not a:r.pop(i);continue
            if i not in piv:
                inv=pow(a,-1,p) if p else 1/a
                piv[i]={j:(v*inv%p if p else v*inv) for j,v in r.items() if v};break
            for j,v in piv[i].items():
                z=r.get(j,0)-a*v
                if p:z%=p
                if z:r[j]=z
                else:r.pop(j,None)
    return piv


def null_basis(piv,d):
    out=[]
    for j in range(d):
        if j in piv:continue
        v=[F(0)]*d;v[j]=F(1)
        for i,r in sorted(piv.items(),reverse=True):v[i]=-sum(a*v[k] for k,a in r.items() if k!=i)
        out.append(v)
    return out


def raising(n,k,states):
    low=basis(n,k-1) if k else [];ix={b:i for i,b in enumerate(low)}
    A=sp.zeros(len(low),len(states))
    for j,b in enumerate(states):
        for i in range(n):
            if b>>i&1:A[ix[b^(1<<i)],j]=1
    return A


def swap(b,a,c):return b^((1<<a)|(1<<c)) if ((b>>a)^(b>>c))&1 else b


def shifted_action(n,states,v,a,t):
    ix={b:i for i,b in enumerate(states)};out=[F(0)]*len(states)
    for j,b in enumerate(states):
        for i in range(n):
            out[j]+=2*a[i]*(v[j]-v[ix[swap(b,i,(i+1)%n)]])
            out[j]-=2*t*(v[j]-v[ix[swap(b,i,(i+2)%n)]])
    return out


def kernel(n,x,a,t):
    k=n//2;states,R=rows(n,k,x);d=len(states)
    ranks=[len(echelon(R,p)) for p in PRIMES]
    if min(ranks)==d-1:V=[[F(1)]*d]
    else:V=null_basis(echelon(R),d)
    assert len(V)+max(ranks)==d
    for v in V:
        assert all(sum(v[j]*c for j,c in row.items())==0 for row in R)
        assert not any(shifted_action(n,states,v,a,t))
    W=sp.Matrix([[sp.Rational(v[j].numerator,v[j].denominator) for v in V] for j in range(d)])
    A=raising(n,k,states);Y=A*W
    # All SU(2) ground multiplets contribute exactly one vector at M=0.
    G=W.T*W;K=Y.T*Y;casimir=G.inv()*K
    assert A.T*Y==W*casimir
    spins=[]
    for value,mult in casimir.eigenvals().items():
        s=next(s for s in range(k+1) if s*(s+1)==value);spins.extend([s]*mult)
    singlets=[]
    for v in Y.nullspace():singlets.append([str(z) for z in W*v])
    return dict(n=n,x=x,a=a,t=str(t),dimension=d,rows=len(R),ranks=ranks,
                null_basis=[[str(z) for z in v] for v in V],spins=sorted(spins),singlets=singlets)


def mg(n):
    states=basis(n,n//2);ix={b:i for i,b in enumerate(states)};out=[]
    for shift in (0,1):
        pairs=[((2*i+shift)%n,(2*i+1+shift)%n) for i in range(n//2)]
        v=[0]*len(states)
        for choose in product((0,1),repeat=n//2):v[ix[sum(1<<pair[b] for pair,b in zip(pairs,choose))]]=(-1)**sum(choose)
        # Actual H-E_MG = 3 sum triple spin-3/2 projectors.
        # 2 sum_{pair of triple} swap = 6 P_{3/2}; test each local action.
        for i in range(n):
            tri=(i,(i+1)%n,(i+2)%n)
            for j,b in enumerate(states):assert sum(v[ix[swap(b,a,c)]] for a,c in combinations(tri,2))==0
        assert all(z==0 for z in raising(n,n//2,states)*sp.Matrix(v))
        # H=-sum a O where a=-1, with t=1/2; E_ref=3n/2, E_MG=-3n/2.
        act=shifted_action(n,states,v,[-1]*n,F(1,2))
        assert act==[-3*n*z for z in v]
        out.append(v)
    assert sp.Matrix(out).rank()==2
    return dict(n=n,energy=str(F(-3*n,2)),witnesses=out)


def pencil(n,a):
    """Exact spin blocks in highest-weight subspaces and first zero roots."""
    t=sp.Symbol('t');out=[]
    for s in range(n//2):
        k=n//2-s;st=basis(n,k);d=len(st);ix={b:i for i,b in enumerate(st)}
        R=raising(n,k,st);B=sp.Matrix.hstack(*R.nullspace());assert B.cols>0
        A=sp.zeros(d);N=sp.zeros(d)
        for j,b in enumerate(st):
            for i in range(n):
                A[j,j]+=a[i];A[ix[swap(b,i,(i+1)%n)],j]-=a[i]
                N[j,j]+=1;N[ix[swap(b,i,(i+2)%n)],j]-=1
        assert A*B==B*(B.T*B).inv()*B.T*A*B and N*B==B*(B.T*B).inv()*B.T*N*B
        C=B.T*A*B;D=B.T*N*B
        # A>0 on all nonpolarized highest weights, since NN is connected.
        assert C.is_positive_definite and D.is_positive_semidefinite
        poly=sp.Poly((C-t*D).det(method="domain-ge"),t).clear_denoms()[1].primitive()[1]
        assert poly.eval(0)!=0
        ints=poly.intervals(eps=sp.Rational(1,10**8));assert len(ints)>0
        assert all(lo>0 for (lo,hi),mul in ints)
        assert sum(mul for _,mul in ints)==poly.degree()
        out.append(dict(spin=s,dimension=B.cols,coefficients=[str(c) for c in poly.all_coeffs()],
                        factor=str(sp.factor(poly.as_expr())),intervals=[[[str(lo),str(hi)],mul] for (lo,hi),mul in ints]))
    winner=min(out,key=lambda r:F(r['intervals'][0][0][0]));lo,hi=map(F,winner['intervals'][0][0])
    contenders=[r['spin'] for r in out if F(r['intervals'][0][0][0])<=hi]
    return dict(n=n,sectors=out,first_spin=contenders[0] if len(contenders)==1 else None,
                contenders=contenders,first_interval=[str(lo),str(hi)])
