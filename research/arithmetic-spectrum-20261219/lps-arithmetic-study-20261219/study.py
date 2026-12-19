"""Private LPS baseline and matched conjugate-pair study."""
import os
# Keep the eigensolver check separate and avoid machine-wide oversubscription.
for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "4"

import hashlib
import itertools
import json
import math
import statistics
import subprocess
import sys
import time
from collections import deque
from pathlib import Path

import flint
import numpy as np
from flint import fmpz_poly, fmpz_mat
from scipy.linalg import eigvalsh
from sympy import prevprime

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT / "engine"
ART = ROOT / "receipts"
ART.mkdir(exist_ok=True)
PIN = "d3468783468fab600f2e524a6681eea941d2d673e3e3ca5d3672465342a4b824"
assert hashlib.sha256((ENGINE / "src/walks.rs").read_bytes()).hexdigest() == PIN
EXE = ENGINE / "target/release/arithmetic-walk-replay.exe"
LENGTH = 1024
I = (1, 0, 0, 1)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(m, q):
    a = tuple(x % q for x in m)
    t = pow(next(x for x in a if x), -1, q)
    return tuple(x*t % q for x in a)


def det(m, q):
    a, b, c, d = m
    return (a*d-b*c) % q


def multiply(A, B, q):
    a, b, c, d = A
    e, f, g, h = B
    return normalize((a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h), q)


def invert(A, q):
    a, b, c, d = A
    return normalize((d, -b, -c, a), q)


def conj(h, s, q):
    return multiply(multiply(h, s, q), invert(h, q), q)


