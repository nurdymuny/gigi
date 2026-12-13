"""Exact bordered coefficients and verified small-matrix operations."""

from fractions import Fraction

from flint import acb_mat, arb, ctx
import sympy as sp


ctx.prec = 160


def require(condition, message):
    if not condition:
        raise ValueError(message)


def block(a, rows, cols):
    return acb_mat(len(rows), len(cols), [a[i, j] for i in rows for j in cols])


def interval(lo, hi):
    lo, hi = Fraction(lo), Fraction(hi)
    require(lo <= hi, "invalid interval order")
    return arb(str(lo)).union(arb(str(hi)))


def exact_dyadic(value):
    mantissa, exponent = map(int, value.man_exp())
    return Fraction(mantissa)*Fraction(2)**exponent


def verified_solve(a, b):
    n = a.nrows()
    require(n > 0 and a.ncols() == n and b.nrows() == n, "invalid linear solve dimensions")
    one = acb_mat(n, n, [int(i == j) for i in range(n) for j in range(n)])
    try:
        c = a.mid().inv().mid()
    except ZeroDivisionError as exc:
        raise ValueError("invertibility unresolved at midpoint") from exc
    residual = one-c*a
    upper = max(sum((abs(residual[i, j]).abs_upper() for j in range(n)), arb(0)).upper()
                for i in range(n))
    require(upper < arb("1/2"), "invertibility contraction gate failed")
    try:
        z = a.solve(b, algorithm="precond")
    except ZeroDivisionError as exc:
        raise ValueError("verified solve refused") from exc
    enclosure = a*z-b
    require(all(enclosure[i, j].contains(0) for i in range(n) for j in range(b.ncols())),
            "verified solve failed residual inclusion")
    return z, upper


def normalized_chart(a, nfield):
    n = a.nrows()
    require(0 < nfield <= n == a.ncols(), "invalid minor chart dimensions")
    for i in range(nfield):
        rest = [k for k in range(n) if k != i]
        # A 1D input needs no minor solve.
        if not rest:
            return acb_mat([[1]]), i, arb(0)
        try:
            z, bound = verified_solve(block(a, rest, rest), -block(a, rest, [i]))
        except ValueError:
            continue
        v = acb_mat([[1 if k == i else z[rest.index(k), 0]] for k in range(n)])
        length = sum((abs(v[k, 0])**2 for k in range(nfield)), arb(0)).sqrt()
        require(length > 0, "field normalization failed")
        return v/length, i, bound
    raise ValueError("no verified physical minor chart")


def border(h, g):
    return h.row_join(g).col_join(g.H.row_join(sp.zeros(g.cols)))


def coefficients(h, g, lam):
    h0, h1, h2 = h
    g0, g1 = g
    return tuple(m.applyfunc(sp.expand) for m in (
        border(h0 - lam*sp.eye(h0.rows), g0), border(h1, g1), border(h2, 0*g1)
    ))


def verify_support(matrices, charges):
    for m, differences in zip(matrices, ((0,), (2,), (0, 4)), strict=True):
        require(m.shape == (len(charges), len(charges)) and
                (m-m.H).applyfunc(sp.expand).is_zero_matrix, "pencil not exactly Hermitian")
        require(all(m[i, j] == 0 for i, qi in enumerate(charges) for j, qj in enumerate(charges)
                    if abs(qi-qj) not in differences), "exact charge support failed")


def coupling_entry(direct, left, middle, right, column):
    response, bound = verified_solve(middle, right*column)
    return (direct*column - left*response)[0, 0], bound


def pair_norm(entries):
    require(len(entries) == 2, "need both twist couplings")
    return sum((abs(z)**2 for z in entries), arb(0)).sqrt()
