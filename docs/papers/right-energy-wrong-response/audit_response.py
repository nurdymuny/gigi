"""Post-registered independent construction and exact j=2 enclosure.

Does not import either registered builder and never rewrites its receipts.
"""
import itertools
import json
import math
from pathlib import Path
import numpy as np
import scipy.linalg as la
import sympy as sp


ROOT = Path(__file__).resolve().parent
I3 = np.eye(3)


def cross(v):
    x, y, z = v
    return np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])


def spin(j):
    # Cyclic order (z,x,y); unitary change from the registered (x,y,z).
    L = np.zeros((j+1,j+1),complex)
    for k in range(j):
        L[k,k+1] = math.sqrt((k+1)*(j-k))
    return [-1j*np.diag(np.arange(j,-j-1,-2)), -1j*(L+L.T), L.T-L]


def assemble(t,x,y,j,exact=False):
    if exact:
        e = sp.eye(3)
        def cp(v):
            a,b,c=v
            return sp.Matrix([[0,-c,b],[c,0,-a],[-b,a,0]])
        assert j==2
        rho=[2*cp(e[:,i]) for i in range(3)]
        kron=sp.kronecker_product
        eye=sp.eye
        zero=sp.zeros
        adj=lambda a:a.T
        root=sp.sqrt(t)
        hs=sp.Matrix.hstack
        vs=sp.Matrix.vstack
    else:
        e=I3
        cp=cross
        rho=spin(j)
        kron=np.kron
        eye=np.eye
        zero=lambda n,m:np.zeros((n,m),complex)
        adj=lambda a:a.conj().T
        root=math.sqrt(t)
        hs=np.hstack
        vs=np.vstack
        # NumPy stacking functions take a single sequence.
        hs=lambda *a:np.hstack(a)
        vs=lambda *a:np.vstack(a)
    n=j+1
    d=3*n
    A=[x*e[:,0],y*e[:,1],y*e[:,2]]
    Aop=[cp(a) for a in A]
    D=[kron(eye(3),r/s)+kron(c,eye(n)) for r,s,c in zip(rho,[root,1,1],Aop)]
    G=vs(*D)
    H=zero(3*d,3*d)
    for i,k,l,coeff in ((0,1,2,2/root),(1,2,0,2*root),(2,0,1,2/root)):
        blocks=[zero(d,d) for _ in range(3)]
        blocks[k]=D[i]
        blocks[i]=-D[k]
        blocks[l]=-coeff*eye(d)
        curv=hs(*blocks)
        H+=adj(curv)*curv if exact else adj(curv)@curv
        if exact:
            H=sp.Matrix(H)
        F=(Aop[i]*A[k] if exact else Aop[i]@A[k])-coeff*A[l]
        # <F,[a_i,a_k]> = -a_i^T ad(F) a_k.
        off=-kron(cp(F),eye(n))
        H[i*d:(i+1)*d,k*d:(k+1)*d]+=off
        H[k*d:(k+1)*d,i*d:(i+1)*d]+=adj(off)
    return H,G


def exact_psd(A):
    """Rational congruence elimination, including zero pivots."""
    A=sp.Matrix(A)
    pivots=[]
    while A.rows:
        if any(A[i,i]<0 for i in range(A.rows)):
            return False,pivots
        choices=[i for i in range(A.rows) if A[i,i]>0]
        if not choices:
            return A==sp.zeros(A.rows),pivots
        k=choices[0]
        ix=[i for i in range(A.rows) if i!=k]
        p=A[k,k]
        pivots.append(str(p))
        v=A.extract(ix,[k])
        A=A.extract(ix,ix)-v*v.T/p
    return True,pivots


