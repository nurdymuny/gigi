"""Exact one-parameter incidence and inertia for the frozen By Enough replay."""
import argparse
import hashlib
import json
from pathlib import Path

import sympy as sp
from sympy.polys.matrices import DomainMatrix

X = sp.Symbol('x', real=True)
S2, S3 = sp.sqrt(2), sp.sqrt(3)
K = sp.QQ.algebraic_field(S2, S3)
SPEC_HASH = '56f88b17b6319004dccb8d258507f55fa972b6ef8ce7aa9a24becb9a2455be2b'
EPS = sp.Rational(1, 10**12)


def rational_sign(a):
    if not a.is_Rational:
        raise ValueError(f'non-rational sign coefficient: {a}')
    return int(sp.sign(a))


def quadratic_sign(a, b, d, sign):
    """Sign of a + b sqrt(d), given exact signs in the base field."""
    sa, sb = sign(a), sign(b)
    if sa == 0 or sb == 0 or sa == sb:
        return sa or sb
    return sa * sign(a*a - d*b*b)


def sign_q2(expr):
    a, b = sp.expand(expr).as_coeff_add(S2)
    return quadratic_sign(a, sp.Add(*b).coeff(S2), 2, rational_sign)


def exact_sign(expr):
    terms = sp.expand(expr).as_coefficients_dict()
    if set(terms) - {sp.S.One, S2, S3, sp.sqrt(6)}:
        raise ValueError(f'outside the pinned real number field: {expr}')
    a, b, c, d = (terms[v] for v in (sp.S.One, S2, S3, sp.sqrt(6)))
    return quadratic_sign(a + b*S2, c + d*S2, 3, sign_q2)


def domain_matrix(matrix, domain):
    return DomainMatrix.from_Matrix(matrix, extension=True).convert_to(domain)


def check_symmetry(matrix):
    if matrix.rows != matrix.cols or not matrix.rows or matrix != matrix.T:
        raise ValueError('nonempty real symmetric matrix required')
    if any(e.is_real is not True for e in matrix):
        raise ValueError('nonempty real symmetric matrix required')


def variations(signs):
    signs = [s for s in signs if s]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def inertia(matrix):
    check_symmetry(matrix)
    coeffs = domain_matrix(matrix, K).charpoly()
    zero = 0
    while coeffs[-1] == K.zero:
        coeffs.pop()
        zero += 1
    signs = [exact_sign(K.to_sympy(c)) for c in coeffs]
    pos = variations(signs)
    neg = variations([s * (-1)**i for i, s in enumerate(signs)])
    if neg + zero + pos != matrix.rows:
        raise ValueError('real-rooted characteristic inertia did not close')
    return neg, zero, pos


def direct_inertia(matrix):
    """Independent exact symmetric congruence, not a characteristic polynomial."""
    check_symmetry(matrix)
    block = domain_matrix(matrix, K).to_list()
    counts = [0, 0, 0]
    while block:
        n = len(block)
        pivot = next((i for i in range(n) if block[i][i]), None)
        if pivot is None:
            pair = next(((i, j) for i in range(n) for j in range(i+1, n) if block[i][j]), None)
            if pair is None:
                counts[1] += n
                break
            i, j = pair
            for h in range(n):
                if h != i:
                    block[i][h] += block[j][h]
                    block[h][i] = block[i][h]
            block[i][i] = 2 * block[i][j]
            pivot = i
        d = block[pivot][pivot]
        direction = exact_sign(K.to_sympy(d))
        if not direction:
            raise ValueError('nonzero congruence pivot has zero sign')
        counts[direction + 1] += 1
        keep = [i for i in range(n) if i != pivot]
        block = [[block[i][j] - block[i][pivot]*block[pivot][j]/d for j in keep] for i in keep]
    return tuple(counts)


def determinant(matrix):
    check_symmetry(matrix)
    ring = K.poly_ring(X)
    det = ring.to_sympy(domain_matrix(matrix, ring).det())
    return sp.Poly(det, X, extension=S3)


def radical_parts(poly):
    real, radical = 0, 0
    for (power,), value in poly.terms():
        a, b = value.expand().as_coeff_add(S3)
        r = sp.Add(*b).coeff(S3)
        if not (a.is_Rational and r.is_Rational and sp.expand(value - a - r*S3) == 0):
            raise ValueError('determinant is not in Q(sqrt(3))[x]')
        real += a * X**power
        radical += r * X**power
    return real, radical


