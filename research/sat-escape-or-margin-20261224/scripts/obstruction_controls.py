"""Exploratory (unregistered): where does the first-moment support obstruction fail?
Phi(s) = H(s) + s(log2+H(eps)) + (1-eps) s log g_k(3 alpha s^2/8) - alpha s^3/8 ; obstruction needs sup_{0<s<=1} Phi < 0.
g_2(x)=P(Poisson(x)>=2) (two supports), g_1(x)=P(Poisson(x)>=1) (one support = whitening-type core)."""
import numpy as np
def H(x):
    x=np.asarray(x,float); out=-x*np.log(x)
    m=x<1; out[m]-=(1-x[m])*np.log1p(-x[m]); return out
def Phi(s,alpha,eps,k):
    lam=3*alpha*s*s/8
    gk=-np.expm1(-lam)-lam*np.exp(-lam) if k==2 else -np.expm1(-lam)
    He=-eps*np.log(eps)-(1-eps)*np.log1p(-eps) if eps>0 else 0.0
    return H(s)+s*(np.log(2)+He)+(1-eps)*s*np.log(gk)-alpha*s**3/8
S=np.linspace(1e-4,1,200001)
print("k=1 control (one support for 99%%), alpha=4.2: sup Phi = %.4f at s=%.3f"%(max(Phi(S,4.2,.01,1)),S[np.argmax(Phi(S,4.2,.01,1))]))
print("k=1, eps=0 (every variable one support), alpha=4.2: sup Phi = %.4f"%max(Phi(S,4.2,0,1)))
for k in (2,):
  for eps in (0.0,0.01,0.02,0.05,0.10):
    row=[]
    for alpha in (3.0,3.5,3.8,4.0,4.2,4.27,5.0):
        v=Phi(S,alpha,eps,k); row.append("%+.3f@%.2f"%(v.max(),S[np.argmax(v)]))
    print("k=2 eps=%.2f  sup Phi (at s) for alpha=3.0,3.5,3.8,4.0,4.2,4.27,5.0:"%eps," ".join(row))
# smallest alpha with sup<0 at eps=.01, and largest eps with sup<0 at alpha=4.2
al=np.linspace(2.5,4.27,1771); ok=[a for a in al if Phi(S,a,.01,2).max()<0]
print("eps=0.01: obstruction holds for all alpha >= %.3f (scan step 0.001, up to 4.27)"%min(ok))
es=np.linspace(0.001,0.3,2991); okE=[e for e in es if Phi(S,4.2,e,2).max()<0]
print("alpha=4.2: obstruction holds for exempt fraction eps <= %.3f, i.e. no T with >= %.1f%% two-supported"%(max(okE),100*(1-max(okE))))
