"""Exploratory: first-moment exponent of exact solutions at distance d from a planted solution (planted 3-SAT:
each clause uniform over the 7 patterns satisfied by the planted assignment).
P(clause violated by x | planted) = (3/7)d(1-d)^2 + (3/7)d^2(1-d) + (1/7)d^3 = (3/7)d(1-d) + d^3/7.
Exponent: H(d) + alpha*log(1-q_d). Positive at every d means no union bound excludes any shell."""
from math import log
def H(d): return -d*log(d)-(1-d)*log(1-d)
for alpha in (4.2,4.267):
    vals=[(d,H(d)+alpha*log(1-(3/7)*d*(1-d)-d**3/7)) for d in [k/1000 for k in range(1,500)]]
    mn=min(vals,key=lambda t:t[1])
    print("alpha=%.3f: min over d in [0.001,0.499] of exponent = %.4f at d=%.3f; at d=0.01: %.4f, 0.1: %.4f, 0.3: %.4f"%(alpha,mn[1],mn[0],
          [v for d,v in vals if abs(d-0.01)<1e-9][0],[v for d,v in vals if abs(d-0.1)<1e-9][0],[v for d,v in vals if abs(d-0.3)<1e-9][0]))
