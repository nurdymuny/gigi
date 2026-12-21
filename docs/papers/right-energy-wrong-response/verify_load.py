"""Independent Fraction solves of the declared rational adjoint load.

Use the exact H,G construction but solve the constrained problem by an
ambient saddle system, not the slice basis or Schur tolerance formula.
"""
import json
from fractions import Fraction as F
from pathlib import Path
import sympy as sp
from audit_response import assemble
from verify_receipts import add,mul,scale,eye,solve,T

root=Path(__file__).resolve().parent
receipt=json.loads((root/"independent-audit.json").read_text())
w=receipt["exact_sampled_maximum_case"]
H,G=assemble(sp.Integer(9),-sp.Rational(3,2),sp.Rational(1,2),2,True)
H,G=[[[F(str(v)) for v in row] for row in M.tolist()] for M in (H,G)]
f=[[F(v)] for v in w["physical_load"]]
n,d=len(H),len(G[0])
R=add(H,scale(-F(w["shift"]),eye(n)))
assert mul(T(G),f)==[[F(0)]]*d
saddle=[h+g for h,g in zip(R,G)]+[g+[F(0)]*d for g in T(G)]
rhs=f+[[F(0)]]*d
z=solve(saddle,rhs)
assert mul(saddle,z)==rhs
u=z[:n]
A=add(R,mul(G,T(G)))
v=solve(A,f)
assert mul(A,v)==f
assert mul(T(G),u)==[[F(0)]]*d
a,b=mul(T(f),u)[0][0],mul(T(f),v)[0][0]
norm=mul(T(f),f)[0][0]
assert (a,b,norm)==tuple(F(w[k]) for k in ("work_slice","work_penalty","load_norm_squared"))
lo,hi=map(F,w["exact_max_relative_excess"])
assert lo<b/a-1<hi
out=dict(ambient_dimension=n,gauge_dimension=d,method="Fraction saddle solve and full shifted solve",
    slice_work=str(a),penalty_work=str(b),norm_squared=str(norm),excess=str(b/a-1),
    normalized_slice_work=float(a/norm),normalized_penalty_work=float(b/norm),
    constrained_residual_exact_zero=True,penalty_residual_exact_zero=True)
(root/"load-replay.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf8")
print(json.dumps(out,indent=2))
