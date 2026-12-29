"""Exact checks for The price of climbing. Run with Python 3 and SymPy."""

from sympy import Matrix, MatrixBase, Rational as R, diag, eye, simplify, sqrt, symbols


def check(actual, expected):
    delta = simplify(actual - expected)
    zero = delta.is_zero_matrix if isinstance(delta, MatrixBase) else delta == 0
    if not zero:
        raise AssertionError(delta)


def inner(B, C):
    return (B.T * C).trace()


def field(A):
    rows = [A.row(i) for i in range(3)]
    cof = Matrix.vstack(*(rows[i - 2].cross(rows[i - 1]) for i in range(3)))
    return cof - D * A


def energy(B):
    F = field(A0 + s * B)
    return inner(F, F).expand() / 2


def reading(B, slope, bend):
    check(inner(B, B), 1)
    check(A0.T * B, B.T * A0)
    f = energy(B)
    check(f.diff(s).subs(s, 0), slope)
    check(f.diff(s, 2).subs(s, 0), bend)


D = 2 * diag(3, 1, 1) / sqrt(3)
A0 = diag(-1, 3, 3) / sqrt(3)
s, a, b, c, d, h, j = symbols("s a b c d h j", real=True)
B = Matrix([[a, h, j], [-h / 3, b, c], [-j / 3, c, d]])
q = b + d
u2 = h**2 + j**2
check(A0.T * B, B.T * A0)
check(field(A0), diag(5, -3, -3))
L = field(A0 + s * B).diff(s).subs(s, 0)
check(sqrt(3) * L, Matrix([
    [3 * (q - 2*a), -5*h, -5*j],
    [-7*h/3, 3*a - q - b, -c],
    [-7*j/3, -c, 3*a - q - d],
]))

f = energy(B)
slope = f.diff(s).subs(s, 0)
bend = f.diff(s, 2).subs(s, 0)
cost = bend + R(14, 3) * inner(B, B)
k = q - 2*a
check(slope, 8 * sqrt(3) * k)
check(cost, R(4, 3) * (4*k**2 + (a - q)**2 + 2*q**2 + 10*u2))
check(cost, 19*slope**2/648 + 3*(q + k/9)**2 + R(40, 3)*u2)
check(bend, 18*a**2 - 24*a*q + 7*q**2 - R(7, 3)*(b-d)**2
      - R(28, 3)*c**2 + R(220, 27)*u2)
reading(diag(0, 2, -1) / sqrt(5), 8*sqrt(R(3, 5)), -R(14, 5))
reading(diag(0, 4, -3) / 5, 8*sqrt(3)/5, -R(322, 75))

E = diag(0, 1, -1) / sqrt(2)
T = Matrix([[0, 0, 0], [0, 0, 1], [0, 1, 0]]) / sqrt(2)
J = Matrix([[0, 0, 0], [0, 0, -1], [0, 1, 0]])
check((J*E - E*J)/2, T)
check((J*T - T*J)/2, -E)
# Rational parametrization of the unit circle, with its omitted point.
z = symbols("z", real=True)
C, S = (1-z**2)/(1+z**2), 2*z/(1+z**2)
turn = Matrix([[1, 0, 0], [0, C, -S], [0, S, C]])
check(turn*E*turn.T, (C**2 - S**2)*E + 2*C*S*T)
check(turn*T*turn.T, -2*C*S*E + (C**2 - S**2)*T)
for H in (C*E + S*T, -E):
    check(energy(H), R(43, 2) - 7*s**2/3 + s**4/8)

# Both sets of three marks on the same floor curve.
curve = energy(E)
check(curve.subs(s, -1) - curve.subs(s, -2), R(41, 8))
check(curve.subs(s, 0) - curve.subs(s, -1), R(53, 24))
check(curve.subs(s, -1) - (curve.subs(s, -2) + curve.subs(s, 0))/2, R(35, 24))
for point in (-sqrt(R(56, 3)), 0, sqrt(R(56, 3))):
    check(curve.subs(s, point), R(43, 2))

# Use the full six-variable field polynomial, not just the floor curve.
step = symbols("step", positive=True)
second = (f.subs(s, step) - 2*f.subs(s, 0) + f.subs(s, -step)) / step**2
cof = field(B) + D*B
check(second, bend + step**2 * inner(cof, cof))
check((4*second.subs(step, step/2) - second)/3, bend)

# Three new readings, with the center known. Keep the whole field polynomial.
g = f - R(43, 2)
check(81*g.subs(s, -step/3) + 64*g.subs(s, step/2) - 5*g.subs(s, step),
      10*step**2*bend)


def higher_coefficients(axial, trace, mixed_sq, det, xi):
    k0 = trace - 2*axial
    t0 = (3*trace - 8*axial)*det + (3*axial - trace)*(axial*trace + mixed_sq/3)
    r0 = (det**2 - 10*mixed_sq*det/9 + axial**2*(trace**2 - 2*det)
          + 2*axial*mixed_sq*trace/3 + mixed_sq**2/9)
    return Matrix([t0 + xi, r0 + (k0 + 7*trace/3)*xi])


# Set the second mixed entry to zero. In the note's notation e=d and ell=c.
subfamily = f.subs(j, 0).expand()
check(Matrix([sqrt(3)*subfamily.coeff(s, 3), 2*subfamily.coeff(s, 4)]),
      higher_coefficients(a, q, h**2, b*d - c**2, h**2*d/3))

# Only now impose the unit norm. Differentiate at fixed slope and bend.
k0, Q, trace, xi = symbols("k0 Q trace xi", real=True)
axial = (trace - k0)/2
mixed_sq = R(3, 40)*(Q + R(14, 3) - 152*k0**2/27 - 3*(trace + k0/9)**2)
det = (axial**2 + trace**2 - 1)/2 + 5*mixed_sq/9
coeffs = higher_coefficients(axial, trace, mixed_sq, det, xi)
jac = coeffs.jacobian([xi, trace]).det()
check(jac.diff(xi), R(7, 3))
room = 1 - axial**2 - 10*mixed_sq/9 - trace**2/2
check(room.subs({Q: 0, trace: -k0/9}), R(11, 18) + 25*k0**2/162)

N = diag(-2, 1, 1) / sqrt(6)
P = eye(3) / sqrt(3)
x, y = inner(B, N), inner(B, P)
check(slope, 24*sqrt(2)*x)
check(cost, 19*slope**2/648 + 4*(y + slope/36)**2 + 12*R(10, 9)*u2)
K = Matrix([[18, -12*sqrt(2)], [-12*sqrt(2), 14]])
U = Matrix([[-sqrt(2), 1], [1, sqrt(2)]]) / sqrt(3)
check(K.trace(), 32)
check(K.det(), -36)
check(U.T*K*U, Matrix([[98, 8*sqrt(2)], [8*sqrt(2), -2]])/3)

transition = 144/sqrt(34)
W = -diag(10, 1, 1) / sqrt(102)
check(transition * (N/(24*sqrt(2)) - P/36), W)
reading(W, transition, -R(14, 3) + 19*transition**2/648)
zero = 12 * sqrt(R(21, 19))
reading(zero/transition*W + sqrt(1-(zero/transition)**2)*E, zero, 0)
reading(N, 24*sqrt(2), R(98, 3))
reading(N/(2*sqrt(2)) + sqrt(R(7, 8))*E, 12, 0)
reading(N/(2*sqrt(2)) - P/3 + sqrt(R(55, 72))*E, 12, -R(4, 9))
print("Exact identities verified: field, floor, chords, three readings, coefficient map,"
      " turn, slope cost and thresholds.")
