"""Independent rebuild of the two-support obstruction bounds (three.tex, Theorem 5), rigorous interval arithmetic.
No package code imported. mpmath.iv rounds outward, so every printed upper bound is a true upper bound."""
from mpmath import iv, mp, mpf, log, exp
iv.dps=40; mp.dps=40
eps=iv.mpf(1)/100
def H(x): return -x*iv.log(x)-(1-x)*iv.log(1-x)
Heps=H(eps); L2=iv.log(2); C=iv.mpf(3)*iv.mpf('4.27')/8
def g(x): return 1-(1+x)*iv.exp(-x)
# small-s bound at s=1/2: 1+eps log2+H(eps)+2(1-eps)log C+(3-4eps)log s
small=1+eps*L2+Heps+2*(1-eps)*iv.log(C)+(3-4*eps)*iv.log(iv.mpf(1)/2)
print("small-s per-variable exponent at s=1/2: upper end =",mp.nstr(small.b,12)," (note: -0.0566; needs < -0.05)")
# large s: interval bound on [a,b]=[j/N,(j+1)/N], j=N/2..N-1
def interval_bound(N):
    worst=None
    for j in range(N//2,N):
        a=iv.mpf(j)/N; b=iv.mpf(j+1)/N
        Ha=H(a) if j>0 else iv.mpf(0)
        ub=Ha+b*(L2+Heps)+(1-eps)*a*iv.log(g(C*b*b))-a**3/2
        if worst is None or ub.b>worst[0]: worst=(ub.b,j)
    return worst
for N in (128,256,1024):
    w,j=interval_bound(N); print("N=%5d: max interval upper bound = %s at j=%d (s in [%.4f,%.4f])"%(N,mp.nstr(w,10),j,j/N,(j+1)/N))
# s=1 endpoint uses H(1)=0: handled because the last interval's H(a) is finite; also check f at s=1 directly
f1=0+(L2+Heps)+(1-eps)*iv.log(g(C))-iv.mpf(1)/2
print("f(1) =",mp.nstr(f1.mid,10))
# true maximum of f on [1/2,1] (fine float scan, for the margin, not a proof)
def f(s,eps=mpf(1)/100,alpha_hi=mpf('4.27'),alpha_lo=4):
    Hs=-s*log(s)-(1-s)*log(1-s) if s<1 else mpf(0)
    He=-eps*log(eps)-(1-eps)*log(1-eps); lam=3*alpha_hi/8*s*s
    return Hs+s*(log(2)+He)+(1-eps)*s*log(1-(1+lam)*exp(-lam))-alpha_lo*s**3/8
best=max((f(mpf(k)/10000),k/10000) for k in range(5000,10001))
print("max_s f(s) on [1/2,1] (scan) = %s at s=%.4f"%(mp.nstr(best[0],8),best[1]))
# near-pair first moment exponent at d=.01, alpha=4.27: log2+H(d)+alpha log(3/4+(1-d)^3/8)
d=iv.mpf(1)/100; npe=L2+H(d)+iv.mpf('4.27')*iv.log(iv.mpf(3)/4+(1-d)**3/8)
print("pair exponent at d=0.01, alpha=4.27: lower end =",mp.nstr(npe.a,12)," (note: >0.16)")
