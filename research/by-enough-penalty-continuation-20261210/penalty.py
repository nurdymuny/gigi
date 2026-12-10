"""Exact local continuation of Hermitian block ties under a gauge penalty."""
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path
import sys

import sympy as sp

RESEARCH = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RESEARCH / 'by-enough-slice-incidence-20261210'))
from slice_audit import X, S3, bordered_count, exact, isolated_roots  # noqa: E402

Z = sp.Symbol('z', real=True)
K = sp.QQ.algebraic_field(S3)
HALF = K.from_sympy(sp.Rational(1, 2))
WINDOW = tuple(map(Fraction, (-3, 1, 0, 1)))


def compact_polynomial(M, R):
    gram = (R*R.T).applyfunc(sp.expand)
    n_gauge = R.cols
    full_border = M.row_join(R).col_join(R.T.row_join(sp.zeros(n_gauge)))
    nodes = [sp.Rational(i, n_gauge) for i in range(n_gauge+1)]
    values = [exact.determinant(full_border).as_expr()]
    for z in nodes[1:]:
        A = (M+(1-z)/z*gram).applyfunc(sp.expand)
        values.append((-z)**n_gauge*exact.determinant(A).as_expr())
    F = sp.Poly(sp.interpolate(list(zip(nodes, values)), Z), X, Z, extension=S3).as_expr()

    z = sp.Rational(1, 2)
    Q = M.row_join((1-z)*R).col_join(R.T.row_join(-z*sp.eye(n_gauge)))
    ring = exact.K.poly_ring(X)
    direct = ring.to_sympy(exact.domain_matrix(Q, ring).det())
    if not sp.Poly(F.subs(Z, z) - direct, X, extension=S3).is_zero:
        raise ValueError('direct bordered determinant mismatch at z=1/2')
    return F


def sign(c):
    coeffs = c.to_list()
    if not coeffs:
        return 0
    if len(coeffs) > 2:
        raise ValueError('not a quadratic coefficient')
    a = coeffs[-1]
    b = coeffs[-2] if len(coeffs) == 2 else 0
    sa, sb = (a > 0) - (a < 0), (b > 0) - (b < 0)
    if sa == sb or not (sa and sb):
        return sa or sb
    d = a*a - 3*b*b
    return sa*((d > 0) - (d < 0))


def strict_sign(values):
    it = iter(values)
    start = next(it, None)
    if start is None or not (s := sign(start)):
        return 0
    return s if all(sign(c) == s for c in it) else 0


def bernstein(F, bounds):
    """Tensor Bernstein coefficients on the exact rectangle, by binomial change of basis."""
    a, b, c, d = (K.from_sympy(sp.Rational(v)) for v in bounds)
    poly = sp.Poly(F, X, Z, extension=S3)
    if poly.is_zero:
        return [[K.zero]]
    m, n = map(int, poly.degree_list())
    q = [[K.zero for _ in range(n+1)] for _ in range(m+1)]
    for (i, j), value in poly.rep.to_dict().items():
        x = [K(comb(i,k))*a**(i-k)*(b-a)**k for k in range(i+1)]
        z = [K(comb(j,l))*c**(j-l)*(d-c)**l for l in range(j+1)]
        for k, xv in enumerate(x):
            for l, zv in enumerate(z):
                q[k][l] += value*xv*zv
    return [[sum((q[k][l]*(K(comb(i,k)*comb(j,l))/K(comb(m,k)*comb(n,l)))
                  for k in range(i+1) for l in range(j+1)), K.zero)
             for j in range(n+1)] for i in range(m+1)]


def split_line(values):
    line = list(values)
    left, right = [line[0]], [line[-1]]
    while len(line) > 1:
        line = [(a+b)*HALF for a,b in zip(line, line[1:])]
        left.append(line[0])
        right.append(line[-1])
    return left, right[::-1]


def split_tensor(B, axis):
    if axis == 0:
        cols = [split_line(c) for c in zip(*B)]
        return tuple(list(zip(*(pair[i] for pair in cols))) for i in (0,1))
    rows = [split_line(row) for row in B]
    return tuple([pair[i] for pair in rows] for i in (0,1))


