import sys, numpy as np, math
from pathlib import Path
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
import e03_potential as P, e03b_sectors as B, e03f_cs as C
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
root=Path(__file__).resolve().parents[3]; rng=np.random.default_rng(5)
def qmul(a,b):
    a0,a1,a2,a3=a; b0,b1,b2,b3=b
    return np.array([a0*b0-a1*b1-a2*b2-a3*b3, a0*b1+a1*b0+a2*b3-a3*b2, a0*b2-a1*b3+a2*b0+a3*b1, a0*b3+a1*b2-a2*b1+a3*b0])
qc=lambda a: a*np.array([1,-1,-1,-1])
S=B.Sectors(root, js=(12,), n_xi=50, n_u=13)
R=P.rho(12)
g=rng.normal(size=4); g/=np.linalg.norm(g)
O=np.zeros((3,3))
for i in range(3):
    e=np.zeros(4); e[i+1]=1; v=qmul(qmul(qc(g),e),g); O[:,i]=v[1:]
hxg=np.real(S.g[12]@P.rep(g,R)@S.wr[12])
T=hxg.T@(S.W[:,None]*S.h[12])   # h_r(xg) = sum_r' T[r,r'] h_r'(x)
print("closure of span under right translation:",np.abs(hxg-S.h[12]@T.T).max())
y=0.3*rng.normal(size=S.n); M,psi=S.split(y)
Mp=O.T@M; psip=np.einsum('ji,jcr,rs->ics',O,psi[12],T)
y2=np.concatenate([Mp.ravel(),psip.ravel()])
print("isometry x->xg: dE",S.energy_grad(y2)[0]-S.energy_grad(y)[0],"dCS",C.cs(S,y2)-C.cs(S,y), "E",S.energy_grad(y)[0])
# CS metric independence: same 1-form at t: frame comps A(E_i)=A(X_i)/s_i
t=1.7; s=np.sqrt([t,1,1])
# at t, code's A_i = 2 M_i/s_i + a_i ; want A(X_i)/s_i: M unchanged, psi_i -> psi_i/s_i
psit={12:psi[12]/s[:,None,None]}; yt=np.concatenate([M.ravel(),psit[12].ravel()])
A1,_,_=S.fields(y,1.0); At,_,_=S.fields(yt,t); print("field check",np.abs(At*s[None,:,None]-A1).max())
o1=C.omega_avg(S,y,1.0); ot=C.omega_avg(S,yt,t)
print("omega_avg t=1",o1,"t=1.7",ot,"ratio",ot/o1,"1/sqrt(t)",1/math.sqrt(t))
# commutator convergence
u=S.u[12];Wr=S.wr[12]
hf=lambda x: np.real(u.conj()@P.rep(x,R)@Wr)
x=rng.normal(size=4);x/=np.linalg.norm(x)
def qexp(t,k):
    e=np.zeros(4); e[0]=math.cos(t); e[k+1]=math.sin(t); return e
for s_ in [1e-3,3e-4,1e-4]:
    d=(hf(qmul(qmul(x,qexp(s_,0)),qexp(s_,1)))-hf(qmul(qmul(x,qexp(s_,1)),qexp(s_,0))))/s_**2
    ref=2*np.real(u.conj()@P.rep(x,R)@R[2]@Wr)
    print("s",s_,"rel err",np.abs(d-ref).max()/np.abs(ref).max())
# j=20 free spectrum
S20=B.Sectors(root, js=(20,), n_xi=82, n_u=21)
ev=np.linalg.eigvalsh(S20.hessian_sector(20,np.zeros((3,3)),1.0))
print("j=20 free:",list(zip(*np.unique(np.round(ev,7),return_counts=True))),"expect 0x63,400x57,484x69")
