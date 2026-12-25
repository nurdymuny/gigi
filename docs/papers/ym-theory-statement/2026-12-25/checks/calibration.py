"""Exact algebra checks for The Lowest Note, sections 5.1 and C.5.

Run: python -I -B checks/calibration.py   (requires SymPy).
No external data. These checks do not solve the nonlinear flow, reproduce
a Fock-space calculation or address removal of the ultraviolet cutoff.
"""

import sympy as sp


def equal(lhs, rhs):
    difference = sp.cancel(lhs - rhs)
    if difference != 0:
        raise AssertionError(difference)


u, lam, g, variance = sp.symbols("u lambda_1 g d_s", positive=True)
t = u**2
v = 1/u

# Section 5.1: eliminate the intermediate coefficients in the projection.
alpha, beta = 1/(2*u), 1/(2*v)
a, b = 2/(u*v), 2/u**2
p, e2 = 2*b/(u-v), -2*(a+b)
m, n = 2*(a+b)/(u+2*v), 4*b/(3*u)
j0 = (2*p + 4*e2/u + 10*m + 5*n)/u
e4 = -(m*(30*beta**2 + 40*alpha*beta)
       + 10*n*(alpha*beta + alpha**2)
       + 2*j0*(alpha+beta) + 2*e2*(a*beta+b*alpha))
equal(e2, -4*(1+1/t))
equal(e4, -(t+1)/u*(22 + 4/t - 4/t**2 + 8/(t*(t-1))))
equal(e4.subs(u, sp.sqrt(3)), -872/(9*sp.sqrt(3)))
print("5.5: signed projection and specialization agree")

# C.5: start with the components of M and the matrix of the scalar
# Laplacian, without using the proposed formula for the contracted rows.
axial, y, z = [sp.Matrix(sp.symbols(name+"1:4")) for name in ("a", "y", "z")]
M = [2*g*row for row in (axial, y, z)]
identity = sp.eye(3)
laplacian = sum((r.dot(r)*identity-r*r.T for r in M), sp.zeros(3))
# chi(X) = I - X + O(X^2). O(X^2) starts at relative order g^4.
filtered = []
for i in (1, 2):
    magnetic = -2*v*M[i] + M[(i+1) % 3].cross(M[(i+2) % 3])
    filtered.append(-(identity-2*laplacian/lam)*magnetic/(2*v))
scaled = (filtered[0]+sp.I*filtered[1])/(2*g*sp.sqrt(2))
parts = [scaled.applyfunc(lambda e: sp.expand(e).coeff(g, k)) for k in range(4)]
coeff = [sum(parts[i].dot(parts[k-i]) for i in range(k+1)) for k in range(4)]

B = (y+sp.I*z)/sp.sqrt(2)
W = B.dot(B)
S = axial.dot(axial)*W-axial.dot(B)**2
T = axial.dot(y.cross(z))
A = t+16/lam
for actual, expected in zip(coeff, (W, 0, -A*S, -32*u*W*T/lam)):
    equal(actual, expected)
# A concrete nonzero relative cubic coefficient: -96*u/lambda_1.
axes = dict(zip(list(axial)+list(y)+list(z), (1, 0, 0, 0, 2, 0, 0, 0, 1)))
equal(coeff[3].subs(axes), -96*u/lam)
print("C.5: relative orders 0 through 3 agree; the cubic is not identically zero")

# Conditional Gaussian expectation on a homogeneous quadratic is d_s/2
# times its ordinary Laplacian. Squaring the insertion gives a factor of
# two; correcting either end of the correlator gives another two.
mean2 = variance/2 * sum(sp.diff(coeff[2], variable, 2) for variable in axial)
equal(mean2, -2*variance*A*W)
dh = -8*variance*A
equal(4*mean2, dh*W)
s = sp.symbols("s", positive=True)
ds = sp.erfc(u*sp.sqrt(8*s))/(2*u)
equal(ds.subs(s, 0), 1/(2*u))
equal(sp.diff(ds, s), -8*sp.exp(-8*s*u**2)/(2*sp.sqrt(8*sp.pi*s)))
r_change = (dh/4).subs({variance: ds, lam: 2+1/t})
fixed = r_change.subs({s: sp.Rational(1, 32), u: sp.sqrt(3)})
equal(fixed, -23*sp.sqrt(3)/7*sp.erfc(sp.sqrt(3)/2))
print("C.5: axial contraction, heat-integral derivative and initial value agree")
print("t=3, s=1/32, change in r only:", sp.N(fixed, 15))

r_row = 16*alpha*beta**2/4
r_full = r_row+r_change.subs(s, 0)
equal(r_full, -u*(2*t+33)/(2*(2*t+1)))
for label, rate, numerator, denominator in (
    ("row", r_row, -800, 9), ("magnetic", r_full, -8912, 63)
):
    answer = sp.simplify((e4-e2*rate).subs(u, sp.sqrt(3)))
    equal(answer, numerator/(denominator*sp.sqrt(3)))
    print("t=3, s=0,", label, "J+Lr:", answer, "=", sp.N(answer, 15))
