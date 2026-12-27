"""Exact algebra for The Lowest Note, B.10 and B.11 (SymPy, no input data).

The text differentiates spin matrix elements via eigenvectors. This check
instead uses the characteristic polynomial and the middle diagonal entry
of the spectral projector. It checks the algebra, not the heat estimates
or the justification for exchanging limits.
"""

from sympy import Matrix, Poly, Rational as Q, cancel, diff, symbols


def equal(a, b):
    if cancel(a - b) != 0:
        raise ArithmeticError((a, b))


# r = sqrt(t), L0 = ell(ell+1). Only products of the two off-diagonal
# entries are needed. A diagonal similarity makes the upper ones unity.
L0, m, r, lam = symbols("L0 m r lam")
L = Matrix([
    [-2*m/r, 1, 0],
    [2*(L0-m*m+m), -2*r, 1],
    [0, 2*(L0-m*m-m), 2*m/r],
])
quad = lam**2 + 2*r*lam - 4*L0 + 4*(1-r**-2)*m**2
equal((lam*Matrix.eye(3)-L).det(), lam*quad)
projector = (L*L + (lam+2*r)*L)/(2*lam*(lam+r))
on_shell = (lam**2+2*r*lam)/4 + (1-r**-2)*m**2
equal(projector[1, 1].subs(L0, on_shell),
      (lam**2-4*m**2/r**2)/(2*lam*(lam+r)))
equal((projector[0, 0]-projector[2, 2]).subs(L0, on_shell), -2*m/(r*lam))

# At |m|=ell and ell+1 remove the missing helicities. The surviving
# eigenvalues obey the same quadratic and the two weights agree.
ell = symbols("ell")
for weight, root, axial, spin in [
    (ell, -2*(r+ell/r), r**2/(r**2+ell), ell/(r**2+ell)),
    (ell+1, -2*(ell+1)/r, 0, 1),
]:
    equal(quad.subs({L0: ell*(ell+1), m: weight, lam: root}), 0)
    equal(((lam**2-4*m**2/r**2)/(2*lam*(lam+r))).subs({lam: root, m: weight}), axial)
    equal((-2*m/(r*lam)).subs({lam: root, m: weight}), spin)

# x=m^2, lambda=-p at t=1. Use dr/dt=1/2 and implicit differentiation.
p, x, z, w = symbols("p x z w")
dl = cancel((-diff(quad, r)/(2*diff(quad, lam))).subs({lam: -p, r: 1, m**2: x}))
equal(dl, (4*x-p)/(2*(p-1)))
den = p*(p-2)-4*(1-r**-2)*x
B = (lam**2-4*x/r**2)/(2*lam*(lam+r))
C = (2*lam-2*r)**2 * 4*x/(r*lam)**2
T = 2*(1-B) + (2*lam**2-16*r**2)*B/den
R = T - (1+2*z)*C/(2*lam**2)
at_one = {r: 1, lam: -p}
R0 = cancel(R.subs(at_one))
dot_R = cancel(diff(R, r).subs(at_one)/2 + diff(R, lam).subs(at_one)*dl)
terms = Poly(cancel(3*dot_R - (Q(9, 2)+z-3*(1+2*z)*dl/p)*R0), x)
if terms.degree() != 2:
    raise ArithmeticError("Expected moments only through m^4")
H = p*(p+2)/4
mean = terms.nth(0) + H*terms.nth(1)/3 + H*(3*H-1)*terms.nth(2)/15
F = cancel((p**2-1)*mean/16)
equal(F.subs(p, -2)/2, -Q(17, 32))


def pair(a):
    return 1/(w-a)+1/(w+a)-2/w


U = -(2*z-9)*(z-1)/15
V = -(32*z**2+50*z)/15
E = ((20*z+9)*pair(2)/40 - Q(6, 5)*pair(1)
     + (22*z**2-13*z-24)/(15*w**3) + (2*z+1)*(2*z+5)/(5*w**5))
equal((F.subs(p, w)+F.subs(p, -w))/w, w*U+V/w+E)
equal(U.subs(z, 1), 0)
equal(V.subs(z, 0), 0)
equal(diff(V, z).subs(z, 0)/2, -Q(5, 3))
equal(E.subs(z, 0), Q(9, 40)*pair(2)-Q(6, 5)*pair(1)-8/(5*w**3)+1/w**5)
constant = (-Q(17, 32) - (Q(1, 12)+3)*U.subs(z, 0) + diff(V, z).subs(z, 0)/2
            + Q(9, 40)*Q(11, 12) - Q(6, 5)*Q(1, 6)
            + Q(8, 5)*Q(9, 8) - Q(33, 32))
equal(constant, Q(41, 96))
print("Exact reduction: 41/96 + zeta(5) - 8*zeta(3)/5.")

# Common reading before the stretch derivative (Proposition B.11).
base = Poly(R0, x)
if base.degree() != 1:
    raise ArithmeticError("Expected only constant and second moment")
band = cancel((p**2-1)*(base.nth(0)+H*base.nth(1)/3)/8)
equal(band.subs(p, -2)/2, Q(3, 16))
equal((band.subs(p, w)+band.subs(p, -w))/w,
      w*(1-z)/3-pair(2)/4-(Q(11, 6)+4*z/3)/w+5*(1+2*z)/(6*w**3))
equal(Q(3, 16)-Q(37, 36)-Q(11, 48)-Q(2, 3)+Q(11, 4)-Q(5, 6)*Q(9, 8),
      Q(11, 144))
equal(Q(3, 8)-Q(5, 2)-Q(25, 24)+Q(35, 12), -Q(1, 4))
equal(-2-Q(5, 6), -Q(17, 6))
print("Round control: paired coefficients and rational terms agree.")
