"""Exact algebra for matching the moving scales. No tower or numerical quadrature."""

from sympy import (
    I,
    Rational as Q,
    Symbol,
    acos,
    bernoulli,
    diff,
    factorial,
    pi,
    series,
    simplify,
    sqrt,
    symbols,
)

if not __debug__:
    raise RuntimeError("Assertions must be enabled")


def zero(expression):
    residue = simplify(expression)
    assert residue == 0, residue


# At a heavy slot the two link squares differ only at order s.
N, k, z, d = symbols("N k z d")
eta = z / N
v = 1 - (2 * k + 1) / N
D = N * z * (1 - v**2) + z**2 * v**2 - eta
bp = z * (k + 1) * (1 - (k + 1) / N)
bm = z * k * (1 - k / N)
zero(2 * (bp + bm) - D + (z * v) ** 2)
zero(bp - bm - z * v)
zero(D.subs(k, k + 1) + D.subs(k, k - 1) - 2 * D + 8 * eta * (1 - eta))
root = sqrt(1 + d)
zero(diff(d / (root * (1 + root)), d) - 1 / (2 * root**3))
x, Y = symbols("x Y")
zero(
    diff(x / ((1 + Y) * sqrt(1 + Y * (1 - x**2))), x)
    - (1 + Y * (1 - x**2)) ** Q(-3, 2)
)
print("Heavy links, opposite displacements and smooth integral pass")

# On the regular part expand K at w=0, then verify the OTHER axis
# by differentiating in Z at Z=0. A'(w)=(1/(1+w)-A(w))/(2w).
w, Z, A = symbols("w Z A")
e = w * Z
R2 = 1 + (1 - w) * Z
q = w * R2 / (1 - e)


def bracket(value):
    return 1 / (1 + w * (1 - e)) - (1 - 2 * e) / (1 - e) * value


zero(bracket(1).subs(w, 0))
K0 = sqrt(1 + Z) * diff(bracket(1 - q / 3), w).subs(w, 0)
zero(K0 - sqrt(1 + Z) * (4 * Z - 2) / 3)
V00 = diff(K0, Z).subs(Z, 0)
zero(V00 - 1)
V0 = (K0 - K0.subs(Z, 0)) / Z
primitive = z**2 / 6 + (1 - (1 + z**2) ** Q(3, 2)) / (6 * z)
zero(diff(primitive, z) - z / 3 + V0.subs(Z, z**2) / 4)

Alinear = A + (q - w) * (1 / (1 + w) - A) / (2 * w)
Klinear = sqrt(R2) * bracket(Alinear) / (w * (1 - e))
Vw = diff(Klinear, Z).subs(Z, 0)
Y = 1 / w
J = (Y + Q(1, 3)) / (1 + Y) ** 2
B = (1 - A) / 8 + (15 * Y + 25) / (24 * (1 + Y) ** 2)
zero(1 / (1 + Y) - J / 4 - (Vw - V00) / 4 - B)
print("Both axes of the regular difference quotient pass")

# The two singular powers cancel, including the axial term.
xi = Symbol("xi", positive=True)
e = xi**2
L = acos(xi) / (xi * sqrt(1 - e))
beta = xi * ((2 * e**2 + 2 * e - 1) * L - (2 * e**2 + 1)) / (4 * (1 - e))
phase = (1 - 2 * e) / (1 - e) ** Q(3, 2)
total = pi * N * xi**3 / 4 + pi * N * (1 - phase) / (8 * xi)
total -= N * (beta + pi / 8) / xi
zero(series(total, xi, 0, 4).removeO() - N * xi**2 / 3)

# Inward midpoint terms, the conversion in the tail, and Delta at infinity.
for j, expected in [(2, Q(1, 6)), (4, -Q(7, 360))]:
    zero(-2**j * bernoulli(j, Q(1, 2)) / factorial(j) - expected)
s, r = symbols("s r", positive=True)
zero((s**4 / r) * xi**3 / (xi**2 * s**3) - xi * s / r)
delta_at_inverse = (x - x**3 / 3 - x / (1 + x**2)) / 4
zero(series(delta_at_inverse, x, 0, 4).removeO() - x**3 / 6)
zero(N / (6 * xi * (N * xi) ** 3) - 1 / (6 * (N * xi**2) ** 2))
print("Half powers, inward midpoint terms and normalization pass")

# Restore the first cell locally, and check the exchange of the two corrections.
p = Symbol("p")
Rp = sqrt(1 + 2 * p * z + z**2)
zero(diff(Rp**3 / (6 * z), p) - Rp / 2)
zero(diff(Rp, p, 4) + 15 * z**4 / Rp**7)
approx = primitive + diff(Rp, p).subs(p, 0) / 12
zero(series(approx, z, 0, 3).removeO() + z / 6 - z**2 / 6)
zero(series(B.subs(A, 1 - w / 3), w, 0, 2).removeO() - 2 * w / 3)
u = Symbol("u", positive=True)
omega = (-1 + I * sqrt(3)) / 2
H = (2 / (omega * u**2) + omega * u) / 3
zero(H + (2 / u**2 + u) / 6 - I * sqrt(3) * (u - 2 / u**2) / 6)
zero(H.subs(u, 2 ** Q(1, 3)) + 2 ** Q(1, 3) / 3)
print("Balance position and complex phase pass; no analytic error constant tested")

# One moving cutoff: the second-order primitive, not its derivative, survives.
M, alpha = symbols("M alpha", nonzero=True)
edge = (M - 1) * xi**2
zero((-edge / 6 + edge**2 / 6) / xi + (M - 1) * xi / 6 - (M - 1) ** 2 * xi**3 / 6)
mass_error = alpha**3 * u**2 / 6 - 2 / (3 * alpha * u)
zero(diff(mass_error, u) - alpha * (2 / (alpha**2 * u**2) + alpha**2 * u) / 3)
zero(6 * alpha * u * mass_error - (alpha**4 * u**3 - 4))
zero(mass_error.subs({alpha: 1, u: 4 ** Q(1, 3)}))
zero(((1 + I * sqrt(3)) / 2) ** 3 + 1)
print("Local and accumulated balance identities pass")
