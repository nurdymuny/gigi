# exact harmonic data with weights, inverted numerically: x_hat must equal g^2/D for every B, D
import numpy as np
from scipy import integrate, optimize
t=3.0; v0sq=1/t; a=1/4
def K(m,tau):
    f=lambda u:(a+u/m)**-0.5*np.exp(-u-tau**2/(4*(a+u/m)))
    return np.exp(-a*v0sq)/np.sqrt(np.pi)*integrate.quad(f,0,np.inf,limit=400,epsabs=0,epsrel=1e-13)[0]/m
rng=np.random.default_rng(7); worst=0
for _ in range(10):
    g2=rng.uniform(.001,.2); B,D=rng.uniform(.7,1.4,2); m=B/(t*D); x=g2/D
    G1,G2=[120*(2*x*K(m,tau))**4 for tau in (1.,2.)]
    lm=optimize.brentq(lambda lm: np.log(K(np.exp(lm),1.)/K(np.exp(lm),2.))-0.25*np.log(G1/G2),-6,4,xtol=1e-15)
    xh=(G1/120)**.25/(2*K(np.exp(lm),1.)); worst=max(worst,abs(xh/x-1),abs(np.exp(lm)/m-1))
print(f"[weights] 10 random (g^2, B, D): x_hat = g^2/D and m_hat = B/(tD) to {worst:.1e}")
