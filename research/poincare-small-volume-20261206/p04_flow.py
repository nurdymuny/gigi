"""P0.4: ASD flow from alpha to theta inside the left-invariant family on 2I\S^3_t.
Conventions: frame e_a=-i sigma_a, [e_a,e_b]=2 eps e_c; A = M_{ia} theta^i e_a; metric g_t=diag(t,1,1) in theta.
F coefficient of theta^i^theta^j (i<j):  2[-eps_ijk M_kc + eps_abc M_ia M_jb]  (colour index c).
Standard action S=(1/4g^2)int F^a F^a with hermitian generators T=sigma/2: A_herm = 2*M-coefficients, so
S*g^2 = 2*vol*int dtau [ sum_k Mdot_k^2/g_kk + sum_{i<j} F_ij^2/(g_ii g_jj) ],   vol = sqrt(t)*2pi^2/120.
ASD/SD in temporal gauge, orthonormal comps: Mdot_ka/sqrt(g_kk) = s * F_ij,a/sqrt(g_ii g_jj), (k,i,j) cyclic."""
import numpy as np
from scipy.integrate import solve_ivp
eps=np.zeros((3,3,3))
for i,j,k in [(0,1,2),(1,2,0),(2,0,1)]: eps[i,j,k]=1; eps[j,i,k]=-1
def Fij(M):  # F[i,j,c] full antisymmetric coefficient (for i<j it's the theta^i^theta^j coefficient)
    return 2*(-np.einsum('ijk,kc->ijc',eps,M)+np.einsum('abc,ia,jb->ijc',eps,M,M))
def rhs(M,t,s):
    g=np.array([t,1,1.]); F=Fij(M); Md=np.zeros((3,3))
    for k,i,j in [(0,1,2),(1,2,0),(2,0,1)]:
        Md[k]=s*np.sqrt(g[k])*F[i,j]/np.sqrt(g[i]*g[j])
    return Md
def lagr(M,Md,t):
    g=np.array([t,1,1.]); F=Fij(M)
    el=sum((Md[k]**2).sum()/g[k] for k in range(3))
    mg=sum((F[i,j]**2).sum()/(g[i]*g[j]) for i,j in [(0,1),(1,2),(0,2)])
    return el,mg
# flatness set check: F=0 at M=0 and M in SO(3)
from scipy.spatial.transform import Rotation as Rot
Q=Rot.random(random_state=1).as_matrix()
print("F(0)=",abs(Fij(np.zeros((3,3)))).max()," F(1)=",abs(Fij(np.eye(3))).max()," F(Q)=",abs(Fij(Q)).max()," F(-1)=",abs(Fij(-np.eye(3))).max())
target=8*np.pi**2/120
rows=[]
for t in [0.4,0.4822,0.6,1.0,1.5,2.0,2.1117,2.5,3.0,10.0]:
    best=None
    for s in (+1,-1):
        # unstable direction of the flow at M=1 within diag(a,b,b)
        f=lambda v: rhs(np.diag([v[0],v[1],v[1]]),t,s)
        J=np.zeros((2,2)); h=1e-7
        for c in range(2):
            dv=np.zeros(2); dv[c]=h
            fp=f(np.array([1,1.])+dv); fm=f(np.array([1,1.])-dv)
            J[:,c]=[(fp[0,0]-fm[0,0])/(2*h),(fp[1,1]-fm[1,1])/(2*h)]
        ev,V=np.linalg.eig(J); kk=np.argmax(ev.real)
        if ev[kk].real<=0: continue
        v=V[:,kk].real; v=-v if v[0]>0 else v   # inner branch: a,b<1
        M0=np.eye(3)+1e-9*np.diag([v[0],v[1],v[1]])/np.linalg.norm(v)
        def ode(tau,y): return rhs(y.reshape(3,3),t,s).ravel()
        def ev_end(tau,y): return np.abs(y).max()-1e-10
        ev_end.terminal=True
        sol=solve_ivp(ode,[0,400],M0.ravel(),method='DOP853',rtol=1e-13,atol=1e-16,dense_output=True,events=ev_end)
        Mend=sol.y[:,-1].reshape(3,3)
        # action
        taus=np.linspace(0,sol.t[-1],200001); S=0; Ys=sol.sol(taus)
        el=np.array([lagr(Ys[:,n].reshape(3,3),rhs(Ys[:,n].reshape(3,3),t,s),t) for n in range(0,200001)])
        vol=np.sqrt(t)*2*np.pi**2/120
        from scipy.integrate import simpson
        S=2*vol*simpson(el.sum(1),x=taus)
        offdiag=np.abs(Ys-np.diag(np.diag(Ys[:,0].reshape(3,3))).ravel()[:,None]*0)  # placeholder
        a=Ys[0];b=Ys[4];c3=Ys[8]; od=np.abs(Ys[[1,2,3,5,6,7]]).max()
        best=(s,sol.t[-1],np.abs(Mend).max(),S,el[:,0].sum()/el[:,1].sum(),od,np.abs(b-c3).max(),a.min(),b.min())
        rows.append(dict(t=t,sign=s,tau_end=float(sol.t[-1]),end_absmax=float(best[2]),action_over_8pi2_120_minus_1=float(S/target-1),offdiag_max=float(od),a_min=float(best[7]),b_min=float(best[8])))
        print(f"t={t:<7} sign={s:+d} reached |M|={best[2]:.1e} at tau={best[1]:.1f}  S/(8pi^2/120)-1={S/target-1:+.2e}  el/mag={best[4]:.6f}  offdiag={od:.0e} a,b>=({best[7]:.2e},{best[8]:.2e})")

import json; from pathlib import Path
json.dump(rows,open(Path(__file__).with_name("p04_flow.json"),"w"),indent=1)
