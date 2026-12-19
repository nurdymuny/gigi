"""Selected Route B metric entries on exact rational spherical test cells.
Independent analytic reference: polynomial Dirichlet integrals; geometric-series
remainder for M1. These are synthetic cells, not V2w or an operator certificate.
"""
from quadrature import *
from itertools import combinations
import json
from pathlib import Path
L=sp.symbols('l0:4'); PAIRS=list(combinations(range(4),2)); TRIPLES=list(combinations(range(4),3))
DL=[sp.Matrix([-1,-1,-1]),sp.Matrix([1,0,0]),sp.Matrix([0,1,0]),sp.Matrix([0,0,1])]
WP=[L[i]*DL[j]-L[j]*DL[i] for i,j in PAIRS]
WF=[2*(L[i]*DL[j].cross(DL[k])+L[j]*DL[k].cross(DL[i])+L[k]*DL[i].cross(DL[j])) for i,j,k in TRIPLES]

def poly(expr):return {a:F(c) for a,c in sp.Poly(expr,*L).terms() if c}
def mul(p,q):
    out={}
    for a,c in p.items():
        for b,d in q.items():
            k=tuple(x+y for x,y in zip(a,b));out[k]=out.get(k,F(0))+c*d
    return out

def integ(p):return sum(c*exact_moment(a) for a,c in p.items())/6

def evaluate(p,l):return sum(prod(v**k for v,k in zip(l,a))*c for a,c in p.items())

def geom(t):
    t=sp.Rational(t);b=(1-t*t)/(1+t*t);c=2*t/(1+t*t)
    X=sp.Matrix([[1,0,0,0],[b,c,0,0],[b,0,c,0],[b,0,0,c]])
    assert all(X.row(i).dot(X.row(i))==1 for i in range(4))
    E=sp.Matrix.hstack(*[(X.row(i)-X.row(0)).T for i in (1,2,3)])
    Gam=E.T*E;D=abs(X.det());d2=D**2/Gam.det();x=X.T*sp.Matrix(L);z=E.T*x
    distances={(i,j):(X.row(i)-X.row(j)).dot(X.row(i)-X.row(j)) for i,j in PAIRS}
    h2=max(distances.values());q=sum(v*L[i]*L[j] for (i,j),v in distances.items());r2=1-q
    # r2 equals |x|^2 ON simplex; equality modulo sum(lambda)=1.
    assert sp.expand(x.dot(x)-(sum(L)**2-q))==0
    v=Gam.inv()*z;A=D*(Gam.inv()+v*v.T/d2);B=(r2*Gam-z*z.T)/D
    M1=poly(WP[0].dot(A*WP[0]));M2=poly(WF[0].dot(B*WF[0]))
    # choose nonzero curvature entry deterministically, no error-based selection
    I=poly(WF[0].dot(B*WP[0].cross(WP[1])))
    assert integ(I)!=0
    return F(h2),poly(q),M1,M2,I,X

def analytic_mass(P,q,h2,N=12):
    # q <= 3 h^2/8, |P| <= sum |coeff|; normalized simplex volume 1/6.
    rho=3*h2/8;assert rho<1
    cur=P;s=F(0)
    for j in range(N+1):
        s+=integ(cur)
        if j<N:cur=mul(cur,q)
    tail=sum(abs(c) for c in P.values())*rho**(N+1)/(6*(1-rho))
    return s,tail

def certified_eval(P,q,rule,bits):
    val=Ball.rational(0,bits)
    for l,w in rule:
        z=evaluate(P,l)
        if q is not None:z=z/(1-evaluate(q,l))
        val+=w*z
    return val/6

def float_eval(P,q,Ls,Ws):
    import numpy as np
    def ev(p):return sum(float(c)*np.prod(Ls**np.array(a),axis=1) for a,c in p.items())
    z=ev(P)
    if q is not None:z=z/(1-ev(q))
    return float(Ws@z/6)

def direct_binary64(X,Ls,Ws):
    # Same G, G^-1, sqrt(det G), Whitney definitions as routeB_m2c;
    # batched over quadrature points rather than the original accumulation loop.
    import numpy as np
    X=np.array(X.tolist(),dtype=float);E=(X[1:]-X[:1]).T;Gam=E.T@E
    x=Ls@X;r=np.linalg.norm(x,axis=1);c=(x/r[:,None])@E
    G=(Gam[None]-c[:,:,None]*c[:,None,:])/r[:,None,None]**2
    Gi=np.linalg.inv(G);sd=np.sqrt(np.linalg.det(G))
    dl=np.array([[-1.,-1.,-1.],[1.,0.,0.],[0.,1.,0.],[0.,0.,1.]])
    w0=Ls[:,0,None]*dl[1]-Ls[:,1,None]*dl[0]
    w1=Ls[:,0,None]*dl[2]-Ls[:,2,None]*dl[0]
    f0=2*(Ls[:,0,None]*np.cross(dl[1],dl[2])+Ls[:,1,None]*np.cross(dl[2],dl[0])+Ls[:,2,None]*np.cross(dl[0],dl[1]))
    return [float(Ws@(np.einsum('ni,nij,nj->n',w0,Gi,w0)*sd)/6),float(Ws@(np.einsum('ni,nij,nj->n',f0,G,f0)/sd)/6),float(Ws@(np.einsum('ni,nij,nj->n',f0,G,np.cross(w0,w1))/sd)/6)]

def run(bits=128):
    rule=certified_rule(bits);Ls,Ws=binary64_rule();out=[]
    for t in [F(1,4),F(1,8),F(1,16),F(1,32)]:
        h2,q,M1,M2,I,X=geom(t);direct=direct_binary64(X,Ls,Ws);row={'t':str(t),'h':float(h2)**.5,'entries':{}}
        for idx,(name,P,den) in enumerate([('M1_00',M1,q),('M2_00',M2,None),('I_0_0_1',I,None)]):
            mid,tail=analytic_mass(P,q,h2) if den is not None else (integ(P),F(0))
            Q=certified_eval(P,den,rule,bits);ref=Ball.rational(mid,bits);rad=Ball.rational(tail,bits).hi;ref=Ball(ref.lo-rad,ref.hi+rad,bits)
            err=Q-ref;scale=abs(mid)-tail;assert scale>0
            flo=float_eval(P,den,Ls,Ws)
            row['entries'][name]={'reference_mid':float(mid),'reference_tail_upper_rational':str(tail),'reference_tail_relative':float(tail/scale),'certified_ideal_rule_error_upper':float(err.abs_upper()/scale),'certified_ideal_rule_error_upper_rational':str(err.abs_upper()/scale),'certified_rule_interval_width_relative':float(Q.width()/scale),'binary64_simplified_error_vs_reference_mid':float(abs(F(flo)-mid)/abs(mid)),'binary64_direct_error_vs_reference_mid':float(abs(F(direct[idx])-mid)/abs(mid)), 'certified_ideal_rule_error_lower':float(max(F(0),F(err.lo,err.S),F(-err.hi,err.S))/(abs(mid)+tail)),'ideal_rule_interval_contains_exact_reference_mid':Q.contains(mid)}
        print(t,row['h'],{k:v['certified_ideal_rule_error_upper'] for k,v in row['entries'].items()},flush=True);out.append(row)
    return out
if __name__=='__main__':Path('metric_results.json').write_text(json.dumps(run(),indent=2)+'\n')
