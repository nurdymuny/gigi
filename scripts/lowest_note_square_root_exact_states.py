"""Slow homogeneous SU(2) model: V = (1/2) sum |F_i|^2, F_i = w_i q_i - g q_j x q_k (cyclic).
Claim: V = (1/2)|grad Phi|^2 with Phi = (1/2) sum w_i |q_i|^2 - g det(q1,q2,q3), Laplacian(Phi) constant,
so psi_n = (q+ . q+)^n exp(-Phi) are exact eigenstates of H = -(1/2)Lap + V with E = (1/2)Lap(Phi) + 2 n w_2."""
import sympy as sp
g, t = sp.symbols('g t', positive=True)
w = [sp.sqrt(t), 1/sp.sqrt(t), 1/sp.sqrt(t)]
Q = [sp.Matrix(sp.symbols(f'q{i}_1:4', real=True)) for i in (1, 2, 3)]
allv = [x for q in Q for x in q]
det = Q[0].dot(Q[1].cross(Q[2]))
Phi = sum(w[i] * Q[i].dot(Q[i]) for i in range(3)) / 2 - g * det
F = [w[0]*Q[0] - g*Q[1].cross(Q[2]), w[1]*Q[1] - g*Q[2].cross(Q[0]), w[2]*Q[2] - g*Q[0].cross(Q[1])]
gradPhi = [sp.diff(Phi, x) for x in allv]
print("grad Phi = F:", all(sp.expand(gradPhi[3*i + k] - F[i][k]) == 0 for i in range(3) for k in range(3)))
lapPhi = sp.simplify(sum(sp.diff(Phi, x, 2) for x in allv)); print("Lap Phi =", lapPhi)
V = sp.expand(sum(Fi.dot(Fi) for Fi in F) / 2)
def H(psi): return sp.expand(-sum(sp.diff(psi, x, 2) for x in allv) / 2) + V * psi
qp = (Q[1] + sp.I * Q[2]) / sp.sqrt(2); qm = (Q[1] - sp.I * Q[2]) / sp.sqrt(2)
wv = sp.expand(qp.dot(qp)); E0 = lapPhi / 2; v = w[1]
for n in (0, 1, 2, 3):
    psi = wv**n * sp.exp(-Phi)
    resid = sp.simplify(sp.expand(H(psi) * sp.exp(Phi)) - (E0 + 2*n*v) * sp.expand(wv**n))
    print(f"n={n}: H psi_n - (Lap Phi/2 + {2*n}v) psi_n = {resid}")
# the neutral pair is not of this type: the cubic drift does not annihilate q+ . q-
neutral = sp.expand(qp.dot(qm))
drift = sp.expand(sum(sp.diff(-g*det, x) * sp.diff(neutral, x) for x in allv))
print("cubic drift on q+.q- :", sp.factor(drift), "(nonzero, so the neutral state is not protected)")
