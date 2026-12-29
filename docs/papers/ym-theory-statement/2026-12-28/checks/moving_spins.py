"""Exact identities in the moving-spin proof. No spectral samples or quadrature."""

from sympy import (
    I,
    Matrix,
    Rational as R,
    Symbol,
    acos,
    atan,
    eye,
    expand,
    factor,
    factorial,
    gamma,
    integrate,
    pi,
    series,
    sqrt,
    symbols,
)

if not __debug__:
    raise RuntimeError("Assertions must be enabled")


def zero(expr):
    assert factor(expr) == 0, factor(expr)


# Both orders of a transverse spin insertion at a scalar edge.
a, c, x = symbols("a c X")
b = a + c
d = 2 * x + 2 * a + a * a
f = 2 * x - 2 * b + b * b
V = -2 * a * a / d**2
W = -2 * b * b / f**2
U = (2 - b - 2 * x / f) / f
L = (2 + a - 2 * x / d) / d
edge = V * U + L * W + 2 * x / (d * f) * ((1 + 2 * a / d) * (1 - 2 * b / f) - 1)
P = a * b * (a * a + b * b - 4 * c + 4 * x + 8) + 2 * c * x
zero(edge - 2 * a / d**2 + 2 * b / f**2 + 2 * c * P / (d * f) ** 2)
zero(-4 * a / d**2 + 4 * a * a / ((a + c) * d**2) + 4 * a * c / ((a + c) * d**2))
# The actual inverse on the physical subspace in one slot.
p, q = symbols("p q")
z = (p**2 - q**2) / 2
ds = p**2 + q**2 + z**2
curl = Matrix([[-z, -p, 0], [-p, -2, -q], [0, -q, z]])
g = Matrix([p, -z, -q])
proj = eye(3) - g * g.T / ds
inv = (curl + 2 * proj) / ds
for entry in curl * inv - proj:
    zero(entry)
# Reversing the two extreme signs.
v, w = 2 + a, a + c
extreme = (
    1 + (w * w - 2 * c * c) / (a * v) - 2 * (w + v + c) ** 2 / (v * (v * v - w * w))
)
zero(extreme.subs(c, 0))
zero(extreme.diff(c).subs(c, 0) + 1)
print("Signed edge, inverse curl, boundary and extreme corrections pass")

# The heavy root and the factor from its logarithmic derivative.
X, l = symbols("X l")
root = sqrt(1 + X)
heavy = -1 - root
zero(-1 / (heavy * (2 * heavy + 2)) + 1 / (2 * root * (1 + root)))
ff = 1 / (root * (1 + root))
zero((X * ff).diff(X) - 1 / (2 * root**3))

# Reconstruct the h^2 single-slot coefficient from the two links.
h, t, v, s = symbols("h t v s")
L0 = t * (1 - v * v)
j = t**2 * v * v - t
d0 = L0 + h * h * j
g2, g3, g4 = symbols("g2 g3 g4")
coeff = 2 * j * g2
for sign in (-1, 1):
    d1 = d0.subs(v, v + 2 * sign * h)
    step = d1 - d0
    link = t * (1 - (v + sign * h) ** 2)
    # Divided difference of g', expanded about L0.
    dd = g2 + (j * h * h + step / 2) * g3 + step**2 * g4 / 6
    coeff += expand(link * dd).coeff(h, 2)
zero(
    coeff
    - (
        2 * (j - t) * g2
        + (2 * L0 * j - 4 * t * L0 + 8 * t * t * v * v) * g3
        + R(16, 3) * t * t * v * v * L0 * g4
    )
)
rr = (1 + t) / (1 + t * s * s)
V = coeff.subs({g2: -R(1, 2), g3: R(3, 4) / rr, g4: -R(15, 8) / rr**2})
# dv = R^3/(1+t) ds; R^{-3} was factored from the three derivatives.
V = V.subs(v**2, rr * s * s) / (1 + t)
poly = (
    t
    * (20 * t**2 * s**4 - 11 * t**2 * s**2 + t**2 + 18 * t * s**2 - 3 * t + 5)
    / (2 * (1 + t) ** 2)
)
zero(V - poly + t / (2 * (1 + t * s * s)))
zero(
    integrate(poly, (s, 0, 1))
    - 2 * t / 3
    + 4 * t / (1 + t)
    - 4
    - (t * t - 13 * t - 24) / (6 * (1 + t) ** 2)
)
print("Heavy residue, scalar shifts, change of variable and midpoint term pass")

y = Symbol("y", positive=True)
e = y**2
beta = (
    y
    * ((2 * e**2 + 2 * e - 1) * acos(y) / (y * sqrt(1 - e)) - (2 * e**2 + 1))
    / (4 * (1 - e))
)
zero(series(beta, y, 0, 3).removeO() + pi / 8 - pi * y * y / 16)
F = -y * (pi / 2 - atan(y)) / 8 - (y**4 - 13 * y**2 - 24) / (24 * (1 + y * y) ** 2)
B1 = (1 - y * (pi / 2 - atan(y))) / 8
B2 = R(5, 8) / (1 + y * y)
B3 = R(5, 12) / (1 + y * y) ** 2
B = B1 + B2 + B3
zero(B - F - R(1, 6))
zero(B.subs(y, 0) - R(7, 6))
zero(B.diff(y).subs(y, 0) + pi / 16)
zero(B.diff(y, 3).subs(y, 0))


def moment(i, j):
    a = R(i + 1, 2)
    return gamma(a) * gamma(j - a) / (2 * factorial(j - 1))


