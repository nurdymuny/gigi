"""Arithmetic only for the square-root test. No tower, samples or quadrature."""
from fractions import Fraction as F
from math import comb, factorial


def d(n):
    return F((2*n+1)*comb(2*n, n), 4**n)


def head():
    # Inputs: finite bending calculation (first five rounded values), signed budget, binomial transfer.
    # The fifth and later terms through order 42 have negative sign.
    a = [F(s) for s in ("-.459280", ".144378", ".196496", ".048107", "-.011915")]
    err = F(1, 10**6)
    assert -sum(a[:4]) - 4*err > F(".070")
    assert -a[4] - err > F(".0119")
    assert F(".1583") + sum(a) - 5*err > F(".076")
    assert F(".1589") + F(".0005") > F(".159")
    for n in range(43):
        v = [F(comb(2*k, k), 4**k) for k in range(n+1)]
        assert sum(v) == d(n) and sum(k*x for k, x in enumerate(v)) == n*d(n)/3
    assert d(42) < F("7.4")
    linear = -F(".159")*F("7.4")
    cubic = F(0)
    for n, mass, lower in [(41, ".070", "7.2"), (37, ".0119", "6.8"),
                           (6, ".076", "2.9")]:
        assert d(n) > F(lower)
        linear += F(mass)*F(lower)
        cubic += F(mass)*F(lower)*(1+F(2*n, 3))
    assert linear > -F(".372") and cubic > 17
    assert F(".372") / 51 < F(".086")**2
    assert F(".159") - F(2, 3)*F(".372")*F(".086") > F(".137")


def contour():
    assert F(".52")**2 * F(".75") > F(".2")
    assert 8001 / F("1.52")**42 < F(".00025")
    exp15 = sum(F(15**k, factorial(k)) for k in range(48))
    assert 20601 / (14 * exp15) < F(".0005")
    upper_pi, lower_pi = F(22, 7), F("3.14")
    assert F("1.78")**2 > upper_pi and F("4.58")**2 < 21
    assert 3*lower_pi**2 > F("5.43")**2
    known = F(".04")/21 + F("1.78")/F("4.58") * (
        F(".01") + F(".27")/42 + 3*F(".92")/(4*21**2))
    assert known < F(".009")
    assert F(".00025") + (F(".73")+F(".009")+F(".0005"))/F("5.43") < F(".137")
    assert F("1.9")**2 * 2*upper_pi/43 < F(".73")**2
    assert F("1.5") + F(15, 43) < F("1.9")
    assert (F(13, 96)*upper_pi)**2 < F(".43")**2


def split():
    pi = F(22, 7)
    assert (13*pi/96)**2 * 2*pi/43 < F(".164")**2
    assert pi < 4 * 22**3 * F(".094")**4
    assert 16 * F(3, 250) < F(".44")**2
    assert 2 * 22 * F(".01") == F(".44")
    assert F(".44")+F(".009")+F(".164")+F(".094") < F(".73")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    head()
    contour()
    split()
    print("Square-root test: head margin, arc, outer ray and split-ray constants pass.")
    print("The trace inequality was not tested or assumed in these checks.")
