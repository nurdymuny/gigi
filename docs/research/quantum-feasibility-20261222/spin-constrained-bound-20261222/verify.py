"""Read-only verification of spectral, dual and policy receipts."""
from fractions import Fraction as F
from pathlib import Path
import random
import json
import sys
import sympy as sp

from exact import HERE,STUDY,elementary
from audit_lower import all_cuts,verify_dual,verify_magnon
from audit_upper import verify_upper
sys.path.insert(0,str(STUDY/"spin-adaptive-20261222"))
from verify_previous import swap_matrix,charpoly,sha

ARMS=("all","global-local","spin","spin-local")


def load(p):return json.loads(Path(p).read_text(encoding="utf-8"))


def polynomials(case):
    n=case["n"];k=n//2;a=[]
    for m in range(k+1):
        h,_=swap_matrix(n,case["edges"],k+m)
        a.append(charpoly(h))
    a.append(sp.Poly(1,sp.Symbol("x"),domain=sp.ZZ))
    return [a[s].exquo(a[s+1]) for s in range(k+1)]


def all_at_least(poly,L):
    # (-1)^d q^d P((t-x)/q) has nonnegative coefficients iff
    # real roots of monic P are all >= t/q.
    t,q=L.numerator,L.denominator;coeff=[int(x) for x in poly.all_coeffs()]
    cur=[coeff[0]];qp=1
    for a in coeff[1:]:
        qp*=q;nxt=[0]*(len(cur)+1)
        for i,v in enumerate(cur):nxt[i]+=t*v;nxt[i+1]+=v
        nxt[0]+=a*qp;cur=nxt
    d=len(cur)-1
    return all((-1)**(d+i)*v>=0 for i,v in enumerate(cur))


def replay(row,verified,polys):
    n=row["n"];k=n//2;mag=row["one_magnon"];upper=row["upper"]
    global_bound=max(elementary(row),*(F(a["lower"]) for a in row["anderson"]),
                     *(z for z in (verified["global-plain"],verified["global-local"]) if z is not None))
    assert F(row["policies"]["global_lower"])==global_bound
    up0={k:F(mag["W"]),k-1:F(mag["upper"])}
    up0.update({int(s):F(z["trial"]) for s,z in upper["sectors"].items()})
    assert row["policies"]["upper_seeds"]=={str(s):str(z) for s,z in up0.items()}
    checked=0
    for name in ARMS:
        r=row["policies"]["arms"][name]
        lb={k:F(mag["W"]),k-1:F(mag["lower"])}
        for s in range(k-1):
            L=global_bound
            if name in ("spin","spin-local"):
                z=verified["spin-plain"][str(s)]
                if z is not None:L=max(L,z)
            if name=="spin-local":
                z=verified["spin-local"][str(s)]
                if z is not None:L=max(L,z)
            lb[s]=None if name=="all" else L
        assert r["lower_bounds"]=={str(s):str(z) if z is not None else None for s,z in lb.items()}
        U=min(up0.values());holder=min(up0,key=lambda s:(up0[s],s))
        active=set(up0);excluded={};prefixes={};history=[]
        order=sorted(range(k-1),key=lambda s:(up0[s],s))
        assert F(r["initial_U"])==U
        def screen(round):
            nonlocal checked
            if name=="all":return
            for s in sorted(active):
                if lb[s] is not None and lb[s]>U:
                    assert s!=holder
                    if polys is not None:assert all_at_least(polys[s],lb[s])
                    excluded[str(s)]=dict(lower=str(lb[s]),U=str(U),round=round);active.remove(s);checked+=1
        screen(1)
        for size in (2,4,6):
            for s in order:
                if s not in active:continue
                z=F(upper["sectors"][str(s)]["prefix"][str(size)]["upper"])
                if z<U:U=z;holder=s
                history.append(dict(s=s,r=size,U=str(U),holder=holder))
                prefixes[str(s)]=size;screen(size)
        assert history==r["requests"] and excluded==r["excluded"] and prefixes==r["prefixes"]
        assert F(r["U"])==U and r["holder"]==holder and sorted(active)==r["remaining"]
        assert r["certified_spin"]==(next(iter(active)) if len(active)==1 and name!="all" else None)
        assert r["lower_spin_exclusions"]==sum(int(s)<k-1 for s in excluded)
        assert r["matrix_proxy"]==sum(2*x*x for x in prefixes.values())
        assert r["requested_prefix_columns"]==sum(x-1 for x in prefixes.values())
        error=abs(float(U)-row["reference"]["floor"])
        assert abs(error-r["error"])<1e-8 and (error<=.05)==r["correct"]
    return checked


