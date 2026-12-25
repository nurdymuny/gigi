import sympy as sp
p = sp.symbols('p', positive=True)
t = p**2 / (2 * (4 - p)); b = p / sp.sqrt(t); mu = b**2; h2 = 4 / (8 + mu); h = sp.sqrt(h2); l = -b * h / 2
k1, k2 = 4 * t, 4 / t; delta = (2 * sp.sqrt(t) + 2 / sp.sqrt(t))**2 - mu; N = p**2 - 2 * p + 8; y = p - 2
q1, q2 = l**2 / 8, h2 / (4 * (1 + 1 / t)); R1, R2 = 2 * h2, 1 - h2
T2 = (b - 2 * sp.sqrt(t) - 4 / sp.sqrt(t))**2 * (l + sp.sqrt(t) * h)**2 / (1 + t)
A1 = 2 * R1 / k1 + (2 * mu / k1 - 10) * q1; U2 = 2 * R2 / k2 + (2 * mu / k2 - 10) * q2
chk = lambda e, f: sp.simplify(sp.radsimp(e - f)) == 0
print("t = p^2/(2(4-p)) gives p = sqrt(t) b:", chk(sp.sqrt(t) * b, p), "| mu = 2(4-p):", chk(mu, 2 * (4 - p)), "| h^2 = 2/(8-p):", chk(h2, 2 / (8 - p)))
print("q1* = (4-p)/(8(8-p)):", chk(q1, (4 - p) / (8 * (8 - p))), "| q2* = p^2/(2(8-p)N):", chk(q2, p**2 / (2 * (8 - p) * N)))
print("A1* = -(4-p)(p-2)(p+4)/((8-p)p^2):", chk(A1, -(4 - p) * (p - 2) * (p + 4) / ((8 - p) * p**2)))
print("U2 = p^2(p-2)(12-y^2)/(2(8-p)(4-p)N):", chk(U2, p**2 * (p - 2) * (12 - y**2) / (2 * (8 - p) * (4 - p) * N)))
print("delta = 8(p^2-3p+4)(p+4)/((4-p)p^2):", chk(delta, 8 * (p**2 - 3 * p + 4) * (p + 4) / ((4 - p) * p**2)))
print("T2 = 64(p^2-4p+8)^2(p-2)^2/((4-p)p^2(8-p)N):", chk(T2, 64 * (p**2 - 4 * p + 8)**2 * (p - 2)**2 / ((4 - p) * p**2 * (8 - p) * N)))
ratio = sp.simplify(2 * T2 / (k2 * delta * U2))
print("2T2/(k2 delta U2) = 4y(4+y^2)^2/((y^2+y+2)(6+y)(12-y^2)):", chk(ratio, 4 * y * (4 + y**2)**2 / ((y**2 + y + 2) * (6 + y) * (12 - y**2))))
f = sp.lambdify(p, ratio); import numpy as np; ps = np.linspace(2 + 1e-6, 3, 20001)
print("max of the ratio on 2 < p <= 3 (0 < y <= 1):", max(f(ps)), " (paper's bound 25/66 =", 25 / 66, ")")
A_st_diff = (A1 + 6 * q1) - (U2 - 2 * T2 / (k2 * delta) + 6 * q2)
print("6(A1st - A2st) at the tie p = 3:", sp.nsimplify(sp.simplify(6 * A_st_diff.subs(p, 3))), "| -3061/462 =", -3061 / 462)
print("A1*(3) =", sp.simplify(A1.subs(p, 3)), "| A2*(3) =", sp.nsimplify(sp.simplify((U2 + 2 * T2 * (1 / delta**2 - 1 / (k2 * delta))).subs(p, 3))))
