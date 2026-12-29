"""Exact finite checks for the enlarged interval in The Lowest Note.

Uses archived B.16 intervals only. No new tower, extrapolation or sampling.
"""
from fractions import Fraction as Q
from math import comb, factorial
from pathlib import Path
import re


def check(ok, label):
    if not ok:
        raise ArithmeticError(label)


# Bounds for the B.25 circle, with the tighter local pair and midpoint costs.
H = Q(1, 400)
a0 = Q("19.1")
check(2*(1+Q(".9")**2)/(1-Q(".9")**2) < a0, "angular budget")
check(Q(1, 2)+(1+Q(3, 4))/Q(".93") < Q("2.4"), "projector factor")
check((Q("2.72")+Q(".2")+Q(".01")/Q("1.28")) < 8*Q(".64")**2,
      "equal signs")
check(Q(".82")**2 < Q("1.28")*8*Q(".64")**2, "opposite signs")
check(4+Q(".36")/Q(".64") < 5, "local multiplier")
check(Q("1.3")+Q(".79")+Q(13, 12)*H**2+5*(1+H/6) < Q("7.2"), "local sum")
check(4**3*a0**5 < 380_000_000, "low angle")
# Maximum of a^p b^5 subject to a(b+1/b) <= 19.1, fourth power.
for p, bound in [(Q(8), 380_000_000), (Q(11, 2), 4_100_000)]:
    q = (p+5)/(p-5)
    peak_fourth = (a0**2*q/(1+q)**2)**int(2*p) * q**10
    check(peak_fourth < bound**4, f"angular maximum {p}")
disk = 33_000_000_000_000
P = Q("2.4")
check(Q(".19")**3 < Q(".007"), "normalizer")
check(Q(".007")*400**2*(6*(P+Q(".82")*P**2)*380_000_000
                         + Q("7.2")*432*4_100_000) < disk, "new disk")
w = Q(17, 44)
r = w/Q(".9")
check((disk*r**37)**2 < Q(".95")**2*(1-r*r), "Parseval remainder")
check(((1+w)/(1-w))**2 == Q(61, 27)**2 > 5, "stretch")

# Expand (1-w^2)^3 (2w/(1+w^2))^k through degree 36, then convert
# to degree-36 Bernstein weights on 0 <= w <= 17/44. Group by input.
data = Path(__file__).with_name("partial_sums.txt").read_text(encoding="utf-8")
rows = re.findall(r"^n = (\d+) c \[([^,]+), ([^\]]+)\]", data, re.M)
check([int(i) for i, _, _ in rows] == list(range(1, 37)), "input indices")
encl = {int(i): (Q(lo), Q(hi)) for i, lo, hi in rows}
check(all(lo <= hi < 0 for lo, hi in encl.values()), "input intervals")


def power(k, m):
    j = (m-k)//2
    return 2**k * (-1)**j * sum(comb(3, i)*comb(k+j-i-1, j-i)
                                for i in range(min(j, 3)+1))


for j in range(1, 37):
    upper = 0
    for k in range(1, j+1):
        weight = sum(power(k, m)*w**m*comb(j, m)/comb(36, m)
                     for m in range(k, j+1, 2))
        upper += max(weight*c for c in encl[k])
    check(upper + Q(comb(j, 2), comb(36, 2)) < 0, f"Bernstein index {j}")
print("Finite inequalities passed: J_36 <= -(44w/17)^2; tail < 0.95 (44w/17)^37.")

# At t=5 the new disk also controls the boundary height for a signed comparison.
lo, hi = Q(".38196"), Q(".382")
check((3-2*hi)**2 < 5 < (3-2*lo)**2, "point w(5)")
upper = 0
for m in range(1, 37):
    lower_m = upper_m = 0
    for k in range(m, 0, -2):
        pair = [power(k, m)*v for v in encl[k]]
        lower_m += min(pair)
        upper_m += max(pair)
    upper += max(v*q**m for v in (lower_m, upper_m) for q in (lo, hi))
check(upper < Q("-1.15"), "height at five")
q = hi/Q(".9")
check((disk*q**37)**2 < Q(".62")**2*(1-q*q), "tail at five")
check(Q(".53") > Q(".075")*(1+hi)**6, "boundary allowance")
check(Q(13, 12)*3*Q(22, 7)/64 < Q(".16") and Q(13, 12)*Q(8, 9) < Q(".964"),
      "regular curvature")
check(Q(".16")*Q(4, 3)*Q(".09")*Q(4, 27)+Q(".964")/200 < Q(".0077"),
      "regular profile")
check(Q(3, 2)*6/30**3 < Q(".00034"), "logarithmic profile")
z = 1-Q(".0839")/Q(".31")
check(Q(".31") < Q(".15")*sum(z**i/factorial(i) for i in range(6)),
      "maximum of logarithmic envelope")
check(Q(".15")+Q(".0077")+Q(".00034") < Q(".1589"), "strict sign margin")
print("The height allowance and the one-sided comparison constants passed.")
print("This checks arithmetic only, not analytic continuation or the global sign.")
