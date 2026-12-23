"""Independent addendum verification using immutable archived inputs only."""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import math
import sys

import numpy as np
import scipy.linalg as la
import sympy as sp

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
ADD=STUDY/"spin-addendum-20261222"
X=sp.Symbol("x")


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(path): return json.loads(path.read_text(encoding="utf-8"))


def swap_matrix(n,edges,weight):
    states=[b for b in range(1<<n) if b.bit_count()==weight]
    lookup={b:i for i,b in enumerate(states)}
    h=np.zeros((len(states),len(states)),dtype=np.int64)
    for i,b in enumerate(states):
        for p,q,j in edges:
            target=b if ((b>>p)&1)==((b>>q)&1) else b^ (1<<p) ^ (1<<q)
            h[lookup[target],i]+=2*j
            h[i,i]-=j
    return h,states


def charpoly(a):
    return sp.Poly(sp.Matrix(a.tolist()).charpoly(X).as_expr(),X,domain=sp.ZZ)


def newton(p,degree=12):
    c=[int(x) for x in p.all_coeffs()]; d=len(c)-1
    moments=[d]
    for k in range(1,degree+1):
        moments.append(-sum(c[i]*moments[k-i] for i in range(1,min(k-1,d)+1))-(k*c[k] if k<=d else 0))
    return moments


def strict_below(p,T):
    # Real-rooted monic P. All roots strictly below T iff every coefficient
    # of P(T+x) is strictly positive, including the constant coefficient.
    q=p.to_field().shift(sp.Rational(T.numerator,T.denominator))
    return all(c>0 for c in q.all_coeffs())


def main():
    hashes={}
    for line in (ADD/"SHA256SUMS").read_text().splitlines():
        digest,name=line.split(maxsplit=1); name=name.strip()
        assert sha(ADD/name)==digest
        hashes[name]=digest
    orig=load(STUDY/"results.json")["rows"]
    spin={r["id"]:r for r in load(ADD/"spin-moments.json")["rows"]}
    frozen={r["id"]:r for r in load(ADD/"frozen-u-certificates.json")["rows"]}
    adaptive={r["id"]:r for r in load(ADD/"certified-incumbents.json")["rows"]}
    verdicts=0; spin_verified=0; nested_verified=0; bounds=0; max_span_error=0.; max_rayleigh_error=0.
    sums={r:{"rivals":0,"spin_states":0} for r in (1,2,4,6,8,10)}
    with np.load(STUDY/"statevectors-trotter.npz",allow_pickle=False) as archive:
        for c in orig:
            n=c["n"]; k=n//2; key=c["id"]; M=int(c["sectors"]["1"]["screen"]["shift"])
            p={}; H={}
            for m in range(k+1):
                H[m],st=swap_matrix(n,c["edges"],k+m)
                p[m]=charpoly(M*np.eye(len(st),dtype=np.int64)-H[m])
                assert newton(p[m])==list(map(int,spin[key]["Sz_sector_traces"][str(m)]))
                nested_verified+=1
            p[k+1]=sp.Poly(1,X,domain=sp.ZZ)
            irreps={s:p[s].exquo(p[s+1]) for s in range(k+1)}
            for s,q in irreps.items():
                assert newton(q)==list(map(int,spin[key]["spin_sector_moments"][str(s)]))
                spin_verified+=1
            U=F(c["incumbent"]); threshold=F(M)-U
            assert F(frozen[key]["U"])==U
            for e in frozen[key]["nested"]:
                yes=strict_below(p[e["Sz"]],threshold)
                assert yes==e["pd"]==bool(e["certificate"])
                verdicts+=1
            for e in frozen[key]["spin_sectors"]:
                yes=strict_below(irreps[e["S"]],threshold)
                assert yes==e["pd"]==bool(e["certificate"])
                verdicts+=1
            a=adaptive[key]; parity=1 if a["rival"]=="1" else -1
            rival=sp.Poly(1,X,domain=sp.ZZ)
            for s,q in irreps.items():
                if (-1)**(k+s)==parity: rival*=q
            half=[b for b in range(1<<n) if b.bit_count()==k]
            V=archive[f"{key}_{a['leader']}_{a['leader_seed']}"][half,:]
            for e in a["steps"]:
                real=[F(float.fromhex(x)) for x in e["vector_real_hex"]]
                imag=[F(float.fromhex(x)) for x in e["vector_imag_hex"]]
                den=sum(x*x for x in real+imag)
                assert den>0
                h=H[0]
                num=sum(F(int(h[i,j]))*(real[i]*real[j]+imag[i]*imag[j]) for i in range(len(h)) for j in range(len(h)) if h[i,j])
                rq=num/den; u=min(U,rq)
                assert rq==F(e["rayleigh_quotient"]) and u==F(e["U_r"])
                vec=np.array([complex(float(x),float(y)) for x,y in zip(real,imag)])
                qbasis,sing,_=la.svd(V[:,:e["r"]],full_matrices=False)
                qbasis=qbasis[:,sing>1e-12*sing[0]]
                err=float(la.norm(vec-qbasis@(qbasis.conj().T@vec))/la.norm(vec))
                max_span_error=max(max_span_error,err); assert err<1e-8
                err=abs(float(rq)-float(np.vdot(vec,h@vec).real/np.vdot(vec,vec).real))
                max_rayleigh_error=max(max_rayleigh_error,err); assert err<1e-9
                t=F(M)-u
                yes=strict_below(rival,t)
                # A certificate may abstain, but can never exclude an atom at or above T.
                assert not e["rival_excluded"] or yes
                for s in e["spins_excluded"]: assert strict_below(irreps[s],t)
                sums[e["r"]]["rivals"]+=int(e["rival_excluded"])
                sums[e["r"]]["spin_states"]+=sum(irreps[s].degree() for s in e["spins_excluded"])
                bounds+=1
    assert sums[6]=={"rivals":15,"spin_states":588}
    out=dict(source_commit="0cabdb02ae88584d8a3e198f629d44e4301bc3de",archive_hashes=hashes,
             checked_Sz_moments=nested_verified,checked_spin_moments=spin_verified,
             exact_frozen_decisions=verdicts,checked_adaptive_bounds=bounds,
             max_archived_span_error=max_span_error,max_float_rayleigh_difference=max_rayleigh_error,
             adaptive_tallies=sums,passed=True)
    dest=HERE/"previous-verification.json"
    if dest.exists(): raise FileExistsError(dest)
    dest.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in out.items() if k!="archive_hashes"},indent=2))


if __name__=="__main__": main()
