"""Rational arithmetic in B.15, not a tower computation or a sign test.

The analytic and operator inequalities are proved in the text. These
checks only verify the scalar bounds used there and the Bernstein basis
conversion. No samples, fitted data, spin matrices or polynomial values.
"""

from fractions import Fraction as Q
from math import comb


def require(condition, label):
    if not condition:
        raise ArithmeticError(label)


# Bounds for the real-coefficient majorants on the complex disk.
root = Q("1.07")
require(Q(8, 7) < root**2, "square roots")
require(2*root/100 + Q(1, 10000) <= Q("0.0215"), "field in scalar")
require(Q(1, 4)+Q(1, 7)+Q("0.0215") < Q("0.42"), "scalar")
require(1/(1-Q("0.42")) < Q("1.75"), "scalar inverse")
T, inv = Q("1.08"), Q("1.75")
require(Q(32, 700)*(2*T*inv+T**3*inv**2) < Q("0.36"), "projection")
require(6*root/100 == Q("0.0642"), "linear field")


def perturbation(h):
    stretch = (1-h)**2/7 + (Q(4, 7)+Q("0.28"))*h*(1-h) + 4*h**2/7
    field = Q("0.0215") + Q("0.0642")*h + Q("0.36")*h**2
    return stretch+field


require(perturbation(Q(1, 3)) < Q("0.42") < Q(4, 9), "regular levels")
require(perturbation(Q(1, 2)) < Q("0.55") < Q(3, 4), "exceptional level")
require(Q(8, 7)*8*100**2 < 100000, "finite trace")

U, H, X = Q(1, 4), Q(1, 32), Q(1, 32)
ax, tr = Q("1.5"), Q("1.85")
require(1+U+8*H <= ax and 1+(1+U+7*H)**2 < tr**2, "local links")
T, inv = Q("3.2"), Q("1.8")
require((root*ax)**2+2*tr**2 < (T-X)**2, "local row and column")
require(H**2+ax**2/7+2*X*tr+X**2 < Q("0.44"), "local scalar")
require(1/(1-Q("0.44")) < inv, "local inverse")
local = (Q("0.44") + H*((2+Q(4, 7))*ax+4*root*tr+6*root*X)
         + H**2*Q(32, 7)*(1+X*(2*T*inv+T**3*inv**2)))
require(local < Q(7, 8), "matrix power disk")
M = 40000
require(Q(8, 7)*4*8/X**2 < M, "local Cauchy bound")
beta = 42000000
require(M*(H**-2+U**-2/3) < beta, "pole term")
require(24*(Q(1, 120)+Q(1, 36)) == Q(13, 15), "midpoint remainder")
tail = 6*10**10
require(M*(4/(3*H**4)+1/(3*H**2*U**2)+13/(15*U**4)) < tail,
        "fourth-order tail")
cap = 350000000
require(Q(13, 12)*M+beta+sum(range(2, 64))*(100000+M)+Q(tail, 2*63**2) < cap,
        "whole disk")
z3_lower = sum(Q(1, j**3) for j in range(1, 5))+Q(1, 50)
z5_upper = sum(Q(1, j**5) for j in range(1, 4))+Q(1, 324)
require(8*z3_lower/5-z5_upper-Q(41, 96) > Q("0.45"), "slope")
require(Q("0.45")/(64*cap) > Q(2, 10**11), "zero exclusion")
ratio = Q(8, 50)
require(8*cap*ratio**15/(1-ratio) < Q("0.004"), "divided Taylor tail")
require(5*(15+2)+3+1 == 89, "node count")

# Coefficients of every input monomial after the Bernstein conversion.
for j in range(15):
    for power in range(j, 15):
        value = sum(Q(comb(k, j)*comb(14, k)*comb(14-k, power-k)*(-1)**(power-k),
                      comb(14, j)) for k in range(j, power+1))
        require(value == int(power == j), "basis identity")
print("B.15 scalar bounds and basis conversion verified exactly.")