zero(
    integrate(pi * s / 16, (s, 0, 1))
    + R(5, 8) * moment(0, 1)
    + R(5, 12) * moment(0, 2)
    - 43 * pi / 96
)
total = 0
for term, j0 in ((B1, 4), (B2, 5), (B3, 6)):
    poly = factor(term.diff(y, 4) * (1 + y * y) ** j0).expand().as_poly(y)
    for (i,), k in poly.terms():
        total += 2**j0 * abs(k) * moment(i, j0)
zero(total - 1855 * pi / 2)
N = Symbol("N")
zero(
    (1 / (1 + (N - 2) * e) - 1 / (1 + (N - 1) * e)) / e
    - 1 / ((1 + (N - 2) * e) * (1 + (N - 1) * e))
)
print("Profiles, exact integral 43*pi/96, fourth derivative costs and telescope pass")

# Uniform majorants use only rational upper bounds.
b0, u, pu = R(3, 250), R(".11"), R(22, 7)
assert u**2 > b0
assert 85 * pu / 720 + R(".35") * u < R(".41")
assert 3 / (4 * (1 - b0)) + 5 * (2 + b0) / (12 * (1 - b0) ** 2) < R("1.65")
assert R("1.65") * u + 1855 * pu * b0 / 1440 < R(".24")
assert R("3.13") * u + R("3.25") * b0 + R("3.09") * u * b0 < R(".40")
zero(R(1, 3) + R(1, 2) - R(7, 4) + R(11, 12))
zero(-R(73, 384) + R(13, 192) + R(47, 384))
C, A = R(".426"), R(".101")
assert 13 * pu / 96 < C and 11 * u / 12 < A
assert A + 47 * pu * b0 / 384 < 13 * R("3.14") / 96
assert C**2 + C * A + A**2 < (R(".5") - R("1.05") * b0) ** 2
print("Uniform comparison < 1/2: rational budgets pass")

# Linear scale. Use the transverse Schur complement before forming the trace.
lam, a, c, Y, Z = symbols("lam a c Y Z")
L = lam + c
M = -Matrix([[L, -I * a], [I * a, L]]).inv() * Matrix([I * Z, -I * Y])
zero(
    a * M[0] / lam
    + I * M[1]
    + ((L + a * a / lam) * Y + I * a * (1 + L / lam) * Z) / (L * L - a * a)
)
k, fm, f0, fp = symbols("k fm f0 fp")
zero(
    f0
    + (k * (f0 - fm) + (k + 1) * (fp - f0)) / 2
    - ((k + 1) * (fp + f0) - k * (f0 + fm)) / 2
)
N, m, e = symbols("N m e")
link = ((N * N - 1) / 4 - m * (m + 1)) / (2 * m + 1)
zero(
    2
    + 2 * (link - link.subs(m, m - 1)) / (1 - e)
    - (1 - 2 * e - N**2 / (4 * m**2 - 1)) / (1 - e)
)
C, D, v = symbols("C D v", positive=True)
Rv = sqrt(C - D * v**2)
zero((Rv / (C * v)).diff(v) + 1 / (v**2 * Rv))
sv = Rv / v
zero((-(sv**3 / 3 + D * sv) / C**2).diff(v) - 1 / (v**4 * Rv))
z, h = symbols("z h", positive=True)
R2 = sqrt(1 + 4 * z + z * z)
P0 = 1 + z + z * z / 6 + (1 - R2**3) / (6 * z)
zero(
    P0.diff(z)
    - (z / 3 - 1 / (6 * z**2) - R2 * (z * z - 1) / (4 * z**2) - R2**3 / (12 * z**2) + 1)
)
zero(series(P0, z, 0, 2).removeO() + z / 4)
zero(series(P0.subs(z, 1 / h), h, 0, 1).removeO() + R(1, 4))
zero(-R(1, 4) + R(1, 12) + R(1, 6))
# Coefficient from the linear term in R in the truncated integral.
zero(
    factor(
        ((1 / (1 + z / h - z * h) - (1 - 2 * z * h) / (z / h * (1 - z * h))) / h**2)
    ).subs(h, 0)
    - (z * z - 1) / z**2
)
print("Linear scale: Schur row, end telescope, midpoint, primitive and limits pass")

# Fixed band. The leading singular Riemann sum and the half-power cancellation.
s = Symbol("s", positive=True)
primitive = 2 * (2 * s - 1) / sqrt(s * (1 - s)) + 2 / sqrt(s) - 2 / sqrt(1 - s)
zero(
    primitive.diff(s)
    - (s * (1 - s)) ** (-R(3, 2))
    + s ** (-R(3, 2))
    + (1 - s) ** (-R(3, 2))
)
zero(primitive.limit(s, 0, dir="+") + 2)
zero(primitive.limit(s, 1, dir="-") - 2)
ell = 1 / s - s
zero((-R(1, 2) + 1 - R(2, 3)) * ell.diff(s, 3) - 1 / s**4)
zero(
    series(beta, y, 0, 5).removeO()
    + pi / 8
    - pi * y**2 / 16
    + y**3 / 3
    - 25 * pi * y**4 / 64
)
zero(
    series((1 - 2 * s) / (1 - s) ** R(3, 2), s, 0, 3).removeO()
    - 1
    + s / 2
    + 9 * s**2 / 8
)
zero(R(1, 4) + R(9, 64) - R(25, 64))
print("Fixed-band identities and cancellation 1/4 + 9/64 - 25/64 pass")
print("No enclosure of the tower error E or the outer finite sum G.")
