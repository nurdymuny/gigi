"""Exact second-variation matrix in the published reduced spin-2 convention."""

import sympy as sp

from coupling import coefficients, require, verify_support


X, E = sp.symbols("x e", real=True)
Y = sp.Rational(3, 2)
S3 = sp.sqrt(3)
LAM = sp.expand((X+6/S3)**2+2*S3*X-Y**2)


def expand(m):
    return m.applyfunc(sp.expand)


def assemble():
    weights = range(2, -3, -1)
    d, n = 5, 45
    jp = sp.zeros(d)
    for j, m in enumerate(weights):
        if j:
            jp[j-1, j] = sp.sqrt((2-m)*(3+m))
    spin = (-2*sp.I*sp.diag(*weights), -sp.I*(jp+jp.T), -(jp-jp.T))
    for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        require(expand(spin[i]*spin[j]-spin[j]*spin[i]-2*spin[k]).is_zero_matrix,
                "spin bracket convention failed")
    scales = (S3, 1, 1)
    strengths = (X, Y+E, Y-E)
    roots = sp.eye(3)
    m = [strengths[i]*roots[:, i] for i in range(3)]
    ad = [strengths[i]*sp.Matrix(3, 3, lambda b, c: sp.LeviCivita(i, c, b))
          for i in range(3)]
    deriv = [sp.kronecker_product(sp.eye(3), spin[i]/scales[i]) +
             sp.kronecker_product(ad[i], sp.eye(d)) for i in range(3)]

    h = sp.zeros(n)
    for i, j in ((0, 1), (0, 2), (1, 2)):
        structure = [2*sp.LeviCivita(i, j, k)*scales[k]/(scales[i]*scales[j]) for k in range(3)]
        df = sp.Matrix.hstack(*[
            -structure[k]*sp.eye(3*d) + (deriv[i] if k == j else sp.zeros(3*d))
            - (deriv[j] if k == i else sp.zeros(3*d)) for k in range(3)
        ])
        h = (h+df.H*df).as_mutable()
        flux = expand(ad[i]*m[j]-sum((structure[k]*m[k] for k in range(3)), sp.zeros(3, 1)))
        curvature = sp.Matrix(3, 3, lambda b, c: sum(flux[a]*sp.LeviCivita(b, c, a) for a in range(3)))
        ij = sp.kronecker_product(curvature, sp.eye(d))
        h[15*i:15*(i+1), 15*j:15*(j+1)] += ij
        h[15*j:15*(j+1), 15*i:15*(i+1)] += ij.T

    u3 = sp.Matrix([[0, 1, 0], [1/sp.sqrt(2), 0, 1/sp.sqrt(2)],
                    [-sp.I/sp.sqrt(2), 0, sp.I/sp.sqrt(2)]])
    u = sp.kronecker_product(u3, u3, sp.eye(d))
    v = -sp.I*sp.kronecker_product(u3, sp.eye(d))
    h = expand(u.H*expand(h)*u)
    g = expand(u.H*sp.Matrix.vstack(*deriv)*v)
    hs = tuple(h.applyfunc(lambda a: a.coeff(E, k)) for k in range(3))
    gs = tuple(g.applyfunc(lambda a: a.coeff(E, k)) for k in range(2))
    require(expand(h-hs[0]-E*hs[1]-E**2*hs[2]).is_zero_matrix and
            expand(g-gs[0]-E*gs[1]).is_zero_matrix, "unexpected polynomial degree")
    field = [cf+cl+mj for cf in (-1, 0, 1) for cl in (-1, 0, 1) for mj in weights]
    gauge = [cl+mj for cl in (-1, 0, 1) for mj in weights]
    b = coefficients(hs, gs, LAM)
    charges = field+gauge
    verify_support(b, charges)
    for q in (-4, 4):
        ix = [i for i, charge in enumerate(charges) if charge == q]
        require(len(ix) == 1 and ix[0] < n and b[0][ix[0], ix[0]] == 0,
                "exact gauge-orthogonal twist identity failed")
    return b, gs[0], charges
