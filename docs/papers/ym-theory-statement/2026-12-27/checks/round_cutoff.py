"""Formal series for Proposition B.12. No archived readings or sampling.

Use the non-exponential part of the Poisson formula. The estimate of
the omitted part and justification of the recurrences are in the text.
"""

from sympy import (EulerGamma, Rational as Q, diff, expand, factorial,
                   integrate, log, pi, sqrt, symbols, zeta)

b = symbols("b", positive=True)
g = -2/sqrt(pi)


def Z(expr):
    return expand(-b*diff(expr, b)/2)


def twice(rhs, val, slope):
    # Both primitives of this polynomial have zero constant term.
    return val + b*slope + integrate(integrate(expand(rhs), b), b)


def order_check(expr, last):
    residual = expand(expr).series(b, 0, last+1).removeO().expand()
    if residual != 0:
        raise ArithmeticError(residual)


# The W derivative consumes two orders, so keep J1 to degree seven.
regular = -g*(Q(1, 2) + sum((-1)**k*(1+4**k)*b**(2*k)/factorial(k)
                            for k in range(4)))
J1 = -log(b) + EulerGamma/2 - log(2) - Q(3, 2) + integrate(regular, b)
W = -Q(37, 12) + integrate(expand(-diff(J1, b, 2)/(2*b)), b)
J3 = twice(-2*b*diff(J1, b), zeta(3)-Q(9, 8), g*(zeta(2)-Q(5, 4)))
J5 = twice(-2*b*diff(J3, b), zeta(5)-Q(33, 32), g*(zeta(4)-Q(17, 16)))


def shifted(a, initial, slope):
    # Coefficient recurrence for T'' + 2 a^2 b T' = -4 a^2 b J1'.
    source = expand(-4*a*a*b*diff(J1, b))
    result = initial + slope*b
    for k in range(4):
        rhs = source - 2*a*a*b*diff(result, b)
        result += expand(rhs).coeff(b, k)*b**(k+2)/((k+1)*(k+2))
    return result


T1 = shifted(1, Q(1, 6), g*Q(5, 6))
T2 = shifted(2, Q(11, 12), g*Q(25, 6))
G2 = 1 + g*(2*b-8*b**3/3+16*b**5/5)
common = (3*G2/16+(W-Z(W))/3-T2/4-11*J1/6-4*Z(J1)/3
          +5*(J3+2*Z(J3))/6-Q(11, 6)*log(b))
h = Q(11, 144)+Q(11, 6)*(log(2)-EulerGamma/2)+Q(5, 6)*zeta(3)
order_check(common-h-b/(2*sqrt(pi))+17*b**2/6+17*b**3/(3*sqrt(pi))-8*b**4/3, 4)

slope = (-17*G2/32-(2*Z(Z(W))-11*Z(W)+9*W)/15
         -(32*Z(Z(J1))+50*Z(J1))/15+(20*Z(T2)+9*T2)/40-6*T1/5
         +(22*Z(Z(J3))-13*Z(J3)-24*J3)/15
         +(4*Z(Z(J5))+12*Z(J5)+5*J5)/5)
limit = Q(41, 96)+zeta(5)-8*zeta(3)/5
order_check(slope-limit-2*(4*zeta(2)/5-1)*b/sqrt(pi)+58*b**2/15, 2)
print("Exact series agree through b^4 (round value) and b^2 (stretch derivative).")
