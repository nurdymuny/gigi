"""Rational bounds only. No random formulas or experimental inputs."""
from fractions import Fraction as Q
from math import factorial

def log(x):
    def series(y):
        z=(y-1)/(y+1)
        s=2*sum(z**(2*i+1)/(2*i+1) for i in range(20))
        return s, s+2*z**41/(41*(1-z*z))
    k=0
    while x<1:
        x*=2
        k-=1
    while x>2:
        x/=2
        k+=1
    a,b=series(x)
    c,d=series(Q(2))
    return a+min(k*c,k*d),b+max(k*c,k*d)

def exp(x):
    assert 0<x<23
    a=sum(x**j/factorial(j) for j in range(40))
    return a,a+x**40/factorial(40)/(1-x/41)

alpha=Q(21,5)
t=Q(22,5)
mu=t/8
r=Q(18,1000)
eta=Q(1,10000)
a,b=exp(3*mu)
q=1/b
assert q>r
kl=r*log(r/q)[0]+(1-r)*log((1-r)/(1-q))[0]
upper=log(Q(2))[1]-mu+eta*(1+log(mu/eta)[1])-kl+alpha*log(alpha/t)[1]+t-alpha
assert upper < -Q(24,100000)
assert r*log(Q(2))[0]>Q(1247,100000)
# A bound on the planted and original expectations of absolute literal imbalance.
def imbalance(a,b):
    total=sum(abs(i-j)*a**i*b**j/(factorial(i)*factorial(j))
              for i in range(40) for j in range(40))
    lo,hi=exp(a+b)
    # For a Poisson variable of mean x, E[X 1{X>=40}] = x P(X>=39).
    def tail(x):
        return x**39/factorial(39)/(1-x/40)
    return total/hi,total/lo+(a+b)*(tail(a)+tail(b))
ordinary=imbalance(Q(63,10),Q(63,10))
satisfied=imbalance(Q(72,10),Q(54,10))
assert ordinary[1]<Q(281,100) and satisfied[0]>Q(315,100)
cap=log(Q(2))[1]+alpha*log(Q(7,8))[1]-2*Q(33,100)**2/(36*alpha)
assert cap<Q(131,1000)
print("free-direction exponent upper",float(upper))
print("component entropy lower",float(r*log(Q(2))[0]))
print("ordinary imbalance upper",float(ordinary[1]))
print("satisfying-law imbalance lower",float(satisfied[0]))
print("total entropy exponent upper",float(cap))
