import sys, numpy as np, math
from pathlib import Path
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
import e03_potential as P, e03b_sectors as B, e03f_cs as C
root=Path(__file__).resolve().parents[3]; rng=np.random.default_rng(2)
S=B.Sectors(root, js=(12,), n_xi=50, n_u=13)
print("wsum",S.W.sum(),"orth",S.orthonormality())
# homogeneous potential + CS calibration
for lam in [0,0.5,1,1.5,2,2.7]:
    y=np.zeros(S.n); y[:9]=(lam/2*np.eye(3)).ravel()
    E=S.energy_grad(y)[0]
    print("lam",lam,"E",E,"(3/2)(l^2-2l)^2",1.5*(lam**2-2*lam)**2,"CS*120",120*C.cs(S,y))
# free spectrum
for t in [1.0]:
    H=S.hessian_sector(12,np.zeros((3,3)),t)
    ev=np.linalg.eigvalsh(H); vals,cnt=np.unique(np.round(ev,8),return_counts=True); print("free spectrum j=12:",list(zip(vals,cnt)))
S12=P.Sector12(root)
ev=np.linalg.eigvalsh(P.hessian_sector12(S12,np.zeros((3,3)),1.0)); print("hessian_sector12 free:",list(zip(*np.unique(np.round(ev,8),return_counts=True))))
# Hessian at sphaleron lam=1: expect >= 3*13 zero modes (gauge) 
ev=np.linalg.eigvalsh(S.hessian_sector(12,0.5*np.eye(3),1.0)); print("sphaleron j12 hessian zero count",(abs(ev)<1e-8).sum(),"min",ev.min(), "neg count",(ev<-1e-8).sum())
ev=np.linalg.eigvalsh(S.hessian_sector(12,1.0*np.eye(3),1.0)); print("lam=2 flat zero count",(abs(ev)<1e-8).sum(),"min",ev.min())
# gradient FD, generic y and t
for t in [1.0,1.7]:
    y=0.3*rng.normal(size=S.n)
    E,g=S.energy_grad(y,t)
    fd=np.zeros(S.n); h=1e-5
    for i in range(S.n):
        e=np.zeros(S.n); e[i]=h
        fd[i]=(S.energy_grad(y+e,t)[0]-S.energy_grad(y-e,t)[0])/(2*h)
    print("t",t,"grad rel err",np.abs(fd-g).max()/np.abs(g).max())
    # Hessian FD at homogeneous generic M
    M=rng.normal(size=(3,3))*0.4
    Hh=S.hessian_sector(12,M,t)
    y0=np.zeros(S.n); y0[:9]=M.ravel()
    idx=rng.choice(117,6,replace=False)
    err=0
    for i in idx:
        e=np.zeros(S.n); e[9+i]=1e-5
        col=(S.energy_grad(y0+e,t)[1]-S.energy_grad(y0-e,t)[1])/(2e-5)
        err=max(err,np.abs(col[9:]-Hh[:,i]).max())
    print("t",t,"Hessian vs FD grad max err",err,"scale",np.abs(Hh).max())
    E12=P.hessian_sector12(S12,M,t); print("  hessian_sector12 vs hessian_sector diff",np.abs(E12-Hh).max())
# CS variation identity at t=1
y=0.3*rng.normal(size=S.n); b=rng.normal(size=S.n)
tau=1e-5
dcs=(C.cs(S,y+tau*b)-C.cs(S,y-tau*b))/(2*tau)
A,dA,s=S.fields(y,1.0); bA,bdA,_=S.fields(b,1.0)
bA=bA-np.broadcast_to(0,bA.shape)  # includes background part of b
pred=0
for (i,j,k) in [(0,1,2),(1,2,0),(2,0,1)]:
    F=dA[:,j,k]-dA[:,k,j]+np.cross(A[:,j],A[:,k])-2*s[i]/(s[j]*s[k])*A[:,i]
    pred+=2*(S.W*(bA[:,i]*F).sum(-1)).sum()
print("dCS/dtau",dcs,"-(1/960)<eps b.F>",-pred/960,"ratio",dcs/(-pred/960))
# CS gauge (constant colour rotation) and isometry invariance; energy colour rotation
from scipy.spatial.transform import Rotation
O=Rotation.random(random_state=3).as_matrix()
M,psi=S.split(y); y2=np.concatenate([(M@O.T).ravel(), np.einsum('icr,dc->idr',psi[12],O).ravel()])
print("colour rot: dE",S.energy_grad(y2)[0]-S.energy_grad(y)[0],"dCS",C.cs(S,y2)-C.cs(S,y))
