"""Rational arithmetic for the finite theorem. Run before any panel."""
from fractions import Fraction as Q
from pathlib import Path
from runpy import run_path

base = run_path(str(Path(__file__).resolve().parents[1]/"component_bounds.py"))
log, exp = base["log"], base["exp"]

def H(p):
    return -p*log(p)[0]-(1-p)*log(1-p)[0]

p = Q(17,1000)
u = Q(1,10000)
alpha = Q(21,5)
edge = alpha*(24*p*p+728*p**3)
weight = Q(7,100)*log(Q(9))[0]
assert H(p)<Q(862,10000) and edge<Q(442,10000) and weight>Q(1538,10000)
assert H(p)+edge-weight < -Q(23,1000)
assert H(u)<Q(103,100000)
assert H(u)-3*alpha*u < -Q(23,100000)
assert log((1-u)/u)[1]<3*alpha
e = exp(Q(1))[1]
assert e**2*alpha<36 and e**2*3*alpha<250
assert base["upper"] < -Q(24,100000)
n = 10**6
assert Q(18,1000)-4*u-Q(5,10000)-Q(1,n)>p
z = p-Q(1,n)
assert z*z/(z+Q(14,100)) > Q(18,10000)
assert log(Q(6*1000+2+n))[1] + 90*log(Q(10))[1]<230
assert Q(23,100000)>Q(1,n)
print("pair exponent upper",float(H(p)+edge-weight))
print("unused exponent upper",float(H(u)-3*alpha*u))
print("dimension fraction lower",float(z*z/(z+Q(14,100))))
print("finite theorem arithmetic PASS")
