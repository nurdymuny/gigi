"""Levi-Civita data of the Berger metric g_t = diag(t,1,1) in the orthonormal left-invariant frame
E1 = e1/sqrt(t), E2 = e2, E3 = e3, with [e_i, e_j] = 2 eps_ijk e_k. Exact (sympy)."""
import sympy as sp
t = sp.symbols('t', positive=True)
st = sp.sqrt(t)
scale = [st, 1, 1]                       # e_i = scale_i * E_i
eps = sp.LeviCivita
# [E_i, E_j] = c[i][j][k] E_k
c = [[[sp.simplify(2 * eps(i, j, k) * scale[k] / (scale[i] * scale[j])) for k in range(3)] for j in range(3)] for i in range(3)]
# Koszul for orthonormal left-invariant frame: G[i][j][k] = <nabla_{E_i} E_j, E_k> = 1/2 (c_ij^k - c_jk^i + c_ki^j)
G = [[[sp.simplify(sp.Rational(1, 2) * (c[i][j][k] - c[j][k][i] + c[k][i][j])) for k in range(3)] for j in range(3)] for i in range(3)]
def nabla(i, v):  # v = coefficient vector of a left-invariant vector field
    return [sum(v[j] * G[i][j][k] for j in range(3)) for k in range(3)]
def bracket(u, v):
    return [sum(u[i] * v[j] * c[i][j][k] for i in range(3) for j in range(3)) for k in range(3)]
E = [[1 if a == b else 0 for b in range(3)] for a in range(3)]
def nab(u, v):  # nabla_u v for left-invariant u, v
    return [sum(u[i] * nabla(i, v)[k] for i in range(3)) for k in range(3)]
def Rm(x, y, z):
    a = nab(x, nab(y, z)); b = nab(y, nab(x, z)); cc = nab(bracket(x, y), z)
    return [sp.simplify(a[k] - b[k] - cc[k]) for k in range(3)]
Ric = sp.Matrix(3, 3, lambda j, k: sp.simplify(sum(Rm(E[i], E[j], E[k])[i] for i in range(3))))
# 1-form connection matrices: (nabla_i w)_j = E_i(w_j) - sum_k G[i][j][k] w_k   =>  Gam_i[j,k] = -G[i][j][k]
Gam = [sp.Matrix(3, 3, lambda j, k: -G[i][j][k]) for i in range(3)]
sumdiv = [sp.simplify(sum(G[i][i][k] for i in range(3))) for k in range(3)]
if __name__ == "__main__":
    print("sum_i nabla_{E_i}E_i =", sumdiv)
    print("Ric =", Ric, " at t=1:", Ric.subs(t, 1))
    for i in range(3):
        print(f"Gam_{i+1} =", Gam[i], " antisym:", sp.simplify(Gam[i] + Gam[i].T) == sp.zeros(3))
