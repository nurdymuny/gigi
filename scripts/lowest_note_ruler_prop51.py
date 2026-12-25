"""Symbolic check of Sec. 5 / Prop. 5.1 of 'A Ruler in Charge Four'."""
import sympy as sp
y, z, L, J, al = sp.symbols('y z L J alpha')
l1, l2, l3, h1, h2, h3, a, b, c, d, t, v0s, dm, X = sp.symbols('l1 l2 l3 h1 h2 h3 a b c d t v0s dm X')
# solve (2) to first order: ratio of kernels at m_hat = v0^2 + dm, data with relative corrections h_i
dm_sol = sp.solve(sp.Eq((l1 - l2) * dm, (h1 - h2) * y / 4), dm)[0]
x_hat = sp.series(y * (1 + h1 * y / 4) / (1 + l1 * dm_sol), y, 0, 3).removeO()
r = sp.simplify(sp.expand(x_hat - y).coeff(y, 2))
print("m_hat - v0^2 =", sp.simplify(dm_sol), "| r =", r, "| matches note:", sp.simplify(r - (l1*h2 - l2*h1)/(4*(l1 - l2))) == 0)
# Delta in terms of x
yx = X - r * X**2
I = sp.expand(sp.series((-L * y + J * y**2).subs(y, yx), X, 0, 3).removeO()).coeff(X, 2)
print("I =", sp.simplify(I - (J + L * r)) == 0 and "J + L r", "(confirmed)")
# reparametrisation y = y' + z y'^2: h_i -> h_i + 4z, J -> J - L z
rz = r.subs({h1: h1 + 4*z, h2: h2 + 4*z})
print("r shifts by", sp.simplify(rz - r), "| I shift:", sp.simplify((J - L*z) + L*rz - (J + L*r)))
# weights: h_i,wt = -4d + 4 l_i v0^2 (b - d);  J_wt from (1)
hw = {h1: -4*d + 4*l1*v0s*(b - d), h2: -4*d + 4*l2*v0s*(b - d)}
r_wt = sp.simplify(r.subs(hw))
Dwt = sp.series((-4*y/(1 + d*y)) * (1 + (1 + b*y)/((1 + a*y)*t)), y, 0, 3).removeO()
J_wt = sp.simplify(sp.expand(Dwt).coeff(y, 2)); Lt = 4*(1 + 1/t)
print("r_wt =", r_wt, "| J_wt =", sp.simplify(J_wt), "| I_wt =", sp.simplify(J_wt + Lt*r_wt), "| at t=3:", sp.simplify((J_wt + Lt*r_wt).subs(t, 3)))
# third time residual
N = sp.simplify((h3 - h1)/4 - (l3 - l1)*dm_sol/y)
print("N/y =", N, "| note's form:", sp.simplify(N - ((h3 - h1) - (l3 - l1)/(l1 - l2)*(h1 - h2))/4) == 0)
print("N kills common shift & rate change:", sp.simplify(N.subs({h1: h1 + X, h2: h2 + X, h3: h3 + X}) - N) == 0,
      sp.simplify(N.subs({h1: 4*l1*v0s*dm, h2: 4*l2*v0s*dm, h3: 4*l3*v0s*dm})) == 0)
# operator renormalisation O -> (1 + alpha y) O : h_i -> h_i + 2 alpha
print("operator normalisation: r shift", sp.simplify(r.subs({h1: h1 + 2*al, h2: h2 + 2*al}) - r), "| I shift L*alpha/2")
