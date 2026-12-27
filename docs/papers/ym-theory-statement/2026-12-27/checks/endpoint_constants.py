"""Exact local coefficient algebra. Does not sample the tower or a stretch."""

from sympy import QQ, Rational, bernoulli, binomial, diff, expand, factorial, symbols
from sympy.polys.rings import ring

if not __debug__:
    raise RuntimeError("Enable assertions")

# Nine slots. Spacing l and field x in the local radial normalization.
R, p, e, l, x = ring("p,e,l,x", QQ)
one = R.one
slots = tuple(range(-4, 5))
limit = 6


def cut(poly):
    return R.from_dict({a: v for a, v in poly.items() if a[2] <= limit and a[3] <= 2})


def add(*matrices):
    result = {}
    for matrix in matrices:
        for row, entries in matrix.items():
            target = result.setdefault(row, {})
            for col, a in entries.items():
                target[col] = target.get(col, R.zero) + a
    return result


def scale(a, M):
    return {i: {j: cut(a * b) for j, b in row.items() if b} for i, row in M.items()}


def mul(A, B):
    result = {}
    for i, row in A.items():
        out = result.setdefault(i, {})
        for j, a in row.items():
            if not a:
                continue
            for k, b in B.get(j, {}).items():
                if b:
                    out[k] = out.get(k, R.zero) + a * b
    return {i: {k: cut(b) for k, b in row.items() if b} for i, row in result.items()}


def diag(fn):
    return {n: {n: fn(n)} for n in slots}


def power_sum(A, indices):
    # Select the diagonal in the centre rather than tracing the nine slots.
    row = {i: {i: one} for i in indices}
    result = R.zero
    coefficient = QQ(1)
    for j in range(1, limit + 3):
        coefficient *= QQ(3 - 2 * j, 2 * j)
        row = mul(row, A)
        for i in indices:
            result += row[i].get(i, R.zero) * coefficient
    return result


def trace(axis):
    # In helicity order +,0,- the raising spin matrix has entries 2,
    # lowering 1. Put the entire squared link in the reverse scalar edge.
    I = diag(lambda n: one)
    U = diag(lambda n: p + 2 * n * e * l)
    up = {n + 1: {n: one} for n in slots[:-1]}
    down = {
        n: {n + 1: 1 - p * p - 2 * p * (2 * n + 1) * l - e * (2 * n + 1) ** 2 * l * l}
        for n in slots[:-1]
    }
    along = U if axis == 1 else scale(QQ(1, 2), add(up, down))
    D = add(
        diag(
            lambda n: (
                4 * n * (e - 1) * p * l + (4 * n * n * (e - 1) - 1) * e * l * l + x * x
            )
        ),
        scale(2 * x, along),
    )  # D minus identity
    inv = I
    for _ in range(limit + 2):
        inv = add(I, scale(-one, mul(D, inv)))

    E = [0, 1, 0] if axis == 1 else [-1, 0, QQ(1, 2)]
    dual = [0, 1, 0] if axis == 1 else [-QQ(1, 2), 0, 1]
    T = [scale(-one, down), U, scale(QQ(1, 2), up)]
    row = [scale(-QQ(1, 2), up), U, down]
    T = [add(A, scale(x * b, I)) for A, b in zip(T, E)]
    row = [add(A, scale(x * b, I)) for A, b in zip(row, dual)]
    left = [mul(A, inv) for A in T]
    right = [mul(inv, A) for A in row]
    centre = add(along, scale(x, I))
    k = 4 if axis == 1 else 4 * e**2
    blocks = {}
    for i in range(3):
        for j in range(3):
            parts = []
            if i == j:
                parts += [
                    D,
                    scale((4 if i == 1 else 4 * e**2) * l * l, I),
                    scale(l * (4 * e - 2) * (1 - i), U),
                ]
            if j == i + 1:
                parts.append(scale(2 * l, down))
            if i == j + 1:
                parts.append(scale(l, up))
            spin = (
                (1 - i if i == j else 0)
                if axis == 1
                else (1 if j == i + 1 else QQ(1, 2) if i == j + 1 else 0)
            )
            parts.append(scale(x * l * (2 + 4 * e) * spin, I))
            # The moving projection is needed even for the rank-one field.
            proj = add(
                scale(one * E[i], right[j]),
                scale(one * dual[j], left[i]),
                scale(-one, mul(mul(left[i], centre), right[j])),
            )
            parts.append(scale(-k * x * l * l, proj))
            for n, terms in add(*parts).items():
                blocks.setdefault((i, n), {}).update(
                    {(j, m): a for m, a in terms.items()}
                )
    return power_sum(blocks, [(i, 0) for i in range(3)]) - power_sum(D, [0])


