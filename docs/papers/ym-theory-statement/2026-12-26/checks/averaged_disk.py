"""Finite rational arithmetic for the second disk refinement. No sampling.

The B.37 checker supplies its polynomial expansion and original B.16 intervals.
This script does not check the proof of the effective large-stretch bounds.
"""
from fractions import Fraction as Q
from math import comb, factorial

from signed_interval import encl, power, check


a0 = Q("19.1")
check(Q("1.07")*a0/100 < Q(".205"), "frequency shift")
check(Q("1.415")**2 > 2, "square root of two")
check((Q("1.415")+3*Q(".205"))/Q(".93") < Q("2.22"), "short projection")
check(Q(".5")+Q("2.22")/4 < Q("1.06"), "short ratio at four")
check(1+4/Q(".93") < Q("5.31"), "single ratio at one")
check(Q(100*101, 2*400**2) < Q(".033"), "first block weight")
check(Q(".033")+Q(4000, 400**2) <= Q(".058"), "first pair cost")
check(Q(".55")*Q(".79")+Q(22*2*100, 400**2) < Q(".463"), "other pair cost")
true = 6*(Q("5.31")*4100000 + 380000000*(Q(".058")*Q("2.4")**2
                                           + Q(".463")*Q("1.06")**2))

check(Q(".031")*a0 < Q(".64"), "absolute perturbation")
check((1+Q(".05")/Q(".69"))/Q(".49") < Q("2.2"), "local projector")
check(2/Q(".69") < Q("2.9"), "local curl term")
check(3*Q(".64")+Q("2.9")**2/Q("3.2") < Q("4.6"), "affine majorant")
check(3+Q("4.6")/4 < Q("4.2"), "large angle factor")
q = Q(19, 3)
check((a0**2*q/(1+q)**2)**11*q**8 < 1250000**4, "angular maximum")
joint = Q("4.2")*Q("4.45")*1250000
for a, root in ((1, 1), (4, 2)):
    p = 3*a+Q("4.6")
    check(a0**4*p*(p+1)/root < joint, "small angle")
check(Q("1.07")**2*Q(".89") > 1, "cell variation")
check(Q("1.07")*Q("1.3") < Q("1.4"), "averaged high sum")
check(Q("1.4")+Q(".79")+Q(13*20, 12*400**2)+5*(1+Q(1, 6*400))
      < Q("7.2"), "averaged finite terms")
local = 6*Q("7.2")*Q("1.58")*joint
disk = 4300000000000
check(Q(".007")*400**2*(true+local) < disk, "new circle")
w = Q(9, 22)
r = w/Q(".9")
check((disk*r**37)**2 < Q("1.04")**2*(1-r*r), "tail")
for n in range(1, 37):
    upper = 0
    for k in range(1, n+1):
        weight = sum(power(k, m)*w**m*comb(n, m)/comb(36, m)
                     for m in range(k, n+1, 2))
        upper += max(weight*c for c in encl[k])
    check(upper + Q("1.05")*comb(n, 2)/comb(36, 2) < 0, f"new index {n}")
check(((1+w)/(1-w))**2 == Q(31, 13)**2 > Q("5.5"), "new stretch")
print("Additional circle arithmetic passed; J_36 <= -1.05 (22w/9)^2,"
      " tail < 1.04 (22w/9)^37.")

# The imported B.38 check already establishes J_36(w(5)) < -1.15.
r5 = Q(".382")/Q(".9")
check((disk*r5**37)**2 < Q(".09")**2*(1-r5*r5), "tail at five")
check(Q("1.15")-Q(".09") > Q(".15")*Q("1.382")**6, "height at five")
h = Q(1, 5)
check(Q("1.9")+Q(".039") < Q("1.94"), "constant bending cost")
check(Q("1.94")*h == Q(".388"), "Green logarithm")
check(h**3 < Q(".09")**2, "fractional power")
regular = Q(4, 3)*Q(".16")*Q(".09")*Q(4, 27)+Q(".964")*h*h/8
check(regular < Q(".0077"), "regular cost")
check(Q("1.9")*6/30**3 < Q(".00043"), "log cost")
arg = 1-(Q(".1589")-Q(".15"))/Q(".388")
check(arg > 0 and Q(".388") < Q(".147")*sum(arg**j/factorial(j)
      for j in range(6)), "maximum of comparison function")
check(Q(".1589")-Q(".147")-Q(".0077")-Q(".00043") == Q(".00377")
      > Q(".0037") == Q(".0027")+Q(".001"), "excess budget")
print("Excess cost: finite and limiting scalar comparisons passed.")
