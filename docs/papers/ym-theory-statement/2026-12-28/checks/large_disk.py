"""Exact scalar inequalities for the disk bound in The Lowest Note.

Checks the constants, not the spectral or midpoint arguments. No data.
"""
from fractions import Fraction as Q


def check(condition, label):
    if not condition:
        raise ArithmeticError(label)


r = Q(4, 5)
M = 2_000_000
total = 2_000_000_000_000
H, U = Q(1, 256), Q(1, 128)
check((1+r)/(1-r) == 9, "stretch range")
check((1-r*r)/(1+r*r) == Q(9, 41), "sector")
check(Q(1, 2)*(1+Q(9, 41)) > Q(".78")**2, "square root angle")
check(Q(2, 1) > Q(1, 1), "positive square root of two exceeds one")
check(10 < 4**2, "finite upper frequency")
check(9*Q(1, 8) < (Q("2.13")/2)**2, "diagonal curl norm")
check(Q(17, 8) < Q("1.46")**2, "lower branch modulus")
check(Q("3.13")*(Q("3.13")+Q("1.46"))/2 < Q("7.2"), "first projector")
check(2*Q("7.2")+1+Q("1.42") < 18 and Q("1.42")**2 > 2, "projector sum")
check((1-Q(1, 4))/9 == Q(1, 12), "finite scalar inverse")

shift = U+4*H
check(8*shift*(2+shift)+72*H**2 < Q(".39"), "local squared frequency")
check(1-Q(".39") > Q(".78")**2, "local square root")
check(Q(".78")-Q(".22")-9*H > Q(".52"), "frequency real part")
check(1-Q(".22")-9*H > Q(".74"), "lower modulus")
check(1+Q(".22")+9*H < Q("1.26"), "upper modulus")
check(8*U*(2+U)+9*H**2 < Q(1, 4), "local scalar inverse")
check(1+3*shift < Q("1.08"), "local diagonal")
check(1+9*7*H*(2+7*H) < Q("1.23")**2, "local links")
check(Q("2.31")*(Q("2.31")+Q("1.26"))/(2*Q(".78")*Q(".74")) < 8,
      "local projector")
check(2*6+12*(2*5+4*9*6) == 2724, "single kernel")
check(3*(60+2+72+324) == 1374, "pair kernel")
check((9+Q(1, 9))/8 == Q(41, 36), "two directions")
check(3*Q(41, 36)*(2724*18+1374*18**2) < M, "trace bound")
check(Q("1.26")/Q(".52") < 3, "logarithmic kernel")

K = 4/(3*H**4)+1/(3*H**2*U**2)+13/(15*U**4)
cap = (Q(13, 12)*M + 8*M*(H**-2+U**-2/3)
       + 2*M*sum(range(2, 512)) + M*K/(2*511**2))
check(cap < total, "summed disk bound")
tail = total/r*Q(5, 12)**36/(1-Q(5, 12))
check(tail < Q(".09"), "divided Taylor remainder")
print("Disk bound <", int(cap)+1, "and divided tail <", (tail*1000000).__ceil__(), "/ 1000000")
