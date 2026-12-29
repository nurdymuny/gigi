"""Exact comparisons for the signed budget. No tower calls or sampling."""
from fractions import Fraction as Q
from math import comb, factorial

from bending import a, check, idx


def bernstein(poly):
    """Power basis in eta on [0, 1/5], returned as Bernstein coefficients."""
    d = len(poly)-1
    return [sum(poly[j]*Q(comb(k, j), 5**j*comb(d, j))
                for j in range(k+1)) for k in range(d+1)]


# Lower bounds on sum, weighted curvature, and margin divided by x.
check(-sum(a[n][0] for n in idx) < Q(".1585"), "head lower endpoint")
price = [Q(0)]*36
margin = [Q(0)]*36
for n in idx:
    for j in range(n):
        margin[j] -= a[n][1]*comb(n-1, j)*(-1)**j
    for j in range(n-1):
        price[j+1] -= n*(n-1)*a[n][0]*comb(n-2, j)*(-1)**j
price[1] += Q(".964")
check(min(bernstein(margin)) > Q(".1583"), "margin on [4/5,1]")
check(max(bernstein(price)) < Q(".27"), "head cost on [4/5,1]")

# A_* and the two one-sided rectangle errors for I_*.
extreme = sum(Q(n-1, n**3) for n in range(3, 301))
check((extreme+Q(1, 301)-Q(1, 2*301**2))/2 > Q(".1589"), "A lower")
check((extreme+Q(1, 300)-Q(1, 2*300**2))/2 < Q(".15895"), "A upper")
lo = hi = Q(0)
for k in (1, 2):
    p, q = 2*k+1, k*(k+1)
    twice_area = Q(1, p**4*q)+Q(1, 6*p**2*q**2)
    peaks = Q(108, 3125)*(Q(2, p**3*q**2)+Q(1, p*q**3))
    lo += twice_area-peaks
    hi += twice_area+peaks
hi += (Q(1, 16)+Q(1, 24))*(Q(1, 3**6)+Q(1, 5*3**5))
hi += Q(108, 3125)*Q(3, 4)*(Q(1, 3**7)+Q(1, 6*3**6))
check(Q(".0005") < lo/16 < hi/16 < Q(".0009"), "I bounds")
check(Q(".1589")+Q(".0005")-Q(".1585") == Q(".0009"), "signed floor")
check(Q(".15895")+Q(".0009")-Q(".1583") == Q(".00155"), "signed ceiling")
check(Q(".16")**2/5 < Q(".072")**2, "root term")
check(Q(".00155")*37*Q(35, 36)**35 < Q(".025"), "anchor cost")
check(Q("1.9")-Q(".27")-Q(".072")-Q(".039")-Q(".025") > Q("1.45"),
      "remaining allowance")
check(Q(".00155")+Q(".00215") == Q(".0037"), "positive variation")
check(2*Q(".1583")+Q(".0009") == Q(".3175"), "round trip")
for value, bound in [(10, Q("2.31")), (4, Q("1.4"))]:
    check(sum(bound**j/factorial(j) for j in range(10)) > value, "log bound")
check(2*(2+Q("1.4")+305*Q("2.31"))/(4*10**5) < Q(".00355"), "far end")
check(2*(2+307*Q("2.31"))/10**7 < Q(".000143"), "smaller allowance")
check(Q(".00355")+Q(".000143") < Q(".0037"), "split integral")

# Matrix difference, row bound and the sign-only test.
ratio = Q(77, 74)**3/Q(68, 74)
check(16*ratio**2 < 27*Q(".95")**2, "absolute row sum")
check(Q(".95")*Q(".15")**2/(4*Q("1.45")) < Q(".0037"), "integrated test")
check(Q(9, 144)*Q(71, 72)**71 < Q(".1583")**2, "value test")
print("Signed budget: all scalar comparisons passed using the B.16 archive.")
print("No bound on the unknown tail variation or its coefficient norm is assumed.")
