"""Rational checks for the ray inequalities. No spectral data or samples."""
from fractions import Fraction as F
from math import factorial


def exp_lower(x, degree):
    assert x > 0
    return sum(x**j / factorial(j) for j in range(degree + 1))


def odd_bound(j):
    return sum(F(1, p**j) for p in (3, 5, 7)) + F(1, 2 * (j-1) * 7**(j-1))


def pieces():
    c = F("1.155")
    assert c**2 > F(4, 3) and sum(c**i for i in range(1, 6)) < 8
    assert 1 + c**5 < 8 and exp_lower(F("1.8"), 8) > 6
    z3, z4, z5, z6 = bounds = list(map(F, ("0.054", "0.015", "0.0046", "0.0015")))
    assert all(odd_bound(j) < b for j, b in enumerate(bounds, 3))
    log = (8*z6 + F(16, 9)*z4)/4
    const = F("2.8")*log + (8*z5 + F(16, 9)*z3)/12
    assert const < F(".04") and log < F(".01")
    assert 2*F(".04")**2 + 8*F(".04")*F(".01") + 16*F(".01")**2 < F(".09")**2
    a, b = F(".27"), F(".92")
    assert (F(13, 12)*F(22, 7)/16)**2 * c**3 < a*a
    assert (F(13, 12)*F(22, 7)/4)**2 * c < b*b
    assert 4*F(".886")**2 < F("3.14") and F("4.58")**2 < 21
    moments = [F(factorial(j+2), 1) / (F(3+2*j, 2) * 21**(j+1) *
               F("4.58") * F(".886")) for j in range(3)]
    assert sum(x*y for x, y in zip((a*a, 2*a*b, b*b), moments)) < F(".045")**2
    assert (F("11.65") + F(".135"))**2 < 139


def outer_end():
    lo, hi = F(".7"), F(".75")
    assert F(".8366")**2 < lo < F(".837")**2 and hi < F(".867")**2
    q = F(".421")
    assert (1+lo-F(".8366")) < q * F(".81") * (1+lo+F(".8366"))
    assert (1+hi-F(".867")) > F(".41") * F(".81") * (1+hi+F(".867"))
    assert 1-6*lo/(1+lo+lo**2) < -F(".91")
    assert (1/(1-q) + 1/(1+F(".91")*F(".41")))/2 < F("1.23")
    assert F(".81")*q < F(".585")**2 and 14*F(585, 583)**36 < 16
    assert 6*(1+1/(2*F(".8366"))) < 4*(1+lo+F(".8366"))
    assert 37*(1-hi) > 4*F(".867")*(1+hi+hi**2)
    tail = (F("2.537")**3 * 647_000_000_000 / 64)**2 * F("1.23") * q**37
    assert tail < (20600 - 1 - F(27*16, 64))**2
    s = 21*lo
    assert (2*s+1)**2 < F("4.5")**2*s*F("3.14")
    assert F("2.44")**2 * lo**5 > 1
    assert exp_lower(s, 42)*F("0.000000414") > 1
    # exp(1.05) < 3 by a geometric majorant from the fifth term on.
    u = 21*(hi-lo)
    assert exp_lower(u, 4) + u**5 / factorial(5)/(1-u/6) < 3
    assert 20600**2 * F("2.44") * F("4.5") * F("0.000000414") * F(2, 63) < 64
    assert 64 + (F("8.5") + F(".135"))**2 < 139


def direct():
    assert 8000*(15+F(4, 3))/(43*F(".52")*F("1.52")**42) < F(".00014")
    prod = [1, 25-15, 225-25*15, 25*225, 0]
    assert all(F(22**j, factorial(j))-prod[j] >= v
               for j, v in enumerate((0, 12, 392, -3851, 9760)))
    assert 3851**2 < 4*392*9760
    assert F("8.66")**2 < 75
    minimum = (22 + F("8.66") - F(1950, 1728)
               - (66-F(2925, 144))**2/(4*F("259.8")))
    assert minimum > F("27.5")
    assert F("1.732")**2 < 3 and exp_lower(F(1), 6) > F("2.71")
    assert 840/(F("27.5")*F("3.14")*F("1.732")*84*F("2.71")) < (F(".1583")-F(".00014"))**2
    assert (F("28.8")+F(".135"))**2 < 840
    assert 64+(F("27.7")+F(".135"))**2 < 840


def comparison():
    assert F(200, 101)*F(100, 101)**100 < F(3, 4)
    assert 380*F(".9")**100 < 1 and F(9901, 10101) > F(".98")
    assert F(4, 10101) > F(".019")**2 and 200*F(".98")**50*F(".019") > 1


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required.")
    for check in (pieces, outer_end, direct, comparison):
        check()
        print(check.__name__ + ": rational comparisons pass")
