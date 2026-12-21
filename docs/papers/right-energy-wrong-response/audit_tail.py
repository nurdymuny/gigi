"""Post-hoc checks of the analytic tail proof; no registered output is changed."""
import itertools
import json
from pathlib import Path
import numpy as np
import scipy.linalg as la
import sympy as sp
from audit_response import assemble, cross

root=Path(__file__).resolve().parent


def gradient(t,x,y):
    s=sp.sqrt(t)
    a=x-2/s
    b=y*y-2*s*x
    return [2*y*y*a-2*s*b,y*a*a+y*b,y*a*a+y*b]


def exact_gradient_check():
    s,x,y=sp.symbols("s x y",positive=True)
    x=sp.Symbol("x",real=True)
    w=sp.symbols("w:9",real=True)
    v=[sp.Matrix(w[3*i:3*i+3]) for i in range(3)]
    F=[v[0].cross(v[1])-2/s*v[2], v[1].cross(v[2])-2*s*v[0],
       v[2].cross(v[0])-2/s*v[1]]
    E=sum(f.dot(f) for f in F)/2
    sub=dict(zip(w,(x,0,0,0,y,0,0,0,y)))
    coeff=[sp.simplify(sp.diff(E,z).subs(sub)) for z in w]
    expected=gradient(s*s,x,y)
    assert all(sp.simplify(coeff[i]-(expected[i//3] if i%4==0 else 0))==0 for i in range(9))
    return [str(v) for v in coeff]


def run():
    grad=exact_gradient_check()
    records=[]
    ledger=json.loads((root/"numeric.json").read_text())
    for t,x,y,j in itertools.product((4,9),(-3,-2,-1.5),(.5,1.5,3),(0,2,4,8,12)):
        H,G=assemble(t,x,y,j)
        b=np.array([float(v) for v in gradient(t,x,y)])
        eye=np.eye(j+1)
        rhs=np.vstack([np.kron(cross(v*np.eye(3)[:,i]),eye) for i,v in enumerate(b)])
        err=float(la.norm(H@G-rhs)/max(1,la.norm(rhs)))
        sigma=float(la.svdvals(G)[-1])
        k=f"t={t},x={sp.Rational(x)},y={sp.Rational(y)},j={j}"
        numerical=ledger[k]
        # C norm in original receipt is Frobenius, not the operator norm used in the proof.
        Q,R=la.qr(G,mode="full")
        d=G.shape[1]
        cn=float(la.norm(Q[:,d:].conj().T@H@Q[:,:d],2))
        assert cn<=la.norm(b)/sigma+1e-10
        for w in numerical["weights"][1:]:
            a=float(w["alpha"])
            upper=float(la.norm(b)**2/(sigma**2*(1+(a-1)*sigma**2)))
            assert w["rho"]<=upper+1e-10
        assert err<1e-10 and sigma>1/69 and la.norm(b)<350
        records.append(dict(case=k,ward_relative_residual=err,sigma_min=sigma,
                            gradient_norm=float(la.norm(b)),coupling_operator_norm=cn))
    receipt=dict(symbolic_gradient=grad,checked_case_count=len(records),
                 ward_max_relative_residual=max(r["ward_relative_residual"] for r in records),
                 min_sigma=min(r["sigma_min"] for r in records),
                 max_gradient_norm=max(r["gradient_norm"] for r in records),cases=records)
    (root/"tail-audit.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in receipt.items() if k!="cases"},indent=2))


if __name__=="__main__":
    run()