def leg(a, q):
    x = pow(a % q, (q-1)//2, q)
    return -1 if x == q-1 else x


def group(p, q):
    branch = leg(p, q)
    assert branch in (-1, 1)
    # Each projective class appears once, with first nonzero entry 1.
    vertices = []
    for v in itertools.product(range(q), repeat=4):
        if next((a for a in v if a), 0) != 1 or not det(v, q):
            continue
        if branch == -1 or leg(det(v, q), q) == 1:
            vertices.append(v)
    assert len(vertices) == q*(q*q-1)//(2 if branch == 1 else 1)
    assert vertices == sorted(set(vertices)) and I in vertices
    return vertices


def lps(p, q):
    r = math.isqrt(p)
    ip = next(i for i in range(q) if (i*i+1) % q == 0)
    quaternions = [
        (a, b, c, d)
        for a in range(1, r+1, 2)
        for b, c, d in itertools.product(range(-2*(r//2), 2*(r//2)+1, 2), repeat=3)
        if a*a+b*b+c*c+d*d == p
    ]
    assert len(quaternions) == p+1
    unnormalized = [(a+ip*b, c+ip*d, -c+ip*d, a-ip*b) for a,b,c,d in quaternions]
    assert all(det(v,q) == p % q for v in unnormalized)
    S = sorted(normalize(v,q) for v in unnormalized)
    assert len(set(S)) == p+1
    assert all(invert(s,q) in S and s != I for s in S)
    return quaternions, S


def levels(S, q):
    parity = {I:0}
    pending = deque([I])
    bip = True
    while pending:
        g = pending.popleft()
        for s in S:
            h = multiply(s,g,q)
            if h not in parity:
                parity[h] = 1-parity[g]
                pending.append(h)
            elif parity[h] == parity[g]:
                bip = False
    return parity, bip


def action(g,x,q):
    a,b,c,d = g
    if x == q:
        num, den = a,c
    else:
        num,den = a*x+b,c*x+d
    return num * pow(den % q,-1,q) % q if den % q else q


def fixed(g,q):
    return {x for x in range(q+1) if action(g,x,q)==x}


def graph(p,q,V,S,name):
    d = len(S)
    assert d == p+1 and len(set(S))==d and I not in S
    assert all(invert(s,q) in S for s in S)
    assert all(leg(det(s,q),q)==leg(p,q) for s in S)
    index = {g:i for i,g in enumerate(V)}
    root = index[I]
    parity,bip = levels(S,q)
    assert set(parity)==set(V)
    assert bip == (leg(p,q)==-1)
    if bip:
        assert all(parity[g] == (leg(det(g,q),q)==-1) for g in V)
    nbrs = [[index[multiply(s,g,q)] for s in S] for g in V]
    assert all(len(set(row))==d and i not in row for i,row in enumerate(nbrs))
    assert all(i in nbrs[j] for i,row in enumerate(nbrs) for j in row)
    edges = sorted((i,j) for i,row in enumerate(nbrs) for j in row if i<j)
    assert len(edges)*2 == len(V)*d
    path = ART / (name+".graph")
    path.write_text(f"{len(V)} {d} {root} {LENGTH}\n"+
                    "".join(f"{i} {j}\n" for i,j in edges),encoding="ascii")
    # Independent construction of all right multiplication transitions.
    # For every h, right multiplication is a graph automorphism because
    # s(gh)=(sg)h; rational matrix multiplication is exact mod q.
    right = [[index[multiply(g,s,q)] for s in S] for g in V]
    assert all(len(set(row))==d and i not in row for i,row in enumerate(right))
    # Check inversion sends left adjacency to right adjacency.
    iv = [index[invert(g,q)] for g in V]
    assert all({iv[j] for j in row} == set(right[iv[i]]) for i,row in enumerate(nbrs))
    return path,root,nbrs,right,bip


def independent_counts(transitions,root,d):
    # Pull rather than push, and use Python integers, not the Rust graph.
    x=[0]*len(transitions);x[root]=1
    result=[1]
    for ell in range(1,LENGTH+1):
        x=[sum(x[j] for j in row) for row in transitions]
        assert sum(x)==d**ell
        result.append(x[root])
    return result


def bm(values,p):
    # C(z)=1+c1*z+...+cL*z^L, recurrence including a possible
    # trailing zero cL (zero eigenvalue). Never trim that coefficient.
    C,B=[1],[1]
    L,m,b=0,1,1
    for n in range(len(values)):
        discrepancy=(values[n]+sum(C[i]*values[n-i] for i in range(1,L+1)))%p
        if discrepancy==0:
            m+=1
            continue
        T=C[:]
        coef=discrepancy*pow(b,-1,p)%p
        if len(C)<len(B)+m:
            C += [0]*(len(B)+m-len(C))
        for j,v in enumerate(B):
            C[j+m]=(C[j+m]-coef*v)%p
        if 2*L<=n:
            L=n+1-L;B=T;b=discrepancy;m=1
        else:
            m+=1
        if len(C)<L+1:
            C += [0]*(L+1-len(C))
    assert len(C)>=L+1 and all(v==0 for v in C[L+1:])
    return C[:L+1]


def polynomial(s,d):
    # Candidate recurrence over several primes, then CRT. The a priori
    # coefficient bound uses roots in [0,d^2], independent of spectral fits.
    modulus=1; coeff=[]; r=-1
    p=2**61-1; used=[]
    while True:
        c=bm([v%p for v in s],p)
        r1=len(c)-1
        assert r1<=256 and r1>0
        if r1>r:
            r=r1;modulus=1;coeff=[0]*(r+1);used=[]
        if r1==r:
            im=pow(modulus,-1,p)
            coeff=[a+modulus*((b-a)*im%p) for a,b in zip(coeff,c)]
            modulus*=p;used.append(p)
            if modulus>2*(1+d*d)**r:
                break
        p=int(prevprime(p))
        assert len(used)<80
    desc=[a if 2*a<=modulus else a-modulus for a in coeff]
    assert desc[0]==1
    asc=desc[::-1]
    assert len(asc)==r+1 and 2*r<len(s)
    # A recurrence only proposes the polynomial; this sum of squares
    # establishes the exact annihilator on the real nontrivial spectrum.
    residuals=[sum(c*s[j+i] for i,c in enumerate(asc)) for j in range(len(s)-r)]
    assert all(v==0 for v in residuals)
    square_trace=sum(c*residuals[i] for i,c in enumerate(asc))
    # Evaluate via another integer polynomial multiplication.
    P=fmpz_poly(asc)
    p2=P*P
    direct=sum(int(c)*s[j] for j,c in enumerate(p2))
    assert direct==square_trace==0 and P.gcd(P.derivative())==fmpz_poly([1])
    return P,used


def variation(a):
    sig=[1 if x>0 else -1 for x in a if x]
    return sum(i!=j for i,j in zip(sig,sig[1:]))


def signs(f, threshold):
    Q=f(fmpz_poly([threshold,1]))
    a=list(Q)
    zero=next(j for j,v in enumerate(a) if v)
    pos=variation(a);neg=variation([v*((-1)**i) for i,v in enumerate(a)])
    assert pos+neg+zero==f.degree()
    return pos,neg,zero


def factors_and_counts(P,s,d):
    r=P.degree()
    # Polynomial part of P(x) sum_j s_j / x^(j+1).
    N=fmpz_poly([sum(int(P[i])*s[i-k-1] for i in range(k+1,r+1))
                 for k in range(r)])
    lead,factors=P.factor()
    assert lead==1
    derivative=P.derivative()
    certificate=[]; weighted=[0,0,0]; mulpoly=fmpz_poly([1]); recomposed=fmpz_poly([0])
    for f,powf in factors:
        assert powf==1 and f[f.degree()]==1
        A=N%f; B=derivative%f
        j=next(j for j,v in enumerate(B) if v)
        m0,rem=divmod(int(A[j]),int(B[j]))
        assert rem==0 and m0>0 and A==m0*B
        mulpoly*=f
        recomposed+=m0*(P//f)*f.derivative()
        count=signs(f,4*(d-1))
        weighted=[a+m0*b for a,b in zip(weighted,count)]
        certificate.append({"coefficients":[int(v) for v in f],
                            "multiplicity":m0,"counts":list(count)})
    assert mulpoly==P and recomposed==N and sum(weighted)==s[0]
    # Independently re-expand N/P at infinity and compare all moments.
    m=[]
    for j in range(len(s)):
        val=int(N[r-1-j]) if j<r else 0
        val-=sum(int(P[r-i])*m[j-i] for i in range(1,min(j,r)+1))
        m.append(val)
    assert m==s
    certificate.sort(key=lambda item:item["coefficients"])
    return certificate,weighted,N


def line_certificate(q,S,d,V,nbrs,regular_factors):
    # Exact integer quotient of the left Cayley action along g -> g*infty.
    B=[[0]*(q+1) for _ in range(q+1)]
    for x in range(q+1):
        for s in S:
            B[x][action(s,x,q)]+=1
    assert all(sum(row)==d for row in B)
    assert all(B[i][j]==B[j][i] for i in range(q+1) for j in range(q+1))
    labels=[action(g,q,q) for g in V]
    assert set(labels)==set(range(q+1))
    for i,row in enumerate(nbrs):
        totals=[0]*(q+1)
        for j in row: totals[labels[j]]+=1
        assert totals==B[labels[i]]
    # Transitive action with a loop (or odd circuit in the PSL baseline)
    # need not be bipartite. Check explicitly and remove only +d.
    parity={0:0}; fifo=deque([0]); bip=True
    while fifo:
        x=fifo.popleft()
        for y,k in enumerate(B[x]):
            if not k: continue
            if y not in parity: parity[y]=1-parity[x];fifo.append(y)
            elif parity[y]==parity[x]: bip=False
    assert len(parity)==q+1 and not bip
    mat=fmpz_mat(B)
    full=(mat*mat).charpoly()
    P,R=divmod(full,fmpz_poly([-d*d,1]))
    assert not R and P.degree()==q
    lead,factors=P.factor(); assert lead==1
    reg={tuple(f["coefficients"]):f["multiplicity"] for f in regular_factors}
    counts=[0,0,0]
    for f,m in factors:
        assert reg.get(tuple(int(v) for v in f),0)>=m
        counts=[a+m*b for a,b in zip(counts,signs(f,4*(d-1)))]
    assert sum(counts)==q
    return {"matrix":B,"nonconstant_squared_polynomial":[int(v) for v in P],"counts":counts}


def certify(p,q,V,S,name):
    started=time.perf_counter()
    d=len(S);n=len(V)
    edgepath,root,nbrs,right,bip=graph(p,q,V,S,name)
    if name=="lps-5-13":
        mutation=subprocess.check_output([str(EXE),str(edgepath),"mutation"],text=True).split()
        assert list(map(int,mutation))==[d,d-1]
        write_json(ART/"mutation.json",{"length":2,"full":d,"removed_edge":d-1})
    run=subprocess.check_output([str(EXE),str(edgepath)],text=True)
    counts=list(map(int,run.splitlines()))
    assert len(counts)==LENGTH+1 and counts[0]==1 and counts[1]==0 and counts[2]==d
    walkfile=ART/(name+"-walks.txt")
    walkfile.write_text(run,encoding="ascii")
    assert counts==independent_counts(right,root,d)
    t=1+int(bip)
    moments=[n*counts[2*j]-t*d**(2*j) for j in range(LENGTH//2+1)]
    assert moments[0]==n-t and all(s>=0 for s in moments)
    P,primes=polynomial(moments,d)
    cert,score,N=factors_and_counts(P,moments,d)
    line=line_certificate(q,S,d,V,nbrs,cert)
    print(name,"exact:",score,"distinct",P.degree(),"line",line["counts"],flush=True)
    # Independent dense symmetric solver. Only after exact score is produced.
    matrix=np.zeros((n,n),dtype=np.float64)
    for i,row in enumerate(nbrs): matrix[i,row]=1
    assert np.array_equal(matrix,matrix.T)
    ev=eigvalsh(matrix,overwrite_a=True,check_finite=True)
    assert abs(ev[-1]-d)<1e-8
    if bip: assert abs(ev[0]+d)<1e-8
    values=ev[1:-1] if bip else ev[:-1]
    magnitude=np.abs(values);T=2*math.sqrt(d-1)
    fpos=int(np.count_nonzero(magnitude>T+1e-8));fneg=int(np.count_nonzero(magnitude<T-1e-8))
    famb=len(values)-fpos-fneg
    assert fpos<=score[0]<=fpos+famb and fneg<=score[1]<=fneg+famb and score[2]<=famb
    response={"name":name,"p":p,"q":q,"vertices":n,"degree":d,"generators":S,
              "bipartite":bip,"trivial":t,"counts":score,"distinct_squared":P.degree(),
              "polynomial":[int(v) for v in P],"numerator":[int(v) for v in N],
              "crt_primes":primes,"factors":cert,"projective_line":line,
              "float_counts":[fpos,fneg,famb],"float_max_nontrivial_magnitude":float(magnitude.max()),
              "walk_sha256":sha(walkfile),"graph_sha256":sha(edgepath),
              "walk_values_verified":len(counts),"seconds":time.perf_counter()-started}
    write_json(ART/(name+".json"),response)
    print(name,"float max",response["float_max_nontrivial_magnitude"],"sec",round(response["seconds"],2),flush=True)
    return response


def perturbations(p,q,V,S):
    pairs=sorted(set(tuple(sorted((s,invert(s,q)))) for s in S))
    assert len(pairs)==3 and all(len(set(pair))==2 for pair in pairs)
    removed=pairs[0];retained=sorted(set(S)-set(removed))
    fixed_retained=set().union(*(fixed(s,q) for s in retained))
    candidates={}
    for h in V:
        pair=tuple(sorted(conj(h,s,q) for s in removed))
        candidates.setdefault(pair,h)
    strata={"H":[],"L":[]};excluded={"original":0,"overlap":0,"invalid":0,"disconnected":0}
    for pair,h in sorted(candidates.items()):
        if pair==removed: excluded["original"]+=1;continue
        if set(pair)&set(retained): excluded["overlap"]+=1;continue
        if len(set(pair))!=2 or I in pair: excluded["invalid"]+=1;continue
        Snew=sorted(retained+list(pair))
        parity,bip=levels(Snew,q)
        if len(parity)!=len(V): excluded["disconnected"]+=1;continue
        assert bip
        overlap=sorted(fixed(pair[0],q)&fixed_retained)
        label="H" if overlap else "L"
        strata[label].append({"pair":pair,"conjugator":h,"overlap":overlap,"generators":Snew})
    a=[]
    for label,items in strata.items():
        n=len(items)
        if n:
            for i in sorted(set(j*(n-1)//3 for j in range(4))):
                a.append({"name":label+"-"+str(i),"stratum":label,"idx":i,**items[i]})
    # Entire conjugation as an exactly isomorphic control.
    h=next(h for h in V if sorted(conj(h,s,q) for s in S)!=S)
    conjS=sorted(conj(h,s,q) for s in S)
    assert all({conj(h,multiply(s,g,q),q) for s in S}
               == {multiply(t,conj(h,g,q),q) for t in conjS} for g in V)
    spec={"removed":removed,"retained":retained,"fixed_retained":sorted(fixed_retained),
          "total_pairs":len(candidates),"excluded":excluded,
          "all_eligible":strata,"selected":a,"conjugation":{"h":h,"generators":conjS}}
    write_json(ART/"perturbations-pinned.json",spec)
    return a,conjS


def main():
    assert len(sys.argv)==2 and sys.argv[1] in ("baseline","perturb")
    if sys.argv[1]=="baseline":
        summary=[]
        for p,q in ((5,13),(13,17)):
            V=group(p,q);a,S=lps(p,q)
            info=certify(p,q,V,S,f"lps-{p}-{q}")
            assert info["counts"][0]==0
            info["quaternions"]=a
            summary.append(info)
        write_json(ART/"baseline-passed.json",summary)
        print("B0 PASS: both LPS branches verified; no perturbations run.",flush=True)
    else:
        baseline=json.loads((ART/"baseline-passed.json").read_text())
        assert len(baseline)==2 and all(b["counts"][0]==0 for b in baseline)
        p,q=5,13;V=group(p,q);_,S=lps(p,q)
        selected,conjS=perturbations(p,q,V,S)
        # Full isomorphic control is a gate before the relative changes.
        control=certify(p,q,V,conjS,"whole-conjugation")
        b=baseline[0]
        assert control["polynomial"]==b["polynomial"] and control["factors"]==b["factors"]
        assert (ART/"whole-conjugation-walks.txt").read_bytes()==(ART/"lps-5-13-walks.txt").read_bytes()
        outcomes=[]
        for item in selected:
            info=certify(p,q,V,item["generators"],item["name"])
            outcomes.append({"selection":item,"certificate":info})
        groups={label:[r["certificate"]["counts"][0] for r in outcomes if r["selection"]["stratum"]==label]
                for label in ("H","L")}
        pred1=any(k>0 for g in groups.values() for k in g)
        pred2=bool(groups["H"] and groups["L"] and statistics.median(groups["H"])>statistics.median(groups["L"]))
        result={"control":control,"outcomes":outcomes,"group_violation_counts":groups,"P1":pred1,"P2":pred2}
        write_json(ART/"perturbation-results.json",result)
        print("C0 PASS; P1",pred1,"P2",pred2,groups,flush=True)


if __name__=="__main__":
    main()
