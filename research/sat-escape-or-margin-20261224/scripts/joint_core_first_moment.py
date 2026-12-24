"""Exploratory (unregistered). Conditional first moment, Poisson model, alpha fixed:
given an assignment a in which EVERY variable has >=1 support (full whitening core, the most favourable case),
expected number of flip sets X, |X| = theta n, such that a^X violates NO clause (supports, two-true, three-true).
Per-n exponent:
  H(theta) + theta*[log(e^{-lam(1-theta)^2} - e^{-lam}) - log(1 - e^{-lam})]
           - (3 alpha/8) theta^2 (1-theta) - (alpha/8) theta^3,   lam = 3 alpha/8.
Negative over a band of theta would be the first-moment shadow of a full-coordinate band around such an a."""
from math import log,exp
def H(t): return -t*log(t)-(1-t)*log(1-t)
for alpha in (4.0,4.2,4.267):
    lam=3*alpha/8
    def f(t): return H(t)+t*(log(exp(-lam*(1-t)**2)-exp(-lam))-log(1-exp(-lam)))-3*alpha/8*t*t*(1-t)-alpha/8*t**3
    ts=[k/1000 for k in range(1,1000)]; vals=[(t,f(t)) for t in ts]
    neg=[t for t,v in vals if v<0]
    print("alpha=%.3f: exponent at theta=0.1,0.3,0.5,0.7,0.9 = %s ; negative for theta in [%s, %s] (%d grid pts)"%(alpha,
      ", ".join("%.4f"%f(t) for t in (0.1,0.3,0.5,0.7,0.9)), min(neg) if neg else None, max(neg) if neg else None, len(neg)))
