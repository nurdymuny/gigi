"""Independent symbolic check of the six-clause triple (no package code imported)."""
import itertools, sympy as sp
x,y,z,c=sp.symbols('x y z c',real=True)
s=(x,y,z)
# six clauses on (x,y,z) whose sign patterns contain both signs; literal sign a: u=(1-a s)/2
E=0
for a in itertools.product((-1,1),repeat=3):
    if len(set(a))==1: continue
    p=sp.Mul(*[(1-ai*si)/2 for ai,si in zip(a,s)]); E+=p**2
E=sp.expand(E)
claimed=sp.Rational(3,32)*(1+x**2)*(1+y**2)*(1+z**2)-sp.Rational(1,8)*(x*y+x*z+y*z+x*y*z*(x+y+z))
print("E expansion matches:",sp.simplify(E-sp.expand(claimed))==0)
Hxy=sp.diff(E,x,y); print("-8 Hxy claim:",sp.simplify(-8*Hxy-((1+z**2)*(1-3*x*y)+2*z*(x+y)))==0)
A=sp.expand(-8*(sp.diff(E,x,y)+sp.diff(E,x,z)+sp.diff(E,y,z)))
print("A first line:",sp.simplify(A-(3+x**2+y**2+z**2+x*y+x*z+y*z-3*x*y*z*(x+y+z)))==0)
t=(x+y+z)/3; d=[x-t,y-t,z-t]; D=sum(di**2 for di in d); P=d[0]*d[1]*d[2]
print("A second line:",sp.simplify(A-(3*(1-t**2)*(1+3*t**2)+(1+9*t**2)/2*D-9*t*P))==0)
q=sp.symbols('q')
print("quadratic identity:",sp.simplify((1+9*q**2)/2-3*q*(1-q)/2-(sp.Rational(13,32)+3*(8*q-1)**2/32))==0)
k=(1-q**2)*(1+3*q**2)/8
print("integral 3*int k =",sp.integrate(3*k,(q,-1,1)),"; k max =",sp.maximum(k,q,sp.Interval(-1,1)),
      "; k-(1/6-(3q^2-1)^2/24) =",sp.simplify(k-(sp.Rational(1,6)-(3*q**2-1)**2/24)))
# diagonal: each mixed derivative equals -k(t)
diag={x:q,y:q,z:q}; print("diagonal Hxy=-k:",sp.simplify(Hxy.subs(diag)+k)==0)
# corners: Hessian I/2 and zero gradient
for corner in ((-1,-1,-1),(1,1,1)):
    sub=dict(zip(s,corner)); Hm=sp.hessian(E,s).subs(sub); g=[sp.diff(E,v).subs(sub) for v in s]
    print("corner",corner,"H=",list(Hm),"grad=",g)
# sharpened rounding constants
f=3*c*(1-c)**4/8; cs=sp.solve(sp.diff(f,c),c); print("integral constant f(c)=3c(1-c)^4/8: critical",cs,
      "f(1/5)=",f.subs(c,sp.Rational(1,5)),"vs 3/256 =",sp.Rational(3,256),"ratio",sp.nsimplify(f.subs(c,sp.Rational(1,5))/sp.Rational(3,256)))
print("peak constant 3((1-c)/2)^4 at c->0:",sp.limit(3*((1-c)/2)**4,c,0),"vs 3/256")
