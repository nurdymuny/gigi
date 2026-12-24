"""Independent checks: diagonal flow, sharpness of 13/768, Rayleigh algebra of the support certificate."""
import itertools, sympy as sp, numpy as np
x,y,z,t=sp.symbols('x y z t',real=True); s=(x,y,z)
E=0
for a in itertools.product((-1,1),repeat=3):
    if len(set(a))==1: continue
    E+=sp.Mul(*[(1-ai*si)/2 for ai,si in zip(a,s)])**2
flow=sp.simplify(-sp.diff(E,x).subs({x:t,y:t,z:t}))
print("diagonal flow -dE/dx =",sp.factor(flow)," claim t(1-t^2)(3t^2+1)/16:",sp.simplify(flow-t*(1-t**2)*(3*t**2+1)/16)==0)
# sharpness of the D-coefficient: min over the cube of (K-k(t))/D
f=sp.lambdify(s,[sp.diff(E,x,y),sp.diff(E,x,z),sp.diff(E,y,z)],'numpy')
rng=np.random.default_rng(1); P=rng.uniform(-1,1,(2_000_000,3))
H=np.array(f(P[:,0],P[:,1],P[:,2])); K=np.abs(H).sum(0)/3
tt=P.mean(1); D=((P-tt[:,None])**2).sum(1); k=(1-tt**2)*(1+3*tt**2)/8
m=D>1e-3; r=(K-k)[m]/D[m]; i=np.argmin(r)
print("min (K-k)/D over 2e6 random cube points: %.5f at %s ; note constant 13/768=%.5f"%(r[i],np.round(P[m][i],3),13/768))
print("min K-k over cube sample (must be >=0): %.3e"%(K-k).min())
# support certificate algebra: d'z - z'Bz = p(1-2p)D + (P(d-2pS1))'y - y'Sy  with z=p1+y, y perp 1
rng=np.random.default_rng(2); N=12
B=rng.integers(0,3,(N,N)).astype(float); np.fill_diagonal(B,0); d=B.sum(1)/2  # rows: two other vars per support
S=(B+B.T)/2; Dsum=d.sum(); zz=np.zeros(N); zz[rng.choice(N,5,replace=False)]=1
p=zz.sum()/N; yv=zz-p; Pm=np.eye(N)-np.ones((N,N))/N
lhs=d@zz-zz@B@zz; rhs=p*(1-2*p)*Dsum+(Pm@(d-2*p*S@np.ones(N)))@yv-yv@S@yv
print("Rayleigh decomposition identity: lhs=%.6f rhs=%.6f ||y||^2=%.4f q(1-p)=%.4f"%(lhs,rhs,yv@yv,zz.sum()*(1-p)))
