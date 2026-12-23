"""Read-only independent audit of the frozen panel results and statevectors.

Uses permutation-operator assembly, characteristic-polynomial Newton sums,
Sylvester's criterion and an independent Sturm variation count. No native
engine or quantum evolution is run here.
"""
from fractions import Fraction as F
import json
import random

import numpy as np
import scipy.linalg as la
import sympy as sp

from common import HERE,save,sha


def independent_matrix(n,edges,states):
    lookup={b:i for i,b in enumerate(states)}
    h=np.zeros((len(states),len(states)),dtype=np.int64)
    for col,b in enumerate(states):
        # H_ij = J (2 SWAP_ij - I), equivalent to the Pauli expression.
        bits=[(b>>k)&1 for k in range(n)]
        for i,j,w in edges:
            moved=bits.copy(); moved[i],moved[j]=bits[j],bits[i]
            target=sum(v<<k for k,v in enumerate(moved))
            h[lookup[target],col]+=2*w
            h[col,col]-=w
    return h


def power_sums(matrix,k):
    # Newton identities from the independently constructed integer charpoly.
    coeff=list(map(int,sp.Matrix(matrix.tolist()).charpoly().all_coeffs()))
    n=len(coeff)-1
    m=[n]
    for j in range(1,k+1):
        m.append(-sum(coeff[i]*m[j-i] for i in range(1,min(j-1,n)+1))
                 -(j*coeff[j] if j<=n else 0))
    return m


def variations(values):
    signs=[sp.sign(v) for v in values if v!=0]
    return sum(a!=b for a,b in zip(signs,signs[1:]))


def verify_exclusion(h,sector,u):
    denom=u.denominator
    d=sp.Matrix(h.tolist())*denom-sp.eye(len(h))*u.numerator
    minors=[int(d[:i,:i].det(method="domain-ge")) for i in range(1,len(h)+1)]
    assert min(minors)>0
    s=sector["screen"]; k=s["christoffel_first"]
    assert k is not None
    witness=s["christoffel"][str(k)]
    moments=list(map(int,s["m"])); size=k//2+1
    q=sp.Matrix(size,size,lambda i,j:moments[i+j]); inverse=q.inv()
    x=sp.Symbol("x"); t=sp.Rational(s["threshold"])
    z=sp.Matrix([(x+t)**i for i in range(size)])
    poly=sp.Poly((z.T*inverse*z)[0]-1,x,domain=sp.QQ)
    expected=sp.Poly(sum(sp.Rational(c)*(x+t)**i for i,c in enumerate(witness["coefficients"])),x,domain=sp.QQ)
    assert poly==expected and poly.eval(0)==sp.Rational(witness["at_threshold"])>0
    # Count strictly positive roots from signs of Sturm polynomials at 0,+inf.
    seq=[poly,poly.diff()]
    while not seq[-1].is_zero:
        remainder=-seq[-2].rem(seq[-1])
        if remainder.is_zero: break
        seq.append(remainder)
    v0=variations([p.eval(0) for p in seq]); vinf=variations([p.LC() for p in seq])
    assert v0-vinf==0
    return dict(k=k,sturm_variations_at_threshold=v0,sturm_variations_at_infinity=vinf,
                positive_principal_minors=len(minors),minimum_minor=str(min(minors)),
                f_at_threshold=witness["at_threshold"],threshold=s["threshold"])


def ritz_check(full,states,h):
    w=full[states,:]
    # Independent SVD-based Ritz calculation on the observed state columns.
    basis,sigma,_=la.svd(w,full_matrices=False)
    q=basis[:,sigma**2>1e-10*sigma[0]**2]
    a=q.conj().T@h@q
    return float(la.eigvalsh(a)[0]),q.shape[1]


