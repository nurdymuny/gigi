"""Rational verification of outer-ring inequalities. No spectral evaluations."""
from fractions import Fraction as Q
from binomial_transfer import D, R, check, head, linear
from bending import a as archived


def numerator(m):
    return m*(m-1), m*(m-9), 18+3*m-m*m, -(m-5)*(m-6)


def verify_chain_rule():
    # Expand 16 H (A_ww x_w - A_w x_ww) / x_w^3 on A=w^m/(1+w)^6.
    # After removing w^(m-2) the two terms have a common 1+w denominator.
    # All coefficients are quadratic in m, so three distinct m suffice.
    for m in (2, 3, 4):
        lhs = [0]*5
        for i, n in enumerate(numerator(m)):
            lhs[i] += n
            lhs[i+1] += n
        first = [m, m-6]
        second = [m*(m-1), 2*m*(m-1)-12*m, (m-6)*(m-7)]
        rhs = [0]*5
        for i, n in enumerate(second):
            rhs[i] += n
            rhs[i+2] -= n
        for i, n in enumerate(first):
            rhs[i+1] += 4*n
            rhs[i+2] += 2*n
            rhs[i+3] -= 2*n
        check(lhs == rhs, "twice differentiated monomial")


def rows():
    z = [[0]*37 for _ in range(38)]
    for m in range(1, 37):
        for k, c in enumerate(numerator(m), m-2):
            if c:
                z[k][m] += c
    return z


def upper(v):
    return max(map(abs, head(v)))


def head_bound(q):
    num = rows()
    # (1-w)^3(1+w)^2 = 1-w-2w^2+2w^3+w^4-w^5.
    den = (1, -1, -2, 2, 1, -1)
    poly = []
    for j in range(38):
        poly.append([v-sum(c*poly[j-k][m] for k, c in enumerate(den[1:], 1) if k <= j)
                     for m, v in enumerate(num[j])])
    rem = [[0]*37 for _ in range(43)]
    for j, row in enumerate(poly):
        for k, c in enumerate(den):
            for m, v in enumerate(row):
                rem[j+k][m] += c*v
    check(rem[:38] == num, "division")
    main = sum(upper(v)*q**j for j, v in enumerate(poly))
    extra = sum(upper(rem[j])*q**j for j in range(38, 43))
    return (main + extra/((1-q)**3*(1+q)**2))/16


def exterior():
    q = Q(9, 25)
    check(head_bound(q) < Q("5.02"), "rational head")
    ratio = (q/R)**2*Q(38, 37)**4
    tail = D*(q/R)**37*37**2*(1+q+q*q+q**3)/(16*q**2*(1-q)**3*(1+q)**2)
    check(ratio < 1 and tail**2 < Q("2.95")**2*(1-ratio), "tail outside cap")
    check(Q("5.02")+Q("2.95") < 8, "outer pointwise")
    check(Q("5.02")+Q("2.95")*Q(11, 12)**35 < Q("5.2"), "inner pointwise")
    check((1-q)**2/(2*q) == Q(128, 225), "cap radius")
    check(5 < (5-8*Q(128, 225)**2)**2, "sin(pi/5)")
    p = Q(33, 100)
    check(((1-p)**2/(2*p))**2 < Q(1, 2), "pi/4")
    check((Q(3, 4)*Q("5.2")**2+16)**2 < Q(".77")**2*2250, "exterior cost")


def cap():
    pi = Q(22, 7)
    pole = Q(18, 32)*(30*Q(".0015")*3*pi/16+12*Q(".015")*pi/4)
    check(pole < Q(".095"), "axial estimate")
    check(Q(".796")**4 > Q(4, 10), "constant in weighted measure")
    check(Q(".065")**2 > Q(".00422") and Q(".00422")**2 > Q(1, 56250), "radius")
    check(Q(".228")**2 > Q(".796")*Q(".065"), "square root of radius")
    check(Q(".095")*Q(".796") < Q(".076"), "axial norm")
    h0 = Q(13, 12)*(Q(15, 8)*Q(".065")+5*pi/64*Q(".228"))
    check(h0 < Q(".194"), "regular subtraction norm")
    check(Q("5.2")**2 > 27 and Q(".77")+(Q("5.2")+Q(".27"))**2 < 31, "31 budget")
    check((Q("6.5")*Q(".796"))**2 < 27, "pointwise to cap")
    check(Q(".77")+(11+Q(".27"))**2 < 128, "128 budget")


def direct():
    check(Q(".0009")+linear({42: 1})[0] > 0, "positive anchor")
    check(10*Q(".9")**84*Q("5.2")**2 < 43*Q(".031")**2, "omitted radius")
    check((Q(".886")-Q(".031"))*Q(42, 43) > Q(".83"), "annulus lower weights")
    e = Q("2.7")
    variance = (Q(8, 27)+Q(16, 25)/(41*e**2))/(Q(".83")*e**2)
    check((128*variance)**2 < Q(".1583")**4*41**3, "direct sign budget")


def ray():
    low = Q(0)
    for j in range(2, 43):
        if j <= 36:
            a = max(map(abs, archived[j]))
        else:
            a = max(map(abs, linear({j: 1, j-1: -1})))
        low += (j*(j-1)*a)**2
    check(low**2 < Q(".094")**2*2250, "orders through 42")
    radius = Q(".583")
    head_sum = Q(0)
    for m in range(1, 37):
        v = [0]*37
        v[m] = 1
        head_sum += upper(v)*radius**m
    check(head_sum < 14, "recorded arc polynomial")
    L2 = Q(37, 16)
    check((radius+1/radius)**2*L2 < Q(7, 2)**2, "outer arc")
    check(1+Q(7, 4) < Q(5, 3)**2, "arc denominator")
    check((D*(radius/R)**37)**2 < 130_000**2*(1-(radius/R)**2), "arc Cauchy tail")
    check(Q("1.52")**2 < L2 and 1+Q(4, 3)**6*14+130_000*(radius/Q("1.52"))**3
          < 8000, "outer supremum")
    check(Q(44, 43)**5 < (L2*Q(".46"))**2, "geometric bound")
    check((8000**2/L2**43)**2*43**5 < (Q(".025")**2*Q(".54"))**2,
          "outer arc cost")
    check(8*Q(43, 42) < (Q(".912")*Q("3.14"))**2, "ray factor")
    for threshold, target, root in ((33, 31, Q("5.49")), (139, 128, Q("11.26"))):
        check(Q(".912")*threshold < root**2, "weighted root")
        check(Q(".094")+(Q(".025")+root)**2 < target, "combined costs")


if __name__ == "__main__":
    verify_chain_rule()
    exterior()
    cap()
    direct()
    ray()
    print("Exterior, two tower terms, direct sign and single ray: finite checks passed.")
    print("These checks do not bound the cap remainder or the ray integral.")
