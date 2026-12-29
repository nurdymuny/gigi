"""Rational inequalities for the signed prefix and the unknown tail.

Only inputs: the B.16 outward intervals in partial_sums.txt. No tower data.
Intervals are closed. Indices below zero have coefficient zero.
"""
from fractions import Fraction as Q
from math import comb
from sign_disk import boxes, check


def scale(v, x):
    return tuple(sorted((v*x[0], v*x[1])))


def add(*xs):
    return tuple(sum(endpoints, Q(0)) for endpoints in zip(*xs))


def enclose(x, lo, hi, label):
    unit = 10**7
    print(label, (x[0]*unit).__floor__(), (x[1]*unit).__ceil__(), "/ 10000000")
    check(Q(lo) < x[0] <= x[1] < Q(hi), label)


def square(x):
    lo, hi = x
    return (0 if lo <= 0 <= hi else min(lo*lo, hi*hi), max(lo*lo, hi*hi))


def binomial(n, exponent):
    """[s^n] (1+s)^4 / (1-s^2)^(exponent/2), exponent 1 or 5."""
    v = Q(0)
    for i in range(min(4, n)+1):
        if (n-i) % 2:
            continue
        k = (n-i)//2
        a = Q(comb(2*k, k), 4**k)
        if exponent == 5:
            a *= Q((2*k+1)*(2*k+3), 3)
        v += comb(4, i)*a
    return v


def bounds():
    # The decreasing tail of (j-1)/j^3 lies between two integrals.
    def integral(n):
        return Q(1, n)-Q(1, 2*n*n)
    prefix = sum(Q(j-1, j**3) for j in range(3, 201))
    A = ((prefix+integral(201))/2, (prefix+integral(200))/2)
    enclose(A, ".1589", ".159", "axial mass")
    c = boxes()
    C = {}
    g = {}
    zero = (Q(0), Q(0))
    for n in range(37):
        C[n] = add(C.get(n-1, zero), c.get(n, zero))
        g[n] = scale(Q(1, 8), add(C[n], scale(-2, C.get(n-2, zero)),
                                  C.get(n-4, zero), scale(binomial(n, 1), A)))
    enclose(g[4], ".2008", ".201", "fourth coefficient")
    energy = add(*(square(x) for x in g.values()))
    enclose(energy, ".06853", ".06854", "prefix energy")

    def line(n):
        return add(C[n], scale(binomial(n, 5), A))

    for n in (35, 36):
        enclose(line(n), -4, 4, "intercept")
        enclose(add(line(n), scale(-1, line(n-2))), "-.25", ".25", "slope")
    check(Q(1, 9) - Q(".06853") < Q(".2064")**2, "total to tail")
    check((32*Q(".1589"))**2 > 9*Q(22, 7)*Q(".956")**2, "axial lower bound")
    check((8*Q(".2064"))**2 < 3*Q(".954")**2, "tail upper bound")
    check(24*Q(".956") > 22, "linear tangent term")
    check(4*Q(".002")*18 > Q(".25")**2, "quadratic discriminant")
    print("Certified g4, prefix energy, both parity lines and comparison constants.")


if __name__ == "__main__":
    bounds()
