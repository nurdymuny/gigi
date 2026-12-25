"""The s -> 0 limit of the ruler's slow amplitude correction, with the full homogeneous observable:
Z_i = -(1/c_i) chi(2 L_s/lambda_1) B_i,  B_i = -c_i M_i + M_j x M_k,  L_s = sum_a ad(M_a)^T ad(M_a) on constants,
M = 2 g q, chi(x) = 1 - x + O(x^2), lambda_1 = 2 + 1/t.  Symbolic expansion of Z+.Z+ through g^4, then Gaussian averages."""
import sympy as sp
g, t = sp.symbols('g t', positive=True)
w1, v = sp.sqrt(t), 1 / sp.sqrt(t); lam1 = 2 + 1 / t; c = [2 * w1, 2 * v, 2 * v]
q = [sp.Matrix(sp.symbols(f'q{i}_1:4', real=True)) for i in (1, 2, 3)]
M = [2 * g * qi for qi in q]
B = [-c[0] * M[0] + M[1].cross(M[2]), -c[1] * M[1] + M[2].cross(M[0]), -c[2] * M[2] + M[0].cross(M[1])]
Ls = lambda phi: sum(((Ma.dot(Ma)) * phi - (Ma.dot(phi)) * Ma for Ma in M), sp.zeros(3, 1))
Z = [-(B[i] - (2 / lam1) * Ls(B[i])) / c[i] for i in range(3)]          # chi(x) ~ 1 - x through this order
Zp = (Z[1] + sp.I * Z[2]) / sp.sqrt(2); qp = (q[1] + sp.I * q[2]) / sp.sqrt(2)
w = sp.expand(qp.dot(qp)); S1 = sp.expand(q[0].dot(q[0]) * w - (q[0].dot(qp))**2)
ZZ = sp.expand(Zp.dot(Zp))
pred = sp.expand(4 * g**2 * (w - g**2 * (1 / v**2 + 16 / lam1) * S1))
print("Z+.Z+ = 4g^2 [ w - g^2 (1/v^2 + 16/lambda_1) S1 ] + O(g^6):", sp.simplify(sp.expand(ZZ - pred).subs(g, g).series(g, 0, 5).removeO()) == 0)
# transverse filter terms cancel on q+ identically:
S23 = sum(((q[k].dot(q[k])) * w - (q[k].dot(qp))**2 for k in (1, 2)), 0)
print("transverse filter part sum_{j=2,3} (|q_j|^2 w - (q_j.q+)^2) =", sp.simplify(sp.expand(S23)))
# Gaussian average of S1 over the axial row (variance 1/(2 w1) per component)
x = q[0]; avg = sp.expand(S1)
for comp in x:
    poly = sp.Poly(avg, comp); out = 0
    for (k,), coeff in poly.terms():
        out += coeff * (0 if k % 2 else sp.factorial2(k - 1) * (1 / (2 * w1))**(k // 2))
    avg = sp.expand(out)
print("<S1>_axial = w / w1:", sp.simplify(avg - w / w1) == 0)
h_measure = 2 * sp.sqrt(t)                                   # eq. (5.7), confirmed independently
h_obs = -4 * (1 / v**2 + 16 / lam1) / w1                     # cross term of Z+.Z+ squared, weighted mean 1/w1
h = sp.simplify(h_measure + h_obs); r = sp.simplify(h / 4)
L = 4 * (1 + 1 / t); J = -(t + 1) / sp.sqrt(t) * (22 + 4 / t - 4 / t**2 + 8 / (t * (t - 1)))
I = sp.simplify(J + L * r)
print("h_slow(s->0) =", sp.simplify(h), "| r_slow =", r)
print("at t = 3: h =", sp.nsimplify(h.subs(t, 3)), "=", float(h.subs(t, 3)), "| r =", float(r.subs(t, 3)),
      "| I_slow =", sp.nsimplify(sp.radsimp(I.subs(t, 3))), "=", float(I.subs(t, 3)),
      "| linear control -800/(9 sqrt 3) =", float(-800 / (9 * sp.sqrt(3))))
for tt in (1.5, 3, 4.5, 7, 20): print(f"  t={tt}: r_slow = {float(r.subs(t, tt)):+.4f} (linear control {float(sp.sqrt(tt)/2):+.4f}), I_slow = {float(I.subs(t, tt)):+.3f}")
