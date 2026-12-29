"""Exact algebra and rational bounds for B.61--B.64.

No block evaluation, truncation fit, quadrature nodes or trace data.
The operator derivation and the uniform estimates are in the manuscript.
"""

from math import factorial
from sympy import (
    Rational,
    acos,
    atan,
    div,
    expand,
    factor,
    integrate,
    pi,
    series,
    sqrt,
    symbols,
)

if not __debug__:
    raise RuntimeError("Run with assertions enabled")

# Divide the local trace coefficient by F'' before the change of variable.
from sympy import *

e, v, z = symbols("e v z")
g = e - 1
q = Rational(1, 2) - z
b = q - 2
p = v**2
s = (1 - p) / 2
C = 4 / e + 8 * e
c2 = 4 / e + 16 + 16 * e
B = 4 / e + 16 * g * p
S1 = -2 - 4 * p * b
S2 = (
    -4
    + ((4 * g - 2) * (1 - p) - 8 * g * p / e) * b
    + Rational(16, 3) * g**2 * p * (1 - p) / e * b * (b - 1)
)


def V(P, cb, k):
    return (
        C * (2 + 4 * P * b)
        - 2 * k * (1 / (q - 1) + 2 * P * b / (q - 1))
        + (2 * b + 4 * P * b * (b - 1)) * B
        + 8 * P * cb * b
        + 2 * c2
    )


R = factor(
    (e**2 * (2 * S1 + V(p, 16 * e - 4 / e, 4 / e)) - (2 * S2 + V(s, 8 + 4 / e, 4 * e)))
    / 4
)
H = (e * (4 * g + 8 * e + 8 * g * b) - (4 * g - 4) / e) / 12
R0 = factor(R.subs(z, 0))
R1 = factor(R.diff(z).subs(z, 0))
H0 = factor(H.subs(z, 0))
H1 = H.diff(z)


def mean(y):
    return factor(integrate(expand(y), (v, 0, 1)))


L = symbols("L")
U = e + (1 - e) * v**2
F = integrate(expand(R0), v)
poly, rem = div(expand(-2 * (1 - e) * v * F), U, v)
BB = factor(-(mean(R1) - H1 + mean(poly) + rem * L) / 8)
P = 3 + 17 * e - 22 * e**2 + 38 * e**3
Q0 = -1 + 15 * e - 72 * e**2 + 22 * e**3
J1 = -2 * g * (72 * e**3 + 270 * e**2 + 158 * e + 13) / (45 * e)
assert factor(mean(R0) - H0) == 0
assert factor(H0 - (2 * e**2 - e + 2) / (3 * e)) == 0
assert factor(mean(R1) - H1 - J1) == 0
assert factor(rem + P / (3 * g)) == 0
assert factor(mean(poly) + J1 + Q0 / (3 * g)) == 0
assert factor(BB - (P * L + Q0) / (24 * g)) == 0

# Expansion in the original round coordinate, using the integral for L.
x, h = symbols("x h", positive=True)
L4 = sum(mean((1 - v**2) ** i) * (1 - e) ** i for i in range(5))
beta0 = ((2 * e**2 + 2 * e - 1) * L - (2 * e**2 + 1)) / (4 * (1 - e) * sqrt(e))


def round_head(f):
    val = factor(f.subs(L, L4)).subs(e, (1 - x) / (1 + x))
    return series(val, x, 0, 4).removeO().expand()


assert round_head(beta0) == -6 * x / 5 - 52 * x**2 / 105 - 107 * x**3 / 105
assert (
    round_head(BB / e ** Rational(3, 2))
    == -59 * x / 15 - 976 * x**2 / 315 - 193 * x**3 / 42
)
endpoint = {e: h**2, L: acos(h) / (h * sqrt(1 - h**2))}
assert series((e * beta0).subs(endpoint), h, 0, 2).removeO() == -pi / 8
target = -pi / (16 * h**2) + 1 / (6 * h) - 43 * pi / 96 + h / 3 - 73 * pi * h**2 / 384
assert (series(BB.subs(endpoint) / h, h, 0, 3).removeO() - target).expand() == 0
print("B.61: field coefficient, boundary, division and both expansions pass")

delta = (pi / 2 - atan(x) - x / (1 + x**2)) / 4
miss = (x + (1 - x**2) * (pi / 2 - atan(x))) / 8
assert factor(delta.diff(x) + 1 / (2 * (1 + x**2) ** 2)) == 0
assert factor(miss.diff(x) + x * delta) == 0
assert miss.subs(x, 0) == pi / 16
assert 43 * pi / 96 - 5 * pi / 16 == 13 * pi / 96
print("B.62: profile primitive and sum-rule constants pass")

