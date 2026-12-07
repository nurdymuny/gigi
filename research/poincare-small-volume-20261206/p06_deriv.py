import numpy as np, math, importlib.util, sys
from scipy.special import erfcx
from pathlib import Path; src=str(Path(__file__).resolve().parents[2]/"docs/papers/berger-poincare/certify_brackets.py")
spec=importlib.util.spec_from_file_location("cb",src); cb=importlib.util.module_from_spec(spec); spec.loader.exec_module(cb)
J=1800; T=1/20000
wa,_=cb.relative_weights(J)
def G(lam):  # lam*Gamma(-1/2, T lam^2)
    x=T*lam*lam; s=np.sqrt(x)
    # Gamma(-1/2,x)=2 x^{-1/2} e^{-x} - 2 sqrt(pi) erfc(sqrt x) = e^{-x}(2/s - 2 sqrt(pi) erfcx(s))
    return lam*np.exp(-x)*(2/s-2*math.sqrt(math.pi)*erfcx(s))
def E(t):
    r=math.sqrt(t); tot=6/math.sqrt(T)
    for j in range(0,J+1,2):
        if wa[j]==0: continue
        part=(1 if j==0 else 2)*G(np.array([2*r+j/r]))[0]+2*G(np.array([(j+2)/r]))[0]
        m=np.arange(j//2); mid=np.sqrt(t+j*(j+2)+m*m*4*(1/t-1)); term=G(mid-r)+G(mid+r)
        part+=term[0]+2*term[1:].sum() if len(term) else 0
        tot+=wa[j]*part
    return tot/(2*(-2*math.sqrt(math.pi)))
res={}
for t0,lo,hi in [(0.48221,0.48220,0.48222),(2.11167,2.11166,2.11168)]:
    print(f"E({lo})={E(lo):.6e} E({hi})={E(hi):.6e}  (certified: see receipt)")
    for h in (1e-3,5e-4):
        e=[E(t0+k*h) for k in (-2,-1,0,1,2)]
        d1=(e[0]-8*e[1]+8*e[3]-e[4])/(12*h); d2=(-e[0]+16*e[1]-30*e[2]+16*e[3]-e[4])/(12*h*h)
        res[f"{t0}_h{h}"]=dict(dE=d1,d2E=d2)
        print(f"  t0={t0} h={h}: E'={d1:.6f}  E''={d2:.4f}")
# E'' scale over the whole bracket neighbourhood
for t0 in (0.47,0.5,2.05,2.2):
    h=1e-3; e=[E(t0+k*h) for k in (-1,0,1)]; print(f"  E''({t0}) ~ {(e[0]-2*e[1]+e[2])/h/h:.4f}")

import json
json.dump(res,open(Path(src).parents[3]/"research/poincare-small-volume-20261206/p06_deriv.json","w"),indent=1)
