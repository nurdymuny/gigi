"""Sharpen the face dimensions in 'How Wide Is a Way Out?' (R, r) by optimizing the exponential tilt in the
co-clause pair lemmas and the free-variable count. Stage 1 searches in floating point; stage 2 certifies the chosen
rational constants with outward-rounded interval arithmetic (mpmath.iv). Asymptotic statements (n -> infinity)."""
from math import log, exp
from fractions import Fraction as F
from mpmath import iv, mp
iv.dps = 50; mp.dps = 50
A = 4.2; ETA = 1e-4
def H(p): return -p*log(p)-(1-p)*log(1-p)
def free_exp(r, t):                      # component-size section 1 exponent, as a function of r and the tilt t
    q = exp(-3*t/8); mu = t/8
    I = r*log(r/q)+(1-r)*log((1-r)/(1-q))
    return log(2)-mu+ETA*(1+log(mu/ETA))-I+A*log(A/t)+t-A
def pair_c(p):                           # least c (per n) with H(p)+A*((e^l-1)3p^2+(e^{3l}-1)p^3)-l*c<0, optimal tilt l
    best=None
    for i in range(1,4000):
        l=i*0.002; c=(H(p)+A*((exp(l)-1)*3*p*p+(exp(3*l)-1)*p**3))/l
        if best is None or c<best[0]: best=(c,l)
    return best
# ---- stage 1: search ----
ts=[3.8+0.002*i for i in range(800)]
rfree=max(r/100000 for r in range(1700,2400) if min(free_exp(r/100000,t) for t in ts)<0)
tbest=min(ts,key=lambda t:free_exp(rfree,t))
print("free variables: largest r with min_t exponent<0: %.5f  (note: 0.018), best t=%.3f"%(rfree,tbest))
for label,rf in (("note's 0.018",0.018),("optimized",rfree)):
    q = rf - 0.0003 - 0.00001          # remove failed-clause variables (3*eta) and unused (<e^-12.6); pivot nbhd is o(n)
    c1,l1 = pair_c(q); R = q*q/(q+2*c1)
    c2,l2 = pair_c(2*R)
    b = 3*R + c2; theta = (b - (b*b - 8*R*R)**0.5)/4
    print("[%s] q=%.5f  pair c1=%.4f (tilt e^%.2f; note used 0.07 at tilt 9) -> R=%.6f ; c2(2R)=%.5f (tilt e^%.2f) -> r_max=%.6f"%(label,q,c1,l1,R,c2,l2,theta))
# note's own constants: c2=0.015 with R=0.0018
b=3*0.0018+0.015; print("note's R=0.0018 with its c2=0.015 already allows r up to %.6f (note took 0.0001)"%((b-(b*b-8*0.0018**2)**0.5)/4))
# ---- stage 2: certify conservative rational constants with interval arithmetic ----
print("\ncertification (interval arithmetic, asymptotic n -> infinity)")
def Hi(p): p=iv.mpf(p); return -p*iv.log(p)-(1-p)*iv.log(1-p)
def M(x): return mp.mpf(x.numerator)/x.denominator
alpha=iv.mpf(21)/5
q  = F(176,10000)                     # 0.0176 = 0.018 - 0.0003 (failed-clause vars, k<=1e-4 n) - 0.0001 (unused; e^-12.6<3.4e-6)
c1 = F(625,10000); lam1 = iv.mpf(204)/100
e1 = Hi(M(q)) + alpha*((iv.exp(lam1)-1)*3*iv.mpf(M(q))**2 + (iv.exp(3*lam1)-1)*iv.mpf(M(q))**3) - lam1*iv.mpf(M(c1))
print("  pair lemma, sets of size %.4f n: fewer than %.4f n co-clause pairs; exponent upper end %.6f  %s"%(float(q),float(c1),float(e1.b),"PASS" if e1.b<0 else "FAIL"))
R_exact = q*q/(q+2*c1); R = F(217,100000)
print("  Caro-Wei: q^2/(q+2 c1) = %.7f n  >= R = %.5f n : %s"%(float(R_exact),float(R),R_exact>=R))
p2 = 2*R; c2 = F(123,10000); lam2 = iv.mpf(294)/100
e2 = Hi(M(p2)) + alpha*((iv.exp(lam2)-1)*3*iv.mpf(M(p2))**2 + (iv.exp(3*lam2)-1)*iv.mpf(M(p2))**3) - lam2*iv.mpf(M(c2))
print("  pair lemma, sets of size 2R = %.5f n: fewer than %.4f n pairs; exponent upper end %.6f  %s"%(float(p2),float(c2),float(e2.b),"PASS" if e2.b<0 else "FAIL"))
theta = F(255,1000000)
lhs = theta*c2/(R-theta); rhs = R-2*theta
print("  handoff: theta c2/(R-theta) = %.7f < R-2theta = %.7f : %s   (r = %.5f n)"%(float(lhs),float(rhs),lhs<rhs,float(theta)))
print("  old -> new: R 0.0018 -> %.5f ; r 0.0001 -> %.5f ; cut-threshold exponent x%.2f"%(float(R),float(theta),float(theta/F(1,10000))))