response = (e**2 * trace(1) - trace(2)) * QQ(1, 2)
P, t = symbols("p e")
E = t + (1 - t) * P**2


def g(j):
    return sum(
        Rational(c) * P**a * t**b
        for (a, b, h, k), c in response.items()
        if h == j and k == 2
    )


def beta(j):
    # The full mean discards the odd part.
    bulk = expand(E ** (j - 1) * g(2 * j)).as_poly(P)
    value = sum(c / (n + 1) for (n,), c in bulk.terms() if not n % 2)
    for m in range(1, j + 1):
        q = Rational(2 * (j - m) + 1, 2)
        poly = g(2 * (j - m))
        for _ in range(2 * m - 1):
            poly = expand(E * diff(poly, P) + q * diff(E, P) * poly)
            q += Rational(1, 2)
        value += (
            2 ** (2 * m)
            * bernoulli(2 * m, Rational(1, 2))
            / factorial(2 * m)
            * (poly.subs(P, 1) - poly.subs(P, -1))
            / 2
        )
    return expand(value)


assert expand(g(0) - (t * t * (1 - P**2) - (1 + P**2) / 2) / 2) == 0
assert all(g(j) == 0 for j in range(1, limit, 2))
assert beta(1) == 0
print("Even kernel, scalar symbol and second coefficient pass.")
fourth = t * (8 - 59 * t + 270 * t**2 - 191 * t**3 - 28 * t**4) / 30
sixth = (
    t
    * (
        -560
        + 14782 * t
        - 48992 * t**2
        + 48625 * t**3
        - 6720 * t**4
        - 8407 * t**5
        + 1024 * t**6
        + 248 * t**7
    )
    / 630
)
assert expand(beta(2) - fourth) == 0
assert expand(beta(3) - sixth) == 0
print("Fourth and sixth averaged polynomials pass")

# All subsequent comparisons are rational upper bounds, never point samples.
Q = Rational
b = Q(3, 250)
for j, poly, bound in [(2, fourth, Q(208, 100)), (3, sixth, 25)]:
    q = poly.as_poly(t)
    assert sum(abs(q.nth(i)) * b ** (i - 2) for i in range(2, q.degree() + 1)) < bound

# Angular and endpoint disks. The latter have b-coordinate shift at most
# 1/32 + 4/80 for roots, 1/32 + 5/80 for links.
assert Q(8 * 4, 3 * 32) + (16 * Q(4, 3) + 1) / (3 * 32**2) + Q(1, 32**2) < Q(42, 100)
u = Q(1, 40) + Q(4, 32)
assert Q(4, 3) * (2 * u + u * u / 3) + Q(4, 3 * 32**2) < Q(42, 100)
assert 1 + 2 * Q(5, 32) + Q(25, 3 * 32**2) < Q(134, 100)
dr = Q(1, 24)
u = Q(1, 32) + Q(4, 80)
assert 1 + u + dr * (1 + u) < Q(114, 100)
assert (1 + b) * u * (2 + u) + dr * ((1 + u) ** 2 + 2 * dr * (1 + u) ** 2) + (
    1 + b + dr
) / 80**2 < Q(23, 100)
v = u + Q(1, 80)
assert 2 + v * (2 + v) + dr * (1 + v) ** 2 < Q(24, 10)


