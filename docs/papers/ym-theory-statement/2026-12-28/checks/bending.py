"""Rational arithmetic in Propositions B.31-B.35, The Lowest Note.

Uses the existing B.16 intervals only. No spectral evaluations.
Does not certify the analytic arguments or bound the unknown remainder.
"""
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import re


def check(condition, label):
    if not condition:
        raise ArithmeticError(label)


def mul(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i+j] += x*y
    return c


def integral(p):
    """Integral of a polynomial on [0,1/2], coefficients low first."""
    return sum(Q(v, (i+1)*2**(i+1)) for i, v in enumerate(p))


data = Path(__file__).with_name("partial_sums.txt").read_text(encoding="utf-8")
rows = re.findall(r"^n = (\d+) c \[([^,]+), ([^\]]+)\]", data, re.M)
idx = range(1, 37)
check([int(i) for i, _, _ in rows] == list(idx), "36 ordered B.16 rows")
c = {int(i): (Q(lo), Q(hi)) for i, lo, hi in rows}
check(all(lo <= hi < 0 for lo, hi in c.values()), "B.16 endpoints")


def interval(weights):
    pairs = [sorted((w*c[k][0], w*c[k][1])) for k, w in weights.items()]
    return tuple(map(sum, zip(*pairs)))


# Group repeated occurrences of the same input before interval evaluation.
p = [Q(1)]
a = {}
for n in idx:
    p.append(p[-1]*Q(4*n-10, n))
    a[n] = interval({
        k: sum(2**j*comb(j-1, k-1)*p[n-j] for j in range(k, n+1))/4**n
        for k in range(1, n+1)
    })
    check(a[n][0] > 0 if n in (2, 3, 4) else a[n][1] < 0, f"sign {n}")
check(sum(a[i][1] for i in range(1, 5)) < Q("-.0702"), "first four")
check(sum(a[i][1] for i in idx) < Q("-.1583"), "polynomial margin")
check(Q("5.69")/36 < Q(".1583"), "one-sided Taylor test")

# Compute 4 P''(w)/(1+u) directly on each basis element x^n.
poly = [0]*80
err = 0
slopes = [0, 0]
for n, (lo, hi) in a.items():
    if n == 1:
        basis = mul([-2, -4, -2], [1, 3])
    else:
        power = [0]*(2*n-3)
        for j in range(n-1):
            power[2*j] = (-1)**j * comb(n-2, j)
        basis = mul(mul([1, 3, 3, 1], power), [-2*n, -4*n, 2*n*(2*n+1)])
    for j, value in enumerate(basis):
        poly[j] += (lo+hi)*value/2
    err += (hi-lo)*n*n/2
    for i, value in enumerate((lo, hi)):
        slopes[i] += value*n*Q(9, 8)*Q(3, 4)**(n-1)

cost = integral(mul(poly, poly))/8
check(Q(".04274921") < cost < Q(".04274922"), "midpoint cost")
check(err < Q(".00000331"), "interval uncertainty")
check(cost < Q(".207")**2 and Q(".207") + 4*err < Q(".208"), "width")
delta = 8*err*Q(".207") + 16*err**2
check(Q(".04274") < cost-delta and cost+delta < Q(".04276") < Q(".207")**2,
      "polynomial cost")

weights = {}
for k in idx:
    weights[k] = 0
    for m in range(k, 37, 2):
        v = (m-k)//2
        coef = (-1)**v * 2**k * sum(comb(3, i)*comb(k+v-i-1, v-i)
                                    for i in range(min(3, v)+1))
        weights[k] += coef*(3*m-Q(9, 2))*Q(3, 4)**6/3**m
for lo, hi in (slopes, interval(weights)):
    check(Q(".08218") < lo <= hi < Q(".08221"), "slope interval")
r = Q(10, 27)
z = r*r
b = Q("106.5")
check(b*b/(1-z)+6*b*z/(1-z)**2+9*z*(1+z)/(1-z)**3 < 116**2, "slope norm")
check(180_000_000_000_000*Q(3, 4)**6*r**37*116 < Q(".408"), "slope tail")

pi_hi = Q(22, 7)
mom = [Q(".106"), Q(1, 140)]
check(pi_hi/280 < mom[0]**2, "Gaussian base")
for i in range(2, 7):
    mom.append((i-1)*mom[i-2]/140)
check(sum(comb(6, i)*v for i, v in enumerate(mom)) < Q(".1626"), "moments")
logs = Q(96, 30**3)+Q(46080, 30**6)
check(Q("1.14")*logs < Q(".0042"), "log allowance")
check(Q(15, 4)*Q(".410")**2 < Q(".631"), "boundary charge")
check(Q(".631")+81*Q(".0835") < Q("2.721")**2, "tail")
check((Q(".207")+Q("2.721"))**2 < Q("8.6"), "coefficient target")

for j, bound in [(4, Q(".015")), (6, Q(".0015"))]:
    check(sum(Q(1, i**j) for i in (3, 5, 7)) + Q(1, 2*(j-1)*7**(j-1)) < bound,
          f"odd powers {j}")
unit = (Q(3, 2)**7-1)/14
check((108*Q(".0015")+72*Q(".015"))/32 < Q(".039"), "interior poles")
check(unit*Q(".039")**2 < Q(".042")**2, "pole norm")
check(unit+Q(3, 2)**6*logs/2 < Q("1.171"), "log norm")
check(Q("1.171")*Q("2.5")**2 < Q("2.72")**2, "rest target")
check(Q("1.71")/Q("10.8")+Q(10, 30**3) < Q(".1589"), "Green comparison")
check(Q(15, 4)*Q(".492")**2 < Q(".908"), "full slope")
check(Q(".908")+Q("2.762")**2 < Q("8.6"), "tower target")

check((2*pi_hi/9)**2 < 3*(Q(".237")+Q(1, 6))**2, "sphere integral")
check(Q(".237")*Q(15, 4) < Q(8, 9), "axial part of subtraction")
majorant = [0, Q(13, 12)*3*pi_hi/64, Q(13, 12)*Q(8, 9)]
check(sum(v/2**i for i, v in enumerate(majorant)) < Q(".321"), "regular part")
mu = [Q(comb(6, i), 2) for i in range(7)]
check(integral(mul(mu, mul(majorant, majorant))) < Q(".04702") < Q(".217")**2,
      "regular norm")
check(Q("2.50")+Q(".217") < Q("2.72") and Q(4, 3)+Q(".321") < Q(5, 3),
      "remaining targets")
print("B.31-B.35: finite arithmetic verified; the spectral remainder is not bounded here.")