D = 1 - e
assert expand(P - (3 + 20 * e) * D - (-2 * e**2 + 38 * e**3)) == 0
assert expand(Q0 - (-1 + 14 * e - 58 * e**2) * D + 36 * e**3) == 0
F = Rational
pl, pu = F(314, 100), F(22, 7)
assert F(177, 100) ** 2 < pl
assert F(458, 100) ** 2 < 21
assert pu * 13 / 96 < F(".43") and pu * 73 / 384 < F(".60")
assert (F(15, 16) + F(60, 8) + 3 + 38) * pu / 48 < F("3.25")
assert (F(24, 15) + F(40, 3) + 2 + 58) / 24 < F("3.13")
assert F(74, 24) < F("3.09")
b0, u = F(3, 250), F(".11")
assert F(".1095") ** 2 < b0 < u**2
assert u / 3 + F(".60") * b0 + F("3.13") * u * b0 + F("3.25") * b0**2 + F(
    "3.09"
) * u * b0**2 < F(".05")
assert 21 * b0 < F(".51") ** 2
assert 2 * F(".1095") * (1 - 21 * b0 * F(".51") / (3 * F("1.77"))) > F(".21")
bounds = list(map(F, (".534", ".126", ".037", ".014", ".006")))
for i, bound in enumerate(bounds):
    nu = F(1, 2) + i
    full = 2 * factorial(i + 1) / (nu * 21**i * F("4.58") * F("1.77"))
    assert full - (F(".21") if i == 0 else 0) < bound**2
assert (bounds[0] / 3) ** 2 + (F(".60") * bounds[1]) ** 2 < F(".194") ** 2
assert F(".135") + F(".194") + sum(
    F(k) * w for k, w in zip(("3.13", "3.25", "3.09"), bounds[2:])
) < F(".52")
print("B.63: pointwise and weighted norm budgets pass")

assert 820**2 * 32 < 4640**2
assert 2 + 8 * sum(factorial(2 * i) / pl ** (2 * i) for i in range(1, 13)) < 10**13
assert 8000 / F(".1095") + 1 < 74000
assert F(4640 * 10**13 * 74000**2, 22 * 20**24) < F("0.000001")
C, radius = F(181, 19), F(180, 19)
a0, a1, offset = F(".1095"), F(".837"), F(".107")
assert a1**2 > F(".7") and offset + 512 * (a0 - offset) > a1
for x0 in (a0, a1):
    assert (C * x0 - 1 - x0**2) / (2 * C) > F(".4") * (x0 - offset)
assert a1 + F(3, 8) * (a1 - offset) < F("1.2")
assert F(".19") * radius * F(".025") * (a0 - offset) / (F(".81") * F("2.2") ** 2) > F(
    ".00001"
)
assert 1 + F("1.1") ** 6 * 647 * 10**9 * 317 < 10**15
assert 1 + 4 * F("4.59") * F("1.2") / F("1.77") < 15
assert 8 * 10**47 < 2**160 and 2 / b0**2 < 10**6
assert F(".995") ** 2 > F(".99") and F(".996") ** 2 + F(1, 10**7) < 1
print("B.64: spacing remainder, ellipse and Gauss error constants pass")

# B.65--B.66. Rational bounds on the whole ray segment, not a grid.
assert factor(delta.diff(x, 3) - (2 - 10 * x**2) / (1 + x**2) ** 4) == 0
assert factor(delta.diff(x, 4) - (-36 * x + 60 * x**3) / (1 + x**2) ** 5) == 0
assert factor(delta.diff(x, 5) - (-36 + 504 * x**2 - 420 * x**4) / (1 + x**2) ** 6) == 0


def moment(i, j):
    from sympy import gamma

    a = F(i + 1, 2)
    return gamma(a) * gamma(j - a) / (2 * factorial(j - 1))


m3 = 64 * (2 * moment(0, 4) + 10 * moment(2, 4))
m4 = 32 * (36 * moment(2, 5) + 60 * moment(4, 5))
m4a = 32 * (36 * moment(1, 5) + 60 * moment(3, 5))
m5 = 64 * (36 * moment(1, 6) + 504 * moment(3, 6) + 420 * moment(5, 6))
assert m3 == 40 * pi and m4 == 45 * pi and m4a == 224
assert F(2, 3) * (4 * m4a + m5) < 1590
assert (2 + b0) / (6 * (1 - b0) ** 2) < F(".35")
assert F("1.05") + F(4, 720) < F("1.06")
assert (
    (85 * pu + 1590 * u) / 720
    + F("1.06") * u
    + F("3.13") * u
    + F("3.25") * u**2
    + F("3.09") * u**3
) < F("1.2")
assert F(2, 3) / 4 == F(1, 6)
for H, k, d0, lim in (
    (-2 * delta / 3, 11 * pi / 24, F(17, 36), 31 * pi / 96),
    (2 * x * delta.diff(x) / 3, 7 * pi / 12, F(43, 36), 43 * pi / 96),
):
    f = x * delta.subs(x, h * x) + H.subs(x, h * x)
    boundary = (
        -f.subs(x, 0) / 2
        - f.diff(x).subs(x, 0) / 12
        + f.diff(x, 3).subs(x, 0) / 720
        - f.subs(x, 1)
    )
    shape = boundary - 43 * pi / 96 + h / 3 + k - d0 * h
    assert series(shape, h, 0, 2).removeO().expand() == 0
    assert k - 13 * pi / 96 == lim
    assert u * (d0 + F(".198")) ** 2 < 2 * (13 * pl / 96) * (d0 / 2 - F(".132"))
assert 13 * pu / 96 + F("1.57") < 2
print("B.65--B.66: profile derivatives, moments, endpoint costs and limits pass")
print("No assertion on G, the residual supremum or the global sign.")
