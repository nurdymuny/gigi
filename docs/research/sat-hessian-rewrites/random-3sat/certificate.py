"""Deterministic rational interval checks, no SAT sampling."""
from fractions import Fraction as Q
from math import factorial
import json

def log_upper(x):
    # Rescale to [1,2], then use the atanh series with a geometric remainder.
    def bounds(t):
        z=(t-1)/(t+1)
        partial=2*sum(z**(2*j+1)/(2*j+1) for j in range(18))
        return partial,partial+2*z**37/(37*(1-z*z))
    assert x>0
    k=0
    while x<1:
        x*=2
        k-=1
    while x>2:
        x/=2
        k+=1
    return bounds(x)[1]+k*bounds(Q(2))[int(k>=0)]

def exp_upper(x):
    assert 0<=x<2
    return sum(x**j/factorial(j) for j in range(22))+x**22/factorial(22)/(1-x/23)

def entropy_upper(s):
    return s*log_upper(1/s)+(1-s)*log_upper(1/(1-s))

# For s <= 1/2 use H(s) <= s(1-log s) and P(Pois(lambda)>=2)<=lambda^2/2.
C=Q(3,8)*Q(427,100)
eps=Q(1,100)
small=1+eps*log_upper(Q(2))+entropy_upper(eps)+2*(1-eps)*log_upper(C)+(3-4*eps)*log_upper(Q(1,2))
assert small < -Q(1,20)
# For s in [1/2,1], entropy decreases, and h(lambda) increases.
# A bin's upper bound uses its left endpoint for entropy, the negative
# cubic term, and the multiplier of log(h), and its right endpoint for
# the positive log(2) term and the argument of h.
N=128
vals=[]
for j in range(N//2,N):
    a,b=Q(j,N),Q(j+1,N)
    mu=C*b*b
    h=1-(1+mu)/exp_upper(mu)
    assert 0<h<1
    bound=entropy_upper(a)+b*(log_upper(Q(2))+entropy_upper(eps))+(1-eps)*a*log_upper(h)-a**3/2
    vals.append(bound)
assert max(vals)<-Q(1,10)
# Diagnostic: even after counting all assignment pairs, the elementary
# first moment at the suggested 3-SAT density cannot exclude distance 1%.
d=Q(1,100)
pair=-log_upper(Q(1,2))-d*log_upper(d)-(1-d)*log_upper(1-d)-Q(427,100)*log_upper(8/(6+(1-d)**3))
assert pair>Q(1,10)
print(json.dumps(dict(small_per_variable_upper=float(small),large_interval_upper=float(max(vals)),
                    worst_interval=[N//2+vals.index(max(vals)),N//2+vals.index(max(vals))+1],
                    denominator=N,near_pair_exponent_lower=float(pair)),indent=2))