def no_collision(F, bounds=WINDOW, max_boxes=4095, max_depth=24):
    pending = [(bernstein(F, bounds), tuple(bounds), 0)]
    visited = by_value = by_derivative = deepest = 0
    unresolved = []
    while pending and visited < max_boxes:
        B, rect, depth = pending.pop()
        visited += 1
        deepest = max(depth, deepest)
        if strict_sign(c for row in B for c in row):
            by_value += 1
            continue
        if strict_sign(b-a for r,s in zip(B,B[1:]) for a,b in zip(r,s)):
            # On an x-interval of positive width, this differs from F_x
            # by just the positive degree/width multiplier.
            by_derivative += 1
            continue
        if depth == max_depth:
            unresolved.append(tuple(map(str,rect)))
            continue
        axis = depth%2
        midpoint = (rect[2*axis]+rect[2*axis+1])/2
        l, u = list(rect), list(rect)
        l[2*axis+1] = u[2*axis] = midpoint
        B1, B2 = split_tensor(B, axis)
        pending.extend([(B2, u, depth+1), (B1, l, depth+1)])
    unresolved.extend(tuple(map(str,rect)) for _,rect,_ in pending)
    return dict(proved=not unresolved, visited=visited, max_depth=deepest,
                discharged_by_value=by_value, discharged_by_derivative=by_derivative,
                unresolved=unresolved)


def inertia_at(M, R, x, z):
    B, R = M.subs(X,x), R.subs(X,x)
    if z == 0:
        return bordered_count(B, R, sp.S.Zero)
    return exact.inertia((B + (1-z)/z*R*R.T).applyfunc(sp.expand))


def event_data(before, after):
    return dict(before=before, after=after,
                rank=min(before[0],after[0])+1,
                at=(min(before[0],after[0]), 1, min(before[2],after[2])),
                floor_verdict=exact.classify(before,after))


def boundary_events(F, M, R):
    result = []
    for x in (sp.Integer(-3), sp.Integer(1)):
        fx = F.subs(X,x)
        roots, _ = isolated_roots(sp.Poly(fx.subs(Z,X), X, extension=S3), sp.S.Zero, sp.S.One)
        events = []
        for lo, hi in roots:
            rect = (x,x,lo,hi)
            sx = strict_sign(c for row in bernstein(sp.diff(F,X).subs(X,x), rect) for c in row)
            sz = strict_sign(c for row in bernstein(sp.diff(fx,Z), rect) for c in row)
            # da/dz < 0 for penalty a=1/z. Thus dx/da has sign F_z/F_x.
            sense = sx*sz
            kind = 'unresolved' if not sense else ('exit' if sense*int(x) > 0 else 'entry')
            event = event_data(inertia_at(M,R,x,hi), inertia_at(M,R,x,lo))
            events.append(event | dict(x=int(x), z_lo=str(lo), z_hi=str(hi), kind=kind,
                                       alpha_lo=str(1/hi), alpha_hi=str(1/lo),
                                       alpha_approx=float(2/(hi+lo)), sign_dx_dalpha=sense,
                                       sign_Fx=sx, sign_Fz=sz))
        result.append(events)
    return result


def station(F, M, R, z):
    label = dict(z=str(z), alpha=str(1/z) if z else 'infinity')
    polynomial = sp.Poly(F.subs(Z,z), X, extension=S3)
    if not polynomial.eval(-3) or not polynomial.eval(1):
        return label | dict(status='boundary_station', events=[])
    roots, conjugates = isolated_roots(polynomial, sp.Integer(-3), sp.Integer(1))
    cells = [((l+r)/2) for l,r in zip([-3]+[b for _,b in roots], [a for a,_ in roots]+[1])]
    inertias = [inertia_at(M,R,x,z) for x in cells]
    events = [event_data(a,b) | dict(x_lo=str(l), x_hi=str(u), x_approx=float((l+u)/2))
              for (l,u),a,b in zip(roots, inertias, inertias[1:])]
    return label | dict(status='interior_census', events=events, rejected_conjugates=len(conjugates),
                        witnesses=[dict(x=str(x), inertia=n) for x,n in zip(cells,inertias)])


def authorize_trace(cert, boundary, rows):
    if not cert['proved'] or any(e['kind'] == 'unresolved' for e in boundary):
        raise ValueError('ancestry requires a no-collision certificate and signed boundary events')
    regular = [row for row in rows if row['status'] == 'interior_census']
    for a,b in zip(regular, regular[1:]):
        high, low = sp.Rational(a['z']), sp.Rational(b['z'])
        counts = Counter(e['rank'] for e in a['events'])
        for e in boundary:
            l,u = sp.Rational(e['z_lo']), sp.Rational(e['z_hi'])
            if low < l < u < high:
                counts[e['rank']] += 1 if e['kind'] == 'entry' else -1
            elif l <= low <= u or l <= high <= u:
                raise ValueError('boundary bracket overlaps an ordinary station')
        if counts != Counter(e['rank'] for e in b['events']):
            raise ValueError('rank-resolved station counts disagree with boundary events')
    return True
