import sympy as sp
A, B, C, D, t, g, a, b, c, d, z = sp.symbols('A B C D t g a b c d z', positive=True)
u = sp.sqrt(A*t/C); v = sp.sqrt(B/(t*D)); p = sp.sqrt(A)/D; q = sp.sqrt(B/(C*D))
split = -(4*q/(u*v))*(p + v*q/u)                       # delta_C - delta_H with kappa_ad = 2
print("pq/(uv) =", sp.simplify(p*q/(u*v)), "| q^2/u^2 =", sp.simplify(q**2/u**2))
print("split - [-(4/D)(1 + B/(A t))] =", sp.simplify(split + 4/D*(1 + B/(A*t))))
print("depends on C:", sp.simplify(sp.diff(split, C)) != 0)
S3 = (-4/D*(1 + B/(A*t))).subs(t, 3)
ser = sp.series(S3.subs({A: 1+a*g**2, B: 1+b*g**2, D: 1+d*g**2}), g, 0, 4).removeO()
print("residual expansion at t=3:", sp.expand(ser), "| (4/3)(4d+a-b) =", sp.expand(sp.Rational(4,3)*(4*d+a-b)))
# change the common factor by (1 + z g^2): residuals shift by -z, g_R^2 by 1/(1+z g^2); total must be unchanged at order g^4
tot = lambda aa, bb, dd, gr2: gr2*(-sp.Rational(16,3) + sp.Rational(4,3)*(4*dd+aa-bb)*gr2)
gR2 = sp.symbols('gR2', positive=True)
diff = sp.series(tot(a-z, b-z, d-z, gR2) - tot(a, b, d, gR2*(1+z*gR2)), gR2, 0, 3).removeO()   # old g_R^2 = new*(1+z*new)
print("coefficient shift when the common factor changes:", sp.simplify(sp.Rational(4,3)*(4*(d-z)+(a-z)-(b-z)) - sp.Rational(4,3)*(4*d+a-b)),
      "| total through g_R^4 unchanged:", sp.simplify(diff) == 0)