def main():
    result=load(HERE/"results.json");panel=load(HERE/"panel.json")
    assert result["panel_sha256"]==sha(HERE/"panel.json") and len(panel)==20
    verify_magnon(dict(n=4,edges=[[0,1,2],[1,2,2],[0,2,-1],[2,3,1]]),
                  load(HERE/"controls.json")["extra_zero_one_magnon"])
    rng=random.Random(2026122206);rows=[]
    old=sum((load((STUDY/p/"panel.json") if p else STUDY/"panel.json") for p in
              ("","spin-adaptive-20261222","exact-spin-moments-20261222","permutation-cycle-20261222","integrated-adaptive-20261222")),[])
    assert not {str(x["edges"]) for x in old}&{str(x["edges"]) for x in panel}
    assert len({str(x["edges"]) for x in panel})==20
    counts=dict(local_certificates=0,dual_certificates=0,upper_witnesses=0,exclusions=0,exact_sector_spectra=0,one_magnon_roots=0)
    for case in panel:
        n=case["n"];pairs=sorted({tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)})
        assert case["edges"]==[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in pairs]
        row=load(HERE/(case["id"]+".json"));rows.append(row)
        assert all(row[k]==v for k,v in case.items())
        counts["one_magnon_roots"]+=verify_magnon(case,row["one_magnon"])
        counts["local_certificates"]+=all_cuts(row)
        verified={}
        for name,r in row["lower"]["records"].items():
            cuts=row["local_cuts"] if name.endswith("local") else []
            if name.startswith("global"):
                verified[name]=verify_dual(case,r,cuts,None)
                counts["dual_certificates"]+=verified[name] is not None
            else:
                verified[name]={s:verify_dual(case,z,cuts,int(s)) for s,z in r.items()}
                counts["dual_certificates"]+=sum(z is not None for z in verified[name].values())
        counts["upper_witnesses"]+=verify_upper(case,row["upper"])
        polys=polynomials(case) if n<=10 else None
        if polys is not None:
            counts["exact_sector_spectra"]+=len(polys)
            for name,z in verified.items():
                if name.startswith("global"):
                    if z is not None:assert all(all_at_least(p,z) for p in polys)
                else:
                    for s,L in z.items():
                        if L is not None:assert all_at_least(polys[int(s)],L)
            assert all_at_least(polys[n//2-1],F(row["one_magnon"]["lower"]))
        counts["exclusions"]+=replay(row,verified,polys)
        print(case["id"],"verified",flush=True)
    for key,group in (("primary",rows[:16]),("scale",rows[16:])):
        summary=result[key]
        for name,z in summary["arms"].items():
            ps=[r["policies"]["arms"][name] for r in group]
            for k in ("lower_spin_exclusions","matrix_proxy","correct"):assert z[k]==sum(p[k] for p in ps)
            assert z["certified_spins"]==sum(p["certified_spin"] is not None for p in ps)
            assert z["total_exclusions"]==sum(len(p["excluded"]) for p in ps)
    extra=sum(int(s)<r["n"]//2-1 for r in rows[:16] for s in set(r["policies"]["arms"]["spin-local"]["excluded"])-set(r["policies"]["arms"]["global-local"]["excluded"]))
    assert extra==result["extra_lower_spin_exclusions"]
    assert result["primary_signal"]==(result["primary"]["arms"]["spin-local"]["certified_spins"]>=4 and extra>0)
    receipt=dict(passed=True,cases=len(rows),**counts,results_sha256=sha(HERE/"results.json"))
    with (HERE/"verification.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump(receipt,f,indent=1);f.write("\n")
    print(receipt,flush=True)


if __name__=="__main__":main()
