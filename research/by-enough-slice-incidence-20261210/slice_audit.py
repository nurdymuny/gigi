"""Exact incidence and inertia on the orthogonal complement of a gauge map."""
from pathlib import Path
import sys

import sympy as sp

PRIOR_DIR = Path(__file__).resolve().parents[1] / 'by-enough-incidence-20261210'
sys.path.insert(0, str(PRIOR_DIR))
import incidence as exact  # noqa: E402

X, S3 = exact.X, exact.S3
EPS = sp.Rational(1, 10**12)


def border(B, R, lam):
    if R.rows != B.rows or not 0 < R.cols < B.rows:
        raise ValueError('gauge map dimensions do not leave a physical slice')
    M = (B - lam*sp.eye(B.rows)).applyfunc(sp.expand)
    return M.row_join(R).col_join(R.T.row_join(sp.zeros(R.cols)))


def bordered_count(B, R, lam):
    gram = (R.T*R).applyfunc(sp.expand)
    if exact.inertia(gram) != (0, 0, R.cols):
        raise ValueError('gauge rank must be full at the witness')
    neg, zero, pos = exact.inertia(border(B, R, lam))
    return neg-R.cols, zero, pos-R.cols


def nullspace_count(B, R, lam):
    K = exact.K
    N = exact.domain_matrix(R.T, K).nullspace().transpose()
    n, d = N.shape
    if d != n - R.cols:
        raise ValueError('gauge rank differs in nullspace check')
    B = exact.domain_matrix(B, K)
    gram = N.transpose().matmul(N)
    shifted = N.transpose().matmul(B).matmul(N) - gram.scalarmul(K.from_sympy(sp.sympify(lam)))
    return exact.direct_inertia(shifted.to_Matrix())


def cell(B, R, lam, point):
    at = sp.Rational(point)
    b, r, he = (m.subs(X, at) for m in (B, R, sp.sympify(lam)))
    on = bordered_count(b, r, he)
    if on != nullspace_count(b, r, he):
        raise ValueError(f'bordered and nullspace inertia disagree at {at}')
    fixed = exact.inertia((b - he*sp.eye(b.rows)).applyfunc(sp.expand))
    if not max(fixed[0]-r.cols, 0) <= on[0] <= fixed[0] or sum(on) != b.rows-r.cols:
        raise ValueError(f'physical inertia violates interlacing at {at}')
    return {'x': str(at), 'slice': on, 'fixed': fixed}


def isolated_roots(poly, lo, hi):
    """Isolate the real embedding's roots even if conjugate factors coincide."""
    if poly.is_zero:
        raise ValueError('identically zero determinant')
    if not poly.eval(lo) or not poly.eval(hi):
        raise ValueError('physical determinant zero at a window endpoint')
    a, b = exact.radical_parts(poly)
    norm = sp.Poly(a*a - 3*b*b if b else a, X, domain=sp.QQ).sqf_part()
    raw = norm.intervals(eps=EPS/2, inf=lo, sup=hi)
    factors = poly.sqf_list()[1]
    actual, rejected = [], []
    previous = None
    for i, ((l, u), _) in enumerate(raw):
        if l == u:
            # A rational candidate, including a conjugate exactly at a window end.
            prev = raw[i-1][0][1] if i else l-1
            nxt = raw[i+1][0][0] if i+1 < len(raw) else u+1
            l, u = max(l-EPS/4, (l+prev)/2), min(u+EPS/4, (u+nxt)/2)
        if not l < u or u-l > EPS or (previous is not None and previous >= l):
            raise ValueError('determinant roots not narrow and disjoint')
        previous = u
        matches = []
        for fac, multiplicity in factors:
            a, b = exact.exact_sign(fac.eval(l)), exact.exact_sign(fac.eval(u))
            if not a or not b:
                raise ValueError('isolation bracket has a zero endpoint')
            if a != b:
                matches.append(multiplicity)
        if len(matches) > 1:
            raise ValueError('distinct physical factors in one norm bracket')
        if matches:
            if matches[0] != 1:
                raise ValueError('nonsimple physical determinant root')
            if not lo <= l < u <= hi:
                raise ValueError('physical root bracket extends outside the window')
            actual.append((l, u))
        else:
            rejected.append((l, u))
    return actual, rejected


def audit(B, R, lam, lo, hi, fixed_det=None):
    lo, hi = sp.Rational(lo), sp.Rational(hi)
    if not lo < hi:
        raise ValueError('nonempty ascending window required')
    poly = exact.determinant(border(B, R, lam))
    roots, rejected = isolated_roots(poly, lo, hi)
    points = [(l+r)/2 for l, r in zip([lo]+[b for _, b in roots], [a for a, _ in roots]+[hi])]
    cells = [cell(B, R, lam, x) for x in points]
    shared = poly.gcd(fixed_det) if fixed_det is not None else None
    events = []
    for (l, u), left, right in zip(roots, cells, cells[1:]):
        a, b = left['slice'], right['slice']
        kind = exact.classify(a, b)
        events.append(dict(lo=str(l), hi=str(u), approx=float((l+u)/2), left=a, right=b,
                           kind=kind, rank=min(a[0], b[0])+1,
                           at=(min(a[0], b[0]), 1, min(a[2], b[2])),
                           shared_fixed_root=(None if shared is None else
                                              exact.exact_sign(shared.eval(l))*exact.exact_sign(shared.eval(u)) < 0)))
    return dict(window=[str(lo), str(hi)], dimension=B.rows-R.cols, det_degree=poly.degree(),
                shared_polynomial_degree=shared.degree() if shared is not None else None,
                cells=cells, events=events,
                rejected_conjugates=[dict(lo=str(l), hi=str(u)) for l, u in rejected])
