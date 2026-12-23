"""Read-only independent receipt audit; no new panel or outcomes."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from functools import lru_cache
import json
import math
import random
import sys

import numpy as np
import scipy.linalg as la
import sympy as sp

from verify_previous import swap_matrix, charpoly, newton, strict_below, sha

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import screens as SC

RUNGS=(2,4,6,8,10)


def load(name): return json.loads((HERE/name).read_text())


def apply_int(mat,v):
    return [sum(int(mat[i,j])*v[j] for j in np.flatnonzero(mat[i])) for i in range(len(mat))]


def energy(h,r,i):
    d=sum(x*x for x in r+i)
    if d==0: return None
    return sum(a*b for a,b in zip(r,apply_int(h,r)))/d+sum(a*b for a,b in zip(i,apply_int(h,i)))/d


def project(c,n,key,rev,v):
    if key[0]=="p":
        return [a+int(key[1:])*v[j] for a,j in zip(v,rev)]
    s=int(key[1:])
    for j in range(n//2+1):
        if j!=s:
            v=[a-j*(j+1)*b for a,b in zip(apply_int(c,v),v)]
    assert apply_int(c,v)==[s*(s+1)*x for x in v]
    return v


def seed(row,key,h,c,states,rev):
    n=row["n"]; data=row["seed_data"][key]; chosen=data["chosen"]
    by_state={}
    if key[0]=="p":
        meta=data["meta"][chosen]
        if chosen=="CAT":
            b=meta["representative"]
            by_state[b]=1; by_state[((1<<n)-1)^b]=int(key[1:])
        else:
            for choices in product((0,1),repeat=len(meta["pairs"])):
                b=sum(1<<pair[x] for pair,x in zip(meta["pairs"],choices))
                by_state[b]=math.prod(s if x else 1 for x,s in zip(choices,meta["signs"]))
    elif chosen=="PROJECTED_CAT":
        v=[F(int(i==int(np.argmin(np.diag(h))))) for i in range(len(h))]
        by_state=dict(zip(states,project(c,n,key,rev,v)))
    else:
        pairs=data["fixed" if chosen=="FIXED" else "match"]
        remaining=sorted(set(range(n))-{x for pair in pairs for x in pair})
        for choices in product((0,1),repeat=len(pairs)):
            b=sum(1<<pair[x] for pair,x in zip(pairs,choices))
            for subset in combinations(remaining,len(remaining)//2):
                by_state[b|sum(1<<x for x in subset)]=(-1)**sum(choices)
    v=[F(by_state.get(b,0)) for b in states]
    assert sum(x!=0 for x in v)==data["support"]
    assert energy(h,v,[F(0)]*len(v))==F(data["trial"])
    assert F(data["trial"])==min(map(F,data["quotients"].values()))
    if key[0]=="p": assert v==[int(key[1:])*v[j] for j in rev]
    else: assert apply_int(c,v)==[int(key[1:])*(int(key[1:])+1)*x for x in v]
    w=np.array(v,dtype=complex); return w/la.norm(w)


def audit_prefixes(row,h,states):
    n=row["n"]; dim=len(states)
    # Independent total spin via the sum over every unordered transposition:
    # J^2=3n/4 I+1/2 sum_{i<j} sigma_i dot sigma_j.
    all_pairs=[(i,j,1) for i,j in combinations(range(n),2)]
    hp,_=swap_matrix(n,all_pairs,n//2)
    twice=hp+(3*n//2)*np.eye(dim,dtype=np.int64)
    assert not np.any(twice%2)
    c=twice//2
    lookup={b:i for i,b in enumerate(states)}
    rev=[lookup[((1<<n)-1)^b] for b in states]
    gates=[]
    for p,q,j in row["edges"]:
        target=[]
        for b in states:
            target.append(lookup[b^((1<<p)|(1<<q))] if ((b>>p)^(b>>q))&1 else lookup[b])
        t=j*math.pi/(row["M"]*10)
        # On the swap eigenvalues +1/-1, the bond energies are +1/-3.
        a=(np.exp(-1j*t)+np.exp(3j*t))/2
        b=(np.exp(-1j*t)-np.exp(3j*t))/2
        gates.append((np.array(target),a,b))
    qmax=0.; spanmax=0.; prefixes={}
    for key, d in row["seed_data"].items():
        v=seed(row,key,h,c,states,rev)
        if key==f"s{n//2}": continue
        cols=[v]
        for _ in range(9):
            w=cols[-1]
            for __ in range(5):
                for perm,a,b in gates+gates[::-1]:
                    w=a*w+b*w[perm]
            cols.append(w)
        W=np.column_stack(cols)
        for r in (r for r in row["prefix_receipts"] if r["key"]==key):
            re=[F(float.fromhex(x)) for x in r["real"]]
            im=[F(float.fromhex(x)) for x in r["imag"]]
            v=np.array([complex(float(a),float(b)) for a,b in zip(re,im)])
            Q,d,_=la.svd(W[:,:r["r"]],full_matrices=False)
            Q=Q[:,d>1e-12*d[0]]
            err=float(la.norm(v-Q@(Q.conj().T@v))/la.norm(v))
            spanmax=max(spanmax,err)
            assert err<1e-7
            p=project(c,n,key,rev,re); q=project(c,n,key,rev,im)
            rq=energy(h,p,q)
            assert rq==(None if r["upper"] is None else F(r["upper"]))
            assert rq is not None
            err=abs(float(rq)-r["energy"]); qmax=max(qmax,err)
            assert err<1e-8
            prefixes[key,r["r"]]=rq
    return prefixes,spanmax,qmax


def replay_policies(row,prefixes,polys):
    n=row["n"]; moments=row["moments"]
    all_checks=0
    @lru_cache(None)
    def check(source,u,full):
        t=F(row["M"])-u
        for k in SC.LADDER:
            if SC.power(moments[source],k,t): return (k,"power")
            if full and SC.christoffel(moments[source],k,t)["excluded"]:
                return (k,"atom_removal")
        return None
    exclusions=0
    for name,rec in row["policies"].items():
        parity=name.startswith("parity")
        keys=["p+1","p-1"] if parity else [f"s{s}" for s in range(n//2+1)]
        u0={k:F(row["seed_data"][k]["trial"]) for k in keys}
        keys.sort(key=u0.get)
        u=min(u0.values()); assert F(rec["initial_U"])==u
        active=set(keys); excluded={}; expected=[]; costs={}; checks=0
        def screen():
            nonlocal checks,exclusions
            if name.endswith("-all"): return
            for key in keys:
                if key not in active or (parity and key==keys[0]): continue
                sources=[key] if parity else [key]+[f"m{s}" for s in range(1,int(key[1:])+1)]
                for source in sources:
                    checks+=1
                    result=check(source,u,name!="spin-power")
                    if result:
                        k,method=result
                        assert strict_below(polys[key],F(row["M"])-u)
                        assert strict_below(polys[source],F(row["M"])-u)
                        excluded[key]=dict(U=str(u),source=source,order=k,method=method)
                        active.remove(key); exclusions+=1
                        break
            assert active
        screen()
        schedule=(product(keys,RUNGS) if parity or name in ("spin-all","spin-static")
                  else ((key,r) for r,key in product(RUNGS,keys)))
        for key,r in schedule:
            if key not in active or key==f"s{n//2}": continue
            u=min(u,prefixes[key,r]); costs[key]=r
            expected.append(dict(key=key,r=r,U=str(u)))
            if name in ("parity-adaptive","spin-power","spin-adaptive"): screen()
        assert expected==rec["requests"] and excluded==rec["exclusions"]
        assert costs==rec["prefixes"] and sorted(active)==rec["remaining"] and F(rec["U"])==u
        assert rec["jobs"]==len(costs)
        assert rec["columns"]==sum(costs.values())
        assert rec["evolved"]==sum(r-1 for r in costs.values())
        assert rec["matrix_proxy"]==2*sum(r*r for r in costs.values())
        assert rec["bond_exponentials"]==10*len(row["edges"])*rec["evolved"]
        assert rec["screen_requests"]==checks
        all_checks+=checks
    return exclusions,all_checks,check.cache_info().misses


def main():
    panel=load("panel.json"); result=load("results.json")
    assert sha(HERE/"panel.json")==result["panel_sha256"]
    assert len(panel)==36
    rng=random.Random(2026122202)
    maxspan=0.; maxrq=0.; ne=0; nm=0; nv=0; nc=0; ns=0
    allrows=[]
    for case in panel:
        n=case["n"]; k=n//2
        edges=sorted(set(tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)))
        assert case["edges"]==[[i,j,rng.choice([-3,-2,-1,1,2,3])] for i,j in edges]
        row=load(case["id"]+".json"); allrows.append(row)
        assert all(row[key]==value for key,value in case.items())
        M=3*sum(abs(j) for _,_,j in row["edges"]); assert M==row["M"]
        p={}; h,states=swap_matrix(n,row["edges"],k)
        for m in range(k+1):
            z,_=swap_matrix(n,row["edges"],k+m)
            p[f"m{m}"]=charpoly(M*np.eye(len(z),dtype=np.int64)-z)
        for s in range(k+1):
            p[f"s{s}"]=p[f"m{s}"].exquo(p.get(f"m{s+1}",sp.Poly(1,sp.Symbol("x"),domain=sp.ZZ)))
        for flip in (1,-1):
            pp=sp.Poly(1,sp.Symbol("x"),domain=sp.ZZ)
            for s in range(k+1):
                if (-1)**(k+s)==flip: pp*=p[f"s{s}"]
            p[f"p{flip:+d}"]=pp
        for key,poly in p.items(): assert newton(poly)==row["moments"][key]
        nm+=len(p)
        prefix,a,b=audit_prefixes(row,h,states)
        nv+=len(prefix); maxspan=max(maxspan,a); maxrq=max(maxrq,b)
        e,c,s=replay_policies(row,prefix,p)
        ne+=e; nc+=c; ns+=s
        floor=float(la.eigvalsh(h)[0])
        assert abs(floor-row["validation"]["floor"])<1e-8
        for pol in row["policies"].values():
            error=abs(float(F(pol["U"]))-floor)
            assert abs(error-pol["error"])<1e-8 and (error<=.05)==pol["correct"]
        print(case["id"],"verified",flush=True)
    for name,rows in (("primary",allrows[:32]),("larger",allrows[32:])):
        for arm,z in result[name]["policies"].items():
            ps=[r["policies"][arm] for r in rows]
            for key in ("jobs","columns","evolved","matrix_proxy","bond_exponentials","screen_requests"):
                assert z[key]==sum(p[key] for p in ps)
            assert z["correct"]==sum(p["correct"] for p in ps)
            assert z["exclusions"]==sum(len(p["exclusions"]) for p in ps)
            assert z["max_error"]==max(p["error"] for p in ps)
    receipt=dict(passed=True,cases=len(panel),moment_sequences=nm,exact_prefix_bounds=nv,
                 exact_exclusions=ne,policy_screen_requests=nc,distinct_replayed_screens=ns,
                 max_independent_span_residual=maxspan,max_rayleigh_difference=maxrq,
                 panel_sha256=sha(HERE/"panel.json"),
                 results_sha256=sha(HERE/"results.json"))
    with (HERE/"verification.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump(receipt,f,indent=2); f.write("\n")
    print(receipt,flush=True)


if __name__=="__main__": main()
