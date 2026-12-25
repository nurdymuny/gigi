import numpy as np
from scipy import integrate
import mpmath as mp
t=3.0; v0sq=1/t; a=1/4
def Kq(m,tau):  # substitution u = m(r-a): integrand smooth for every m
    f=lambda u: (a+u/m)**-0.5*np.exp(-u-tau**2/(4*(a+u/m)))
    return np.exp(-a*v0sq)/np.sqrt(np.pi)*integrate.quad(f,0,np.inf,limit=400,epsabs=0,epsrel=1e-13)[0]/m
ms=np.logspace(-4,4,400); R=np.array([Kq(m,1.0)/Kq(m,2.0) for m in ms]); d=np.diff(R)
print("strictly increasing:",np.all(d>0),"| min diff",d.min(),"at m =",ms[np.argmin(d)])
mp.mp.dps=40
def Kmp(m,tau):
    m=mp.mpf(m); return mp.e**(-a*mp.mpf(v0sq))/mp.sqrt(mp.pi)*mp.quad(lambda u:(a+u/m)**-0.5*mp.e**(-u-tau**2/(4*(a+u/m))),[0,1,10,mp.inf])/m
big=[1e2,1e3,3e3,1e4]
Rm=[Kmp(m,1)/Kmp(m,2) for m in big]
print("mpmath ratio at large m:",[mp.nstr(x,12) for x in Rm],"| increasing:",all(Rm[i+1]>Rm[i] for i in range(3)),"| e^3 =",mp.nstr(mp.e**3,12))
# derivative of log ratio = E_{tau2} r - E_{tau1} r, check positivity with mpmath on a grid
def Er(m,tau):
    m=mp.mpf(m); w=lambda u:(a+u/m)**-0.5*mp.e**(-u-tau**2/(4*(a+u/m)))
    return mp.quad(lambda u:(a+u/m)*w(u),[0,1,10,mp.inf])/mp.quad(w,[0,1,10,mp.inf])
vals=[Er(m,2)-Er(m,1) for m in [1e-4,1e-2,1,1e2,1e4]]
print("E_tau2 r - E_tau1 r at m = 1e-4..1e4:",[mp.nstr(x,6) for x in vals])
