import sys,math,json,numpy as np
from scipy.integrate import solve_ivp
from pathlib import Path; import hashlib
ROOT=Path(__file__).resolve().parents[2]
for f,h in {"ricci_su3_test2_family.py":"2303f38ca3822cdc3c17a27164f614e36174de9e83f24f591c42e8eae1451305","ricci_su2_spin_sector.py":"9c4ba749f4ff96e045022315e744086d257399b1287383a91f756472f999bf50"}.items(): assert hashlib.sha256((ROOT/"scripts"/f).read_bytes()).hexdigest()==h, f
sys.path.insert(0,str(ROOT/"scripts"))
import ricci_su3_test2_family as src
SPIN,C,F=src.su2_data()
# Poincare sectors: m0(j)=<chi_j,1>_{2I}
cls=[(1,0),(1,math.pi),(30,math.pi/2),(20,math.pi/3),(20,2*math.pi/3),(12,math.pi/5),(12,2*math.pi/5),(12,3*math.pi/5),(12,4*math.pi/5)]
def chi(j,th): return (j+1)*(1 if math.cos(th)>0 else (-1)**j) if abs(math.sin(th))<1e-12 else math.sin((j+1)*th)/math.sin(th)
m0={j:round(sum(s*chi(j,th) for s,th in cls)/120) for j in range(0,61)}
P=[j for j in range(1,61) if m0[j]>0]; print("Poincare sectors j<=60:",P)
REPS={j:SPIN.spin_rep(j) for j in [0]+P}
def bM(a,b,t): return [2*a*np.eye(3)[0]/math.sqrt(t),2*b*np.eye(3)[1],2*b*np.eye(3)[2]]
def path(t,n=60):
    f=lambda tau,y:[-2*math.sqrt(t)*(y[0]-y[1]**2),-(2/math.sqrt(t))*y[1]*(1-y[0])]
    mu=-math.sqrt(t)+math.sqrt(t+8); v=np.array([1.0,2/(math.sqrt(t)*mu)]); v/=np.linalg.norm(v)
    y0=np.array([1,1.])-1e-6*v
    ev=lambda tau,y: max(abs(y[0]),abs(y[1]))-1e-6; ev.terminal=True
    sol=solve_ivp(f,[0,500],y0,method='DOP853',rtol=1e-12,atol=1e-14,dense_output=True,events=ev)
    # sample uniformly in arclength
    tt=np.linspace(0,sol.t[-1],4001); Y=sol.sol(tt); ds=np.r_[0,np.cumsum(np.hypot(*np.diff(Y,axis=1)))]
    pts=[np.array([1.,1.])]+[sol.sol(np.interp(s,ds,tt)) for s in np.linspace(0,ds[-1],n)[1:-1]]+[np.array([0.,0.])]
    return pts
out={}
for t in [0.40,0.4822,0.60,1.0,1.5,2.0,2.1117,2.5,3.0]:
    g=[t,1,1]; worst=(np.inf,None)
    for (a,b) in path(t):
        M=bM(a,b,t)
        H0,_=src.hessian_and_gauge(C,g,F,M,REPS[0]); nine=np.sqrt(np.abs(np.linalg.eigvalsh(H0)).max())
        low=np.inf; jl=None
        for j in P:
            H,G=src.hessian_and_gauge(C,g,F,M,REPS[j]); A=H+G@G.conj().T
            e=np.linalg.eigvalsh(0.5*(A+A.conj().T))[0]
            if e<low: low,jl=e,j
        r=math.sqrt(max(low,0))/nine
        if r<worst[0]: worst=(r,(round(float(a),4),round(float(b),4)),jl,math.sqrt(max(low,0)),nine)
    out[t]=worst
    print(f"t={t:<7} min rho along path = {worst[0]:.4f}  at (a,b)={worst[1]}  tower floor sqrt={worst[3]:.4f} (j={worst[2]})  nine-mode max={worst[4]:.4f}",flush=True)
json.dump({str(t):dict(min_rho=w[0],at_ab=w[1],tower_floor_j=w[2],tower_floor_freq=w[3],nine_mode_max_freq=w[4]) for t,w in out.items()},open(Path(__file__).with_name("p05_sep.json"),"w"),indent=1)
