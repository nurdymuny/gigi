import sys, numpy as np, math
from pathlib import Path
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
import e03_potential as P, e03b_sectors as B, e03f_cs as C
root=Path(__file__).resolve().parents[3]
rng=np.random.default_rng(1)
def qmul(a,b):
    a0,a1,a2,a3=a; b0,b1,b2,b3=b
    return np.array([a0*b0-a1*b1-a2*b2-a3*b3, a0*b1+a1*b0+a2*b3-a3*b2, a0*b2-a1*b3+a2*b0+a3*b1, a0*b3+a1*b2-a2*b1+a3*b0])
def qexp(t,k):
    e=np.zeros(4); e[0]=math.cos(t); e[k+1]=math.sin(t); return e
G=P.group_2i(root)
print("2I: n",len(G),"norm err",max(abs(np.linalg.norm(g)-1) for g in G))
key=lambda q: tuple(np.round(q,8))
S=set(key(g) for g in G); print("closure", all(key(qmul(a,b)) in S for a in G for b in G), "distinct",len(S))
# invariants count per j
for j in [2,4,6,8,10,12,14,16,18,20,22,24,30]:
    R=P.rho(j); Avg=sum(P.rep(g,R) for g in G)/len(G); print("j",j,"invariants",round(np.trace(Avg).real,6))
R=P.rho(12)
# homomorphism
p=rng.normal(size=4);p/=np.linalg.norm(p); q=rng.normal(size=4);q/=np.linalg.norm(q)
print("hom err", np.abs(P.rep(qmul(p,q),R)-P.rep(p,R)@P.rep(q,R)).max())
S12=P.Sector12(root)
print("weights sum",S12.W.sum(),"orthonormal",S12.check_orthonormal())
u=S12.u; Wr=S12.wr
def h(x): return np.real(u.conj()@P.rep(x,R)@Wr)
x=rng.normal(size=4);x/=np.linalg.norm(x)
print("max |h(gx)-h(x)|",max(np.abs(h(qmul(g,x))-h(x)).max() for g in G))
print("max |h(xg)-h(x)|",max(np.abs(h(qmul(x,g))-h(x)).max() for g in G), "scale",np.abs(h(x)).max())
# derivative FD
dh=lambda x,k: np.real(u.conj()@P.rep(x,R)@R[k]@Wr)
eps=1e-5
for k in range(3):
    fd=(h(qmul(x,qexp(eps,k)))-h(qmul(x,qexp(-eps,k))))/(2*eps)
    fdL=(h(qmul(qexp(eps,k),x))-h(qmul(qexp(-eps,k),x)))/(2*eps)
    print("k",k,"right-flow FD err",np.abs(fd-dh(x,k)).max(),"left-flow FD err",np.abs(fdL-dh(x,k)).max(),"|dh|",np.abs(dh(x,k)).max())
# commutator [X_i,X_j] via flows
s=1e-4
for (i,j,k) in [(0,1,2),(1,2,0),(2,0,1)]:
    d=(h(qmul(qmul(x,qexp(s,i)),qexp(s,j)))-h(qmul(qmul(x,qexp(s,j)),qexp(s,i))))/s**2
    print("[X%d,X%d]h vs 2X%dh rel err"%(i,j,k), np.abs(d-2*dh(x,k)).max()/np.abs(dh(x,k)).max())
# quadrature monomials
from math import factorial
q,W=P.quadrature(50,13)
z1=q[:,0]+1j*q[:,1]; z2=q[:,2]+1j*q[:,3]
for a,c in [(0,0),(3,5),(12,12),(10,14),(0,24),(13,12)]:
    ex=factorial(a)*factorial(c)/factorial(a+c+1)
    print("mono |z1|^%d|z2|^%d"%(2*a,2*c),"err",abs((W*np.abs(z1)**(2*a)*np.abs(z2)**(2*c)).sum()-ex))
for m in [48,49,50]:
    print("z1^%d zbar2^... oscill"%m, abs((W*z1**m).sum()))
