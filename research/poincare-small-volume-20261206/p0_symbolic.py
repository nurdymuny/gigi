import sympy as sp
t=sp.symbols('t',positive=True); a,b=sp.symbols('a b',real=True)
M=sp.Matrix(3,3,lambda i,j: sp.Symbol(f'm{i}{j}',real=True))
eps=lambda i,j,k: sp.LeviCivita(i,j,k)
def F(M):
    return {(i,j,c): 2*(-sum(eps(i,j,k)*M[k,c] for k in range(3)) + sum(eps(x,y,c)*M[i,x]*M[j,y] for x in range(3) for y in range(3)))
            for i in range(3) for j in range(3) for c in range(3)}
# P0.1/P0.3 input: CS-type cubic and gradient structure: is the ASD rhs = -G^{-1} grad c for c = k(|M|^2 - 2 det M)?
g=[t,1,1]; Fm=F(M)
rhs=sp.zeros(3,3)
for k,i,j in [(0,1,2),(1,2,0),(2,0,1)]:
    for c in range(3): rhs[k,c]=sp.sqrt(g[k])*Fm[(i,j,c)]/sp.sqrt(g[i]*g[j])
c=(M*M.T).trace()-2*M.det()
Ginv=[sp.sqrt(t),1/sp.sqrt(t),1/sp.sqrt(t)]
grad=sp.Matrix(3,3,lambda k,cc: Ginv[k]*sp.diff(c,M[k,cc]))
# reduced ODE on diag(a,b,b)
sub={M[i,j]:0 for i in range(3) for j in range(3) if i!=j}; sub.update({M[0,0]:a,M[1,1]:b,M[2,2]:b})
print("a' =",sp.factor(rhs[0,0].subs(sub)),"  b' =",sp.factor(rhs[1,1].subs(sub)), " offdiag zero:", all(sp.simplify(rhs[i,j].subs(sub))==0 for i in range(3) for j in range(3) if i!=j), " c'' check:", sp.simplify(rhs[2,2].subs(sub)-rhs[1,1].subs(sub))==0)
# energy density identity: V = |F|^2 (orthonormal) equals (1/2)|grad c|_G^2 * const ?
mag=sum(Fm[(i,j,cc)]**2/(g[i]*g[j]) for i,j in [(0,1),(1,2),(0,2)] for cc in range(3))
gradsq=sum(Ginv[k]*sp.diff(c,M[k,cc])**2 for k in range(3) for cc in range(3))
k=sp.Symbol('k')
print("ASD rhs == -G^{-1} grad c :", sp.expand(rhs+grad)==sp.zeros(3,3))
q=sp.simplify(sp.expand(mag)/sp.expand(gradsq))
print("|F|^2_orth / G^{-1}(grad c,grad c) =", q)
