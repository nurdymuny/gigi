"""One closed rational slab, with outward-rounded LDL^T and exact coverage."""
from fractions import Fraction as Q

from mpmath.ctx_iv import MPIntervalContext
from mpmath.libmp import to_rational
import sympy as sp


PRECISION = 96
IV = MPIntervalContext()
IV.prec = PRECISION
# Keys are (j, 2*q); the phase convention includes both charge signs.
COMPETITORS = frozenset((j,h) for j in range(13) for h in range(-j-2,j+3,2)) - {(4,0)}


def strip_bounds(a, s):
    a_lo, a_hi = a
    s_lo, s_hi = s
    delta = Q(1,50)
    if not -3 <= a_lo < a_hi < s_lo < s_hi <= 1 or not a_hi+delta < s_lo:
        raise ValueError('invalid root brackets or no verified gap')
    lower, upper = a_lo+delta, s_hi
    if not 0 < upper-lower < Q(1,500000):
        raise ValueError('gap exceeds the frozen strip width')
    return lower, upper


def validate_inventory(keys):
    keys = list(keys)
    unique = set(keys)
    if len(unique) != len(keys):
        raise ValueError('duplicate competitor key')
    if unique != COMPETITORS:
        raise ValueError(f'wrong coverage: missing={sorted(COMPETITORS-unique)}, extra={sorted(unique-COMPETITORS)}')


def rational_iv(q):
    return IV.mpf(q.numerator)/IV.mpf(q.denominator)


def dyadic_endpoints(v):
    return tuple(Q(*(int(i) for i in to_rational(end))) for end in v._mpi_)


def outward_hull(left, right):
    if left > right:
        raise ValueError('reversed rational interval')
    hull = IV.mpf([rational_iv(left).a, rational_iv(right).b])
    a, b = dyadic_endpoints(hull)
    if not a <= left <= right <= b:
        raise ValueError('interval conversion lost a rational endpoint')
    return hull


def algebraic_iv(a):
    if a.is_Rational:
        return rational_iv(Q(int(a.p),int(a.q)))
    if a.is_Add:
        return sum((algebraic_iv(e) for e in a.args), IV.mpf(0))
    if a.is_Mul:
        product = IV.mpf(1)
        for e in a.args:
            product *= algebraic_iv(e)
        return product
    if a.is_Pow:
        base, exp = a.args
        if exp.is_Integer:
            return algebraic_iv(base)**int(exp)
        if exp == sp.S.Half and base.is_positive is True:
            return IV.sqrt(algebraic_iv(base))
        if exp == -sp.S.Half and base.is_positive is True:
            return 1/IV.sqrt(algebraic_iv(base))
    raise ValueError(f'unsupported algebraic coefficient: {a!r}')


def enclose(e, symbol, x):
    p = sp.Poly(e, symbol)
    value = IV.mpf(0)
    for coeff in p.all_coeffs():
        value = value*x+algebraic_iv(coeff)
    return value


def certify_block(A, symbol, left, right):
    if not A.rows or A.rows != A.cols or A != A.T:
        raise ValueError('expected a nonempty real symmetric matrix')
    x = outward_hull(left, right)
    n = A.rows
    enclosed = [[enclose(A[r,c], symbol, x) for c in range(r+1)] for r in range(n)]
    L = [[None]*k for k in range(n)]
    pivots = []
    lower = []
    # LDL^T without permutations: every interval operation encloses all x.
    for k in range(n):
        d = enclosed[k][k] - sum((L[k][i]**2*pivots[i] for i in range(k)), IV.mpf(0))
        bound = dyadic_endpoints(d)[0]
        if bound <= 0:
            return None
        lower.append(bound)
        pivots.append(d)
        for r in range(k+1,n):
            numerator = enclosed[r][k] - sum(
                (L[r][i]*L[k][i]*pivots[i] for i in range(k)), IV.mpf(0))
            L[r][k] = numerator/d
    return lower
