"""UNREGISTERED post hoc check of the quadratic handoff law (review record, not a registered result).
Six-site ring, increments x(eps) = (1, 1+eps, 1+2eps) repeated, uniform NNN weight at the
local positivity boundary t=1 (couplings a_i = x_(i-1)/x_i + 2 + x_(i+1)/x_i).
eps=0 is the uniform DKO ring; eps=1 is the registered (7,4,3) ring.
Smallest loss-of-positivity root per spin sector, from S^z-sector determinants on the
complement of the polarized vector, divided sector by sector."""
import sys; sys.path.insert(0, '.')
from fractions import Fraction as Fr
import sympy as sp
from indep import op_matrix

def sector_polys(a):
    n = len(a); t = sp.Symbol('t'); q = {}
    NN = [(i, (i+1) % n, a[i]) for i in range(n)]; NNN = [(i, (i+2) % n, 1) for i in range(n)]
    for s in range(0, n//2):
        k = n//2 - s
        st, MA = op_matrix(n, k, NN); _, MN = op_matrix(n, k, NNN); d = len(st)
        A = sp.zeros(d); N = sp.zeros(d)
        for (r, c), w in MA.items(): A[r, c] += sp.Rational(Fr(w).numerator, Fr(w).denominator)
        for (r, c), w in MN.items(): N[r, c] += w
        B = sp.zeros(d, d-1)
        for j in range(1, d): B[j, j-1] = 1; B[0, j-1] = -1
        pts = [(tv, (B.T*(A - tv*N)*B).det(method='bareiss')) for tv in range(0, d+2)]
        q[s] = sp.Poly(sp.interpolate(pts, t), t)
    p = {n//2 - 1: q[n//2 - 1]}
    for s in range(n//2 - 2, -1, -1):
        quo, rem = sp.div(q[s], q[s+1]); assert rem.is_zero; p[s] = sp.Poly(quo, t)
    return p

for eps in [Fr(0), Fr(1, 160), Fr(1, 80), Fr(1, 40), Fr(1, 20), Fr(1, 10), Fr(1)]:
    x = [1, 1 + eps, 1 + 2*eps] * 2; n = 6
    a = [Fr(x[i-1], 1)/x[i] + 2 + Fr(x[(i+1) % n], 1)/x[i] for i in range(n)]
    p = sector_polys(a)
    roots = {}
    for s, P in p.items():
        rr = sorted(r for r in sp.real_roots(P))
        roots[s] = float(rr[0])
    first = min(roots, key=roots.get)
    line = f"eps={str(eps):>6}: smallest roots by spin " + ", ".join(f"S{s}:{roots[s]:.12f}" for s in sorted(roots))
    if eps: line += f" | first=S{first} | (t6-1)/eps^2 = {(roots[0]-1)/float(eps)**2:.8f}"
    else: line += f" | first=S{first}"
    print(line, flush=True)