def kernel(a, link, root, denom, h, low, high, proj, cost):
    a, link, root, denom, h, low, high = map(Q, (a, link, root, denom, h, low, high))
    L = a + (Q("1.16") if link <= Q("1.34") else Q("1.55"))
    assert (L - a) ** 2 >= link
    assert (1 + h / root) * (a * a + link) / denom + L / root < proj
    single = (1 / low + high / denom + 8 * h**2 / (low * denom)) / 4
    pair = (2 * high + 2 * h) ** 2 / (16 * low**3)
    assert 6 * (proj * single + proj**2 * pair) < cost


kernel("1.05", "1.34", ".76", ".58", Q(1, 32), ".72", "1.23", 8, 1000)
kernel("1.14", "2.4", ".50", ".25", Q(1, 80), ".47", "1.6", 24, 100000)
print("Disk, projection and frequency cost arithmetic passes")


# Midpoint moments and remainder. Use pi > 3 and zeta(2m) < 2.
def moments(j):
    return 1 + sum(
        Q(4, 40) * factorial(2 * m - 1) * Q(40, 96) ** (2 * m) for m in range(1, j + 1)
    )


assert 9 / (1 - 3 * b) < 10
em = (
    2
    + sum(Q(8, 32) * factorial(2 * m - 1) * Q(32, 240) ** (2 * m) for m in range(1, 9))
    + 4 * factorial(16) * Q(32, 240) ** 16
)
assert 3 * 24**2 * 10**5 * 80**16 * em < 2 * 10**39
assert 3 * Q(5, 3) ** 7 < 108
assert Q(1, 6) + Q(110, 850) < 1
assert Q(2 * 64 * 8, 7) < 160
assert 320 * Q(1024, 1023) ** 3 < 400


# Axial poles: sum q^-j from 2 by the first term and decreasing integral.
def inverse_sum(j):
    return Q(1, 2**j) + Q(1, (j - 1) * 2 ** (j - 1))


assert Q(1, 16) * (
    (Q(21, 10) * Q(6, 5)) ** 5 * inverse_sum(5) / 4
    + Q(21, 10) ** 3 * Q(6, 5) ** 4 * inverse_sum(3)
) < Q(1, 2)
K = 1023
high = sum(
    10**4 * 32 ** (2 * j) * moments(j) / ((2 * j - 2) * K ** (2 * j - 2))
    for j in range(4, 8)
)
tail = (
    Q(2, K)
    + Q(401, 2 * K**2)
    + Q(208, 200 * K**2)
    + Q(25, 4 * K**4)
    + high
    + Q(2 * 10**39, 14 * K**14)
)
assert tail < Q(6, 1000)
print("Summed high-spin error < 0.006 sqrt(r). The lower range is not tested.")


# Higher linear coefficients from the primitive at infinity.
def slope(j):
    value = -binomial(Q(3, 2), j) / 6
    for m in range(1, j + 1):
        c = 2 ** (2 * m) * bernoulli(2 * m, Q(1, 2)) / factorial(2 * m)
        gamma = 2 ** (2 * m - 1) * factorial(2 * m - 1) * binomial(Q(1, 2), 2 * m - 1)
        value -= c * gamma * binomial(Q(3, 2) - 2 * m, j - m) / 2
    return -2 * (j - 1) * value


slopes = [slope(j) for j in range(2, 8)]
assert slopes[0] == fourth.diff(t).subs(t, 0)
assert slopes[1] == sixth.diff(t).subs(t, 0)
assert 24 * 10**5 * 80**16 * em < 3 * 10**37
rect = sum(abs(s) / K ** (2 * j - 1) for j, s in enumerate(slopes, 2))
raw = tail - Q(1, K) - Q(401, 2 * K**2) + 3 * 10**37 / (14 * b * K**14) + rect
assert raw < Q(4, 1000)
print("Moment slopes:", slopes)
print("Raw upper tail with six corrections: error < 0.004 sqrt(r).")