def witness():
    t,x,y,j=sp.Integer(9),-sp.Rational(3,2),sp.Rational(1,2),2
    H,G=assemble(t,x,y,j,True)
    lam=(x+sp.Rational(j+2,3))**2+6*x-y*y
    mu=lam-1
    A=H+G*G.T
    F=A-lam*sp.eye(A.rows)
    floor,pivots=exact_psd(F)
    assert floor and F.rows-len(pivots)==2
    assert all(G.T*v==sp.zeros(G.cols,1) for v in F.nullspace())
    P=sp.Matrix.hstack(*G.T.nullspace())
    Q=G
    T=P.T*(H-mu*sp.eye(H.rows))*P
    C=P.T*H*Q
    D=Q.T*(A-mu*sp.eye(H.rows))*Q
    N=C.T*T.inv()*C
    lo,hi=sp.Rational("1.53058104"),sp.Rational("1.53058105")
    low,lp=exact_psd(D-(1+lo)/lo*N)
    high,hp=exact_psd(D-(1+hi)/hi*N)
    assert not low and high
    # Choose a rational physical load by rounding a numerical extremizer,
    # then applying the exact orthogonal projector. No arbitrary eigenvector
    # or basis convention is needed to replay the two rational work values.
    Pn=np.array(P,float)
    Tn=np.array(T,float)
    R=np.array(A-mu*sp.eye(H.rows),float)
    U=Pn.T@la.solve(R,Pn,assume_a="pos")
    gram=Pn.T@Pn
    invT=la.solve(Tn,np.eye(T.rows),assume_a="pos")
    # load in form P(P*P)^(-1)b, hence P^*load = b.
    _,V=la.eigh(la.solve(gram,U)@la.solve(gram,np.eye(gram.shape[0])),invT)
    b=sp.Matrix([sp.Rational(int(round(1e8*v)),10**8) for v in V[:,-1]])
    load=P*(P.T*P).inv()*b
    assert G.T*load==sp.zeros(G.cols,1)
    w0=(b.T*T.inv()*b)[0]
    w1=(load.T*(A-mu*sp.eye(H.rows)).inv()*load)[0]
    excess=w1/w0-1
    assert lo<excess<hi
    norm2=load.dot(load)
    return dict(case=["9","-3/2","1/2",2],floor=str(lam),shift=str(mu),
        exact_floor_psd_rank=len(pivots),dimension=A.rows,
        exact_max_relative_excess=[str(lo),str(hi)],
        lower_psd=low,upper_psd=high,upper_positive_pivots=hp,
        physical_load=[str(v) for v in load],load_norm_squared=str(norm2),
        work_slice=str(w0),work_penalty=str(w1),load_excess=str(excess),
        normalized_work_slice=float(w0/norm2),normalized_work_penalty=float(w1/norm2),
        normalized_load=[float(v/sp.sqrt(norm2)) for v in load])


def run():
    saved=json.loads((ROOT/"numeric.json").read_text())
    # Support the archived ledger's actual top-level structure.
    rec=[]
    for t,x,y,j in itertools.product((4,9),(-3,-2,-1.5),(.5,1.5,3),(0,2,4,8,12)):
        H,G=assemble(t,x,y,j)
        d=G.shape[1]
        Q,R=la.qr(G,mode="full")
        assert np.min(np.abs(np.diag(R[:d,:])))>1e-9
        P=Q[:,d:]
        lam=(x+(j+2)/math.sqrt(t))**2+2*math.sqrt(t)*x-y*y
        mu=lam-1
        S=P.conj().T@H@P
        T=S-mu*np.eye(S.shape[0])
        ref=la.solve(T,np.eye(T.shape[0]),assume_a="pos")
        rows=[]
        for alpha in (.25,1,4,16,64,256):
            K=H+alpha*G@G.conj().T
            eig=la.eigvalsh(K)
            if eig[0]<=mu:
                rows.append(dict(alpha=alpha,admissible=False))
                continue
            direct=P.conj().T@la.solve(K-mu*np.eye(K.shape[0]),P,assume_a="pos")
            val=float(la.eigvalsh(direct,ref)[-1]-1)
            rows.append(dict(alpha=alpha,admissible=True,excess=val,
                             floor=float(eig[0]),shifted_min=float(eig[0]-mu)))
        rec.append(dict(t=t,x=x,y=y,j=j,slice_floor=float(la.eigvalsh(S)[0]),weights=rows))
    assert len(saved)==len(rec)==90
    diffs=[]
    for b in rec:
        t,x,y,j=(b[k] for k in ("t","x","y","j"))
        key=f"t={t},x={sp.Rational(x)},y={sp.Rational(y)},j={j}"
        a=saved[key]
        for u,v in zip(a["weights"],b["weights"]):
            assert u["admissible"]==v["admissible"]
            if v["admissible"]:
                diffs.append(abs(u["direct_excess"]-v["excess"]))
    assert max(diffs)<1e-9
    w=witness()
    out=dict(cases=rec,max_excess_difference=max(diffs),exact_sampled_maximum_case=w)
    (ROOT/"independent-audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in out.items() if k!="cases"},indent=2))


if __name__=="__main__":
    run()
