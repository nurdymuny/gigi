"""Exact comparisons for the ordinary derivative, using archived intervals.

Only inequalities of rational numbers and certified algebraic enclosures.
No tower, spectral evaluations, or samples of the unknown function.
"""
from math import comb, isqrt
from fractions import Fraction as Q

from signed_interval import check, encl, power
from bending import a as coeff


def root_hi(q):
    """Outward upper square root on a rational grid."""
    scale = 10**10
    return Q(1 + isqrt(q.numerator * scale**2 // q.denominator), scale)


def angles(u):
    # tan(theta/2)=u, 0<=theta<=pi/2. a increases and b decreases.
    c = Q(180, 181) * (1-u*u)/(1+u*u)
    return Q(181, 19)**2 * (1-c*c), (1+c)/(1-c)


def majorant(a, b):
    # Each summand increases in a and b separately, after expansion.
    s = root_hi(a)
    p = s/a + (1+3/a)/Q(".93")
    ps = (s+Q("2.22"))/a
    local = 3*a + Q("4.6")
    contributions = (
        p * a**5 * s * b**5
        + (Q(".058")*p*p + Q(".463")*ps*ps) * a**8 * b**5
        + Q("7.2")*Q("1.58")*a**3*s*b**4*local*(1+local)
    )
    return 6*Q(".19")**3*400**2*contributions


def ceil(q):
    return -(-q.numerator // q.denominator)


cells = 1024
total = 0
for i in range(cells):
    lo, hi = Q(i, cells), Q(i+1, cells)
    a2 = angles(hi)[0]
    b2 = angles(lo)[1]
    bound = ceil(majorant(root_hi(a2), root_hi(b2)))
    total += ceil(bound**2 / (1+lo*lo))
square = 4*Q(total, cells)/Q("3.14")
radius = Q(".9")
disk = 1_780_000_000_000
print("Upper integer on circle RMS:", ceil(root_hi(square)))
check(square < disk**2, "circle mean square")


def j_interval(m):
    pairs = [sorted(power(k, m)*c for c in encl[k])
             for k in range(1, m+1) if (m-k) % 2 == 0]
    return tuple(map(sum, zip(*pairs)))


j = {m: j_interval(m) for m in range(1, 37)}


def bernstein(poly, w):
    n = len(poly)-1
    scaled = [poly[m] * w**m / comb(n, m) for m in range(n+1)]
    return [sum(scaled[m] * comb(i, m) for m in range(i+1))
            for i in range(n+1)]


def add(poly, start, base, degree, factor):
    # Add factor*w^start*base(w)*(1+w)^degree.
    for r, c in enumerate(base):
        for k in range(degree+1):
            poly[start+r+k] += factor*c*comb(degree, k)


w0 = Q(".421")
check(((1+w0)/(1-w0))**2 > 6, "stretch six")
head = [0] + [j[m][1] * w0**m for m in range(1, 37)]
head[3] += Q("1.25")
check(max(bernstein(head, Q(1))) == 0, "value head")
q0 = (w0/radius)**2
check(disk**2*q0**37 < Q("1.25")**2*(1-q0), "value tail")

w1 = Q(".382")
check(((1+w1)/(1-w1))**2 > 5, "stretch five")
for sign in (-1, 1):
    poly = [0]*104
    for m in range(1, 37):
        c = max(sign*v for v in j[m])
        add(poly, m-1, [m, -2, 6-m], 66, c/4)
        d = max(-sign*v for v in coeff[m])
        add(poly, m-1, [m, 4-2*m, m], 72-2*m, d*4**(m-1))
    add(poly, 0, [1], 72, -Q(".001"))
    check(max(bernstein(poly, w1)) < 0, "derivative head")
q1 = (w1/radius)**2
slope = (1-w1**2)/(4*w1)
offset = (3*w1-1)/2+37*slope
g = (offset**2/(1-q1) + 2*slope*offset*q1/(1-q1)**2
     + slope**2*q1*(1+q1)/(1-q1)**3)
check(disk**2*q1**37*g < Q(".157")**2*(1+w1)**12, "derivative tail")
print("Value through t=6 and ordinary slope through t=5: finite comparisons passed.")

# Upper endpoints of the existing effective estimate, using log 10 < 2.31.
second = sum(n*(n-1)*max(map(abs, v)) for n, v in coeff.items())
check(second < 100, "Taylor second derivative")
check((1 + 303*Q("2.31") + 2)/5000 < Q(".141"), "outer sign")
check(2*(1 + 304*Q("2.31"))/10000 < Q(".141"), "outer slope")
check((1 + 306*Q("2.31") + 1)/10**6 < Q(".00072"), "negative slope")

# Norm of the centred derivative functional and the value comparison.
target = Q(".1583")
check(Q("3.13")**4 * Q(143, 145)**143 < target**4*145**2,
      "slope norm threshold")


def chi(r):
    return ((r*r-1)/(r*r+1))**36


check(Q(".043") < chi(Q(19))/19 < Q(".0432"), "first comparison")
check(chi(Q(20))/20 < Q(".043"), "last comparison")
check(19**4 > 144*19**2+1, "decreasing at 19")
mesh = 256
mass = sum(ceil(10**9*chi(1+Q(18*i, mesh))) for i in range(1, mesh+1))
check(Q(18*mass, mesh*10**9) < Q("7.73"), "integral upper sum")
check(Q("7.73")+Q(".0002")*Q("19.5") < Q(".043")*180,
      "integrated kernel")
check(Q("3.68")*Q(".043") < target, "weaker value threshold")
for C, limit in [(36, Q("3.13")), (48, Q("3.68"))]:
    check(4 + Q(C, 36) + Q(73*C*C, 16*36**2) < limit**2,
          "quarter-power envelope")
print("Outer ranges and two sufficient norm thresholds: arithmetic passed.")

# Analytic rectangle, Laurent remainder and finite conditional test.
# Nothing in this part evaluates a node of the test.
def exp_bracket(x):
    term = Q(1)
    total = term
    for n in range(1, 25):
        term *= x/n
        total += term
    return total, total+term*x/(25-x)


check(exp_bracket(Q("2.30"))[1] < 10 < exp_bracket(Q("2.305"))[0], "log ten")
check(153*Q("2.30") > 351 and 304*Q("2.305") < 701, "rectangle endpoints")
check(sum(2**n*max(map(abs, v)) for n, v in coeff.items()) < 10**15,
      "continued polynomial")
H = Q(1, 10**310)
b = 10**153
M = 10**464
check(4*b*b*5*H*(2+5*H)+4*b**4*H**2 < Q(".005"), "local radii")
check(6*H*(2+6*H)*b*b < Q(".002"), "links")
check((5*H+2*H*b)*b < Q(".001"), "diagonal")
check(6*(20+20**2)*1000*b**3 < 10**466, "true blocks")
check(820*8*b**3 < M, "local bound")
cost = (2*(10**466+M)*H**-2 + 2*M*H**-4/(2/H-1)**2
        + Q(13, 12)*M + Q(4000, 3)*M*H**-2)
check(cost < 10**1095, "rectangle")
rho = Q("1.004")
rad = Q(".01")
check(351-175*(rho+1/rho)-rad > Q(".9"), "annulus left")
check(351+175*(rho+1/rho)+rad < 702, "annulus right")
check(175*(rho-1/rho)+rad < Q("1.5"), "annulus sides")
check(700000*(rho-1-(rho-1)**2/2) > 1195*Q("2.305"), "Laurent error")
check(4*Q(1, 10**92) < Q(1, 10**90), "kernel error")
print("Conditional finite comparison: constants passed; no nodes evaluated.")
print("Not a measurement of the norm or a global sign certificate.")