def isolates(poly, window=None):
    if poly.is_zero:
        raise ValueError('identically zero determinant')
    a, b = radical_parts(poly)
    norm = sp.Poly(a*a - 3*b*b if b else a, X, domain=sp.QQ)
    if not norm.gcd(norm.diff()).is_one:
        raise ValueError('squarefree determinant norm required')
    bounds = dict(inf=window[0], sup=window[1]) if window else {}
    raw = norm.intervals(eps=EPS/2, **bounds)
    all_brackets = []
    for i, ((lo, hi), _) in enumerate(raw):
        if lo == hi:
            # Make every candidate have two rational, root-free endpoints.
            lower = raw[i-1][0][1] if i else (window[0] if window else lo - 1)
            upper = raw[i+1][0][0] if i+1 < len(raw) else (window[1] if window else hi + 1)
            lo, hi = max(lo-EPS/4, (lo+lower)/2), min(hi+EPS/4, (hi+upper)/2)
        all_brackets.append((lo, hi))
    actual, conjugates = [], []
    for i, (lo, hi) in enumerate(all_brackets):
        if not lo < hi or hi-lo > EPS or (i and all_brackets[i-1][1] >= lo):
            raise ValueError('root brackets not narrow and disjoint')
        signs = exact_sign(poly.eval(lo)), exact_sign(poly.eval(hi))
        if not all(signs):
            raise ValueError('root bracket has a zero endpoint')
        (actual if signs[0] != signs[1] else conjugates).append((lo, hi))
    return actual, conjugates


def at_point(matrix, at):
    value = matrix.subs(X, at)
    counts = inertia(value)
    if counts != direct_inertia(value):
        raise ValueError(f'characteristic and congruence inertia differ at {at}')
    return {'x': str(at), 'inertia': counts}


def classify(left, right):
    if left[1] or right[1] or abs(left[0] - right[0]) != 1:
        raise ValueError('adjacent inertias inconsistent with a simple root')
    if left[0] and right[0]:
        return 'excited_tie'
    return 'floor_gain' if left[0] else 'floor_loss'


def analyze(matrix, lo, hi, poly=None):
    check_symmetry(matrix)
    lo, hi = sp.Rational(lo), sp.Rational(hi)
    if not lo < hi:
        raise ValueError('nonempty ascending window required')
    if poly is None:
        poly = determinant(matrix)
    if not poly.eval(lo) or not poly.eval(hi):
        raise ValueError('determinant zero at window endpoint')
    roots, ghosts = isolates(poly, (lo, hi))
    cells = [at_point(matrix, (l+r)/2) for l, r in zip([lo]+[b for _, b in roots], [a for a, _ in roots]+[hi])]
    events = []
    for (a, b), l, r in zip(roots, cells, cells[1:]):
        left, right = l['inertia'], r['inertia']
        kind = classify(left, right)
        events.append(dict(lo=str(a), hi=str(b), approx=float((a+b)/2), kind=kind,
                           at=(min(left[0], right[0]), 1, min(left[2], right[2])),
                           left=left, right=right))
    return dict(window=[str(lo), str(hi)], dimension=matrix.rows, det_degree=poly.degree(),
                cells=cells, events=events,
                rejected_conjugates=[dict(lo=str(a), hi=str(b)) for a, b in ghosts])


def sector0():
    he = X**2 + 10*S3*X/3 - sp.Rational(11, 12)
    B = sp.Matrix([[sp.Rational(35, 6), 5*S3-3*X], [5*S3-3*X, X**2+sp.Rational(57, 4)]])
    M = (B - he*sp.eye(2)).applyfunc(sp.expand)
    det = determinant(M)
    reference = 30*X**3 + 55*S3*X**2/2 - sp.Rational(775, 2)*X + 657*S3/8
    if not sp.Poly(3*S3*det.as_expr() - reference, X, extension=S3).is_zero:
        raise ValueError('published sector-0 cubic mismatch')
    report = analyze(M, -5, -4, det)
    smallest = isolates(det)[0][0]
    event, = report['events']
    a, b = sp.Rational(event['lo']), sp.Rational(event['hi'])
    if not (smallest[1] >= a and smallest[0] <= b and sp.Rational('-4.611585') < a < b < sp.Rational('-4.611584')):
        raise ValueError('published smallest root bracket mismatch')
    witnesses = [at_point(M, sp.Rational(x)) for x in ('-4.62', '-4.60')]
    if [w['inertia'] for w in witnesses] != [(1, 0, 1), (0, 0, 2)] or event['at'] != (0, 1, 1) or event['kind'] != 'floor_gain':
        raise ValueError('sector-0 sign gate failed')
    return report | dict(published_cubic_exact=True, smallest_real_root=True, witnesses=witnesses,
                         scaled_determinant=str(reference))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_spec():
    if sha256(Path(__file__).with_name('SPEC.md')) != SPEC_HASH:
        raise ValueError('frozen spec hash mismatch')


def common_receipt():
    return dict(status='PASS', spec_sha256=SPEC_HASH, python_module_sha256=sha256(Path(__file__)),
                sympy_version=sp.__version__, t='3', y='3/2', operator='H+GG*',
                inertia_order=['negative', 'zero', 'positive'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', type=int, choices=[1], required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    check_spec()
    report = common_receipt() | dict(stage=1, block=[0, -1], results=sector0())
    with args.output.open('x', encoding='utf-8', newline='\n') as file:
        json.dump(report, file, indent=2)
        file.write('\n')


if __name__ == '__main__':
    main()
