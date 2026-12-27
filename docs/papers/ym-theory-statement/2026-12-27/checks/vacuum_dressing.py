"""Formal checks for Appendix D, not a check of interacting spectral bounds.

No files, numerical spectra, samples, or extrapolations are used.
"""
from collections import Counter

import sympy as s


def equal(a, b):
    delta = s.simplify(a-b)
    if delta != 0:
        raise ArithmeticError(delta)


def logarithms():
    # Coefficients of log(sigma) in units of Vol/(16 pi^2).
    kappa = s.Integer(2)
    ell = 1/(16*s.pi**2)
    heat = 1/(4*s.pi)**s.Rational(3,2)
    # x(1-x) integrated from zero to one.
    time_weight = s.Rational(1, 2)-s.Rational(1, 3)
    pair = -4*kappa*heat*time_weight/(4*s.sqrt(s.pi))
    # 1/2 times the difference of the two inverse-power primitives.
    subtracted = (2-s.Rational(2,3))/2
    contact = -3*kappa*(2-subtracted)*heat/(2*s.sqrt(s.pi))
    static = s.Rational(44, 3)*heat/(4*s.sqrt(s.pi))
    equal(pair/ell, -s.Rational(2, 3))
    equal(contact/ell, -8)
    equal((pair-contact)/ell, s.Rational(22, 3))
    equal(pair-contact, static)


def commutator():
    # Take the cyclic trace, commuting only S and E=exp(-r D).
    # Every monomial here has two X letters; canonicalize the two gaps.
    def trace(word):
        prefix, left, suffix = word.split('X')
        right = suffix+prefix
        return tuple(sorted((''.join(sorted(left)), ''.join(sorted(right)))))

    coeff = Counter()
    for u, a in [('XS', 1), ('SX', -1)]:
        for v, b in [('XSE', 1), ('SEX', -1)]:
            coeff[trace(u+v)] += a*b
    coeff[trace('SXSXE')] -= 2
    coeff[trace('XXSSE')] += 2
    if any(coeff.values()):
        raise ArithmeticError(coeff)


def chart():
    g, omega, linear, bracket, z = s.symbols('g omega l b Z', positive=True)
    f = omega*linear-g*bracket
    equal((2*omega*(2*g*linear)-(2*g)**2*bracket)**2, 16*g**2*f**2)
    equal(z*f**2, (omega*s.sqrt(z)*linear-(g/s.sqrt(z))*z*bracket)**2)
    b, d, gamma = s.symbols('b d gamma')
    pair = 2*omega*s.sqrt((1+gamma*b)/(1+gamma*d))
    equal(s.diff(pair,gamma).subs(gamma,0), omega*(b-d))


def dynamic():
    a, b, x, z = s.symbols('a b x z', positive=True)
    q = x*a*a+(1-x)*b*b-x*(1-x)*z
    qp = s.diff(q,x)
    disc = 4*z*b*b-qp.subs(x,0)**2
    primitive = 2*qp/(disc*s.sqrt(q))
    equal(s.diff(primitive,x)*q**s.Rational(3,2), 1)
    integral = primitive.subs(x,1)-primitive.subs(x,0)
    delta = a+b
    equal(integral, 2*delta/(a*b*(delta**2-z)))
    response = s.cancel((integral-integral.subs(z,0))/(8*z))
    equal(response, 1/(4*a*b*delta*(delta**2-z)))
    equal(response-response.subs(z,0), z/(4*a*b*delta**3*(delta**2-z)))


if __name__ == "__main__":
    for check in (logarithms, commutator, chart, dynamic):
        check()
        print(check.__name__, "OK")
