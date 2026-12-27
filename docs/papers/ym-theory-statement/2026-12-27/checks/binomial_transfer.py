"""Exact deductions from the 36 archived intervals and the circle inequality.

All comparisons are rational. No additional spectral data are evaluated.
"""
from fractions import Fraction as Q
from math import comb, isqrt

from signed_interval import check, encl, power

R = Q(9, 10)
B = (Q(".0009"), Q(".00151"))


def ceil(x):
    return -(-x.numerator // x.denominator)


def sqrt_hi(q):
    return Q(1 + isqrt(q.numerator*10**20//q.denominator), 10**10)


def angular(u):
    c = 2*R/(1+R**2)*(1-u*u)/(1+u*u)
    return ((1+R**2)/(1-R**2))**2*(1-c*c), (1+c)/(1-c)


def envelope(a, b):
    s = sqrt_hi(a)
    g = (1+b**-4)/2
    p = s/a + (1+3/a)/Q(".93")
    ps = (s+Q("2.22"))/a
    L = 3*a+Q("4.6")
    one = (Q(".527")*g+Q(".004"))*p*a**5*s*b**5
    two = Q(2, 3)*((Q(".033")*g+Q(".025"))*p**2
           + (Q(".4345")*g+Q(".0275"))*ps**2)*a**8*b**5
    local = Q("7.2")*Q("1.58")*g*a**3*s*b**4*L*(Q(".4")+Q(2, 3)*L)
    return 6*(1-R**2)**3*400**2*(one+two+local)


def circle():
    cells = 1024
    total = 0
    for i in range(cells):
        lo, hi = Q(i, cells), Q(i+1, cells)
        a = sqrt_hi(angular(hi)[0])
        b = sqrt_hi(angular(lo)[1])
        total += ceil(ceil(envelope(a, b))**2/(1+lo*lo))
    return ceil(sqrt_hi(4*Q(total, cells)/Q("3.14")))


D = 647_000_000_000


def row(n):
    """The coefficients of j_m in S_n - K, with a zero in slot zero."""
    total = 0
    v = [Q(0)] * (n + 1)
    for m in range(n, 0, -1):
        total += comb(2*n - 5, n - m)
        v[m] = Q(total, 4**n)
    return v


def weights(terms):
    """Form sum c_n (S_n - B), combining weights before enclosing."""
    w = [Q(0)] * (max(terms) + 1)
    for n, c in list(terms.items()) + [(36, -sum(terms.values()))]:
        for m, weight in enumerate(row(n)):
            w[m] += c*weight
    return w


def head(w):
    lo = hi = 0
    for k, interval in encl.items():
        z = sum(w[m]*power(k, m) for m in range(k, 37, 2))
        ends = [z*c for c in interval]
        lo += min(ends)
        hi += max(ends)
    return lo, hi


def linear(terms):
    w = weights(terms)
    lo, hi = head(w)
    squared = D**2*sum((w[m]/R**m)**2 for m in range(37, len(w)))
    scale = 10**14
    rad = Q(1+isqrt(squared.numerator*scale**2//squared.denominator), scale)
    check((rad-Q(1, scale))**2 <= squared < rad**2, "root")
    return lo-rad, hi+rad


def plus_B(bounds, c):
    return tuple(v + c*b for v, b in zip(bounds, B))


def formal_check():
    # Check the residue computation by composition in Q[x] modulo x^52.
    # Solve w = x(1+w)^2/4 recursively, without binomial coefficients.
    size = 52

    def mul(p, q):
        out = [Q(0)]*size
        for i, a in enumerate(p):
            if a:
                for j in range(size-i):
                    out[i+j] += a*q[j]
        return out

    h = [Q(1)]
    for n in range(1, size):
        h.append(sum(h[i]*h[n-1-i] for i in range(n))/4)
    w = [Q(0)]+h[1:]
    h2 = mul(h, h)
    h6 = mul(mul(h2, h2), h2)
    # Divide the all-ones series by (1+w)^6.
    f = [Q(1)]
    for n in range(1, size):
        f.append(1-sum(h6[i]*f[n-i] for i in range(1, n+1)))
    rows = {n: row(n) for n in range(3, size)}
    for m in range(1, size):
        f = mul(f, w)
        for n in range(max(3, m), size):
            check(f[n] == rows[n][m], f"composition, n={n}, m={m}")

    # Independently multiply by 2w/(1+w^2) for each successive input.
    f = [1, 0, -3, 0, 3, 0, -1]+[0]*30
    for k in range(1, 37):
        new = [0, 2*f[0]]
        for m in range(2, 37):
            new.append(2*f[m-1]-new[m-2])
        for m, v in enumerate(new):
            want = power(k, m) if m >= k and (m-k) % 2 == 0 else 0
            check(v == want, f"head expansion, k={k}, m={m}")
        f = new


def circle_checks():
    check(Q(2, 3)*Q(".79") < Q(".527"), "single terms")
    check(Q(16, 3)*10*10/400**2 < Q(".004"), "single residual")
    check(Q(4*10*100, 400**2) == Q(".025"), "first pair residual")
    check(Q(22*2*100, 400**2) == Q(".0275"), "second pair residual")
    check(Q(".55")*Q(".79") == Q(".4345"), "second pair")
    check(1/(4*Q(".64")) < Q(".4"), "local single, spin")
    check(Q("1.36")/(4*Q(".89")) + 2*Q(".05")**2/(Q(".64")*Q(".89"))
          < Q(".4"), "local single, frame")
    check(circle() < D, "angular squared mean")
    check(head(row(36))[1] < Q("-.15834"), "36th partial sum less K")
    check(Q(".15985")-Q(".15834") == B[1], "improved endpoint")
    W = Q(".432")
    v = [Q(0)]
    for m in range(1, 37):
        v.append(W**m*sum(max(power(k, m)*c for c in encl[k]) for k in range(m, 0, -2)))
    v[3] += Q("1.25")
    check(max(sum(v[m]*comb(i, m)/comb(36, m) for m in range(i+1))
              for i in range(37)) == 0, "Bernstein")
    check(D**2*(W/R)**74 < Q("1.25")**2*(1-(W/R)**2), "real tail")
    check((1+W)/(1-W) == Q(179, 71), "stretch")


def coefficient_checks():
    check(row(37)[37] == Q(1, 4**37), "diagonal")
    caps = [Q(v) for v in (".014", ".056", ".165", ".435", "1.06", "2.43", "5.27")]
    for n in range(37, 51):
        a = linear({n: 1, n-1: -1})
        d = plus_B(linear({n: n, n-1: 1-n}), 1)
        p = plus_B(linear({n: n}), n-36)
        if n == 37:
            check(Q("-.000069481") < a[0] <= a[1] < Q("-.000069477"), "a_37")
        if n <= 41:
            check(d[1] < 0, f"step {n}")
        if n <= 42:
            check(a[1] < 0, f"coefficient {n}")
        cap = 0 if n <= 43 else caps[n-44]
        check(p[1] < cap, f"prefix {n}")
        for C in ([36, 48] if n < 50 else [48]):
            check((1+(Q(cap)-2)/C)**4 < Q(n, 36), f"C={C}, n={n}")


def limits_of_circle():
    # An extremal-function argument, not a claim about a tower value.
    bound = Q(0)
    for m in range(1, 37):
        terms = [sorted(power(k, m)*c for c in encl[k]) for k in range(m, 0, -2)]
        size = max(abs(sum(col)) for col in zip(*terms))
        bound += size**2*R**(2*m)
    c = 640_000_000_000
    check(bound+c**2 < D**2, "strict slack for endpoint completion")
    w = weights({51: 51})
    check(head(w)[0]+w[37]*c/R**37 > 7, "51st prefix of comparison function")
    check((1+Q(5, 48))**4 > Q(51, 36), "51st threshold below seven")
    check(head([Q(1, 2**m) for m in range(37)])[0]+c/(2*R)**37 > 0, "t=9 comparison")


def bridge_checks():
    # A supporting line to sqrt(1-u^6) at 93/100.
    u = Q(".93")
    check(Q("2.62")**4 > 47 and Q("51.3")**4 < 48**4*Q(47, 36), "fourth roots")
    for v in (0, 1):
        check((Q("13.1")*(1-u**6-3*u**5*(v-u)))**2
              < (Q("51.3")-Q("46.44")*v)**2*(1-u**6), "supporting line")
    check(4*Q(".886")**2 < Q("3.14"), "Gamma(3/2)")
    check(10*Q(".9")**94*Q("5.7")**2 < 48*Q(".026")**2, "inner disk")
    check(Q(".86")*Q(47, 48) > Q(2, 3)*Q(31, 25), "outer annulus")


if __name__ == "__main__":
    formal_check()
    circle_checks()
    coefficient_checks()
    limits_of_circle()
    bridge_checks()
    print("Circle and real interval, orders 37-50, comparison at 51, bridge constants passed.")
    print("No estimate of the full annular integral or global sign is made.")