def run():
    original=json.loads((HERE/"panel.json").read_text())
    result=json.loads((HERE/"results.json").read_text())
    assert result["panel_sha256"]==sha(HERE/"panel.json")
    rng=random.Random(20261222)
    for case in original:
        n=case["n"]; edges=sorted({tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)})
        assert case["edges"]==[[i,j,rng.choice([-3,-2,-1,1,2,3])] for i,j in edges]
    checks=0; max_ritz_err=0.; max_floor_err=0.; exclusions=[]
    arms=("all","gershgorin","power","full")
    totals={name:dict(jobs=0,correct=0) for name in arms}
    with np.load(HERE/"statevectors-trotter.npz",allow_pickle=False) as trotter, np.load(HERE/"statevectors-exact.npz",allow_pickle=False) as exact:
        for r,case in zip(result["rows"],original,strict=True):
            assert r["id"]==case["id"] and r["edges"]==case["edges"]
            n=case["n"]; states=r["states"]; reps=r["representatives"]; mask=(1<<n)-1
            assert states==[b for b in range(1<<n) if b.bit_count()==n//2]
            h=independent_matrix(n,r["edges"],states)
            lookup={b:i for i,b in enumerate(states)}
            ri=[lookup[b] for b in reps]; ci=[lookup[mask^b] for b in reps]
            u=F(r["incumbent"])
            for p in (1,-1):
                sector=r["sectors"][str(p)]
                h_s=h[np.ix_(ri,ri)]+p*h[np.ix_(ri,ci)]
                shift=sector["screen"]["shift"]
                assert shift==3*sum(abs(j) for _,_,j in r["edges"])
                m=power_sums(shift*np.eye(len(h_s),dtype=np.int64)-h_s,12)
                assert m==list(map(int,sector["screen"]["m"]))
                checks+=1
                max_floor_err=max(max_floor_err,abs(float(la.eigvalsh(h_s)[0])-sector["floor"]))
                if sector["screen"]["christoffel_first"] is not None:
                    exclusions.append(dict(id=r["id"],parity=p,floor=sector["floor"],incumbent=str(u),
                                           **verify_exclusion(h_s,sector,u)))
                for name,seed in sector["seeds"].items():
                    key=f"{r['id']}_{'plus' if p==1 else 'minus'}_{name}"
                    for field,archive in (("trotter",trotter),("exact_evolution",exact)):
                        full=archive[key]
                        assert full.shape==(1<<n,10)
                        assert np.allclose(la.norm(full,axis=0),1,atol=1e-10,rtol=0)
                        assert la.norm(full-p*full[np.arange(1<<n)^mask,:])<1e-10
                        v,rank=ritz_check(full,states,h)
                        recorded=seed[field][-1]
                        max_ritz_err=max(max_ritz_err,abs(v-recorded["energy"]))
                        assert rank==recorded["rank"] and abs(v-recorded["energy"])<1e-6
            for arm in arms:
                policy=r["policies"][arm]
                selected=[p for p,s in r["sectors"].items() if not (
                    (arm!="all" and s["screen"]["gershgorin_excluded"]) or
                    (arm in ("power","full") and s["screen"]["power_first"] is not None) or
                    (arm=="full" and s["screen"]["christoffel_first"] is not None))]
                assert policy["active"]==list(map(int,selected))
                best=min(r["sectors"][p]["seeds"][r["sectors"][p]["chosen"]]["trotter"][-1]["energy"] for p in selected)
                err=abs(best-r["ground"])
                assert abs(err-policy["abs_error"])<1e-12
                totals[arm]["jobs"]+=len(selected)
                totals[arm]["correct"]+=err<=.05
    for arm in arms:
        assert totals[arm]["jobs"]==result["summary"]["policies"][arm]["jobs"]
        assert totals[arm]["correct"]==result["summary"]["policies"][arm]["correct_to_tolerance"]
    assert max_floor_err<1e-9
    return dict(verified_blocks=checks,verified_statevector_sets=24*2*3*2,
                max_ritz_error=max_ritz_err,max_floor_error=max_floor_err,
                exclusions=exclusions,policy_totals=totals,pass_gate=True)


if __name__=="__main__":
    out=run();save("independent-audit.json",out)
    print(json.dumps(out,indent=2))
