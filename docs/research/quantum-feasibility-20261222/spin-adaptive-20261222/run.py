"""Frozen prospective finite spin experiment. No remote services."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from time import perf_counter
import json
import math
import random
import subprocess
import sys

import numpy as np
import scipy.linalg as la
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh
import sympy as sp

from verify_previous import swap_matrix, charpoly, newton, sha, strict_below

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
import common as CM
import screens as SC
from study import seed_data

REG = "14f99e5f884dab8deaebe848b32462105ba3aa9c"
RUNGS = (1, 2, 4, 6, 8, 10)
TRACKS = ("parity-all", "parity-adaptive", "spin-all", "spin-static", "spin-power", "spin-adaptive")
TOL = .05
X = sp.Symbol("x")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(name, value):
    path = HERE / name
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=1, allow_nan=False)
        stream.write("\n")


def freeze():
    rng = random.Random(2026122202)
    panel = []
    for n, count in ((6, 16), (8, 16), (10, 4)):
        pairs = sorted({tuple(sorted((i, (i+d)%n))) for i in range(n) for d in (1, 2)})
        for i in range(count):
            panel.append(dict(id=f"fresh-n{n}-{i:02}", n=n,
                              edges=[[p,q,rng.choice([-3,-2,-1,1,2,3])] for p,q in pairs]))
    keys = [str(p["edges"]) for p in panel]
    assert len(set(keys)) == 36
    assert not set(keys).intersection(str(p["edges"]) for p in load(STUDY/"panel.json"))
    save("panel.json", panel)
    return panel


def half_states(n, weight):
    return [b for b in range(1<<n) if b.bit_count()==weight]


def spin_matrix(n, states):
    up = {b:i for i,b in enumerate(half_states(n,n//2+1))}
    r = np.zeros((len(up),len(states)), dtype=np.int64)
    for j,b in enumerate(states):
        for p in range(n):
            if not ((b>>p)&1):
                r[up[b|(1<<p)],j]=1
    return r.T@r


def spin_project(c, n, s, v):
    a = np.asarray(v, dtype=object)
    for j in range(n//2+1):
        if j != s:
            a = c@a - j*(j+1)*a
    return a


def dyadic_vectors(v):
    real = [float(z.real).as_integer_ratio() for z in v]
    imag = [float(z.imag).as_integer_ratio() for z in v]
    den = max(d for _,d in real+imag)
    return tuple(np.array([p*(den//d) for p,d in q], dtype=object) for q in (real,imag))


def quotient(h, re, im=None):
    re = np.asarray(re,dtype=object)
    num = int(re @ h @ re)
    den = int(re @ re)
    if im is not None:
        num += int(im @ h @ im)
        den += int(im @ im)
    return F(num,den) if den else None


def pair_vector(n, states, matching):
    left = sorted(set(range(n))-{i for p in matching for i in p})
    s = len(left)//2
    lookup = {b:i for i,b in enumerate(states)}
    v = np.zeros(len(states),dtype=np.int64)
    for mask in range(1<<len(matching)):
        bits = sum(1<<p[(mask>>i)&1] for i,p in enumerate(matching))
        sign = (-1)**mask.bit_count()
        for a in combinations(left,s):
            v[lookup[bits|sum(1<<i for i in a)]]=sign
    return v


class Seeds:
    def __init__(self, n, edges, states, h, c):
        self.n=n; self.states=states; self.h=h; self.c=c
        self.rev=np.array([states.index(((1<<n)-1)^b) for b in states])
        self.rows={}; self.vectors={}
        weights={(i,j):x for i,j,x in edges}
        pairings=list(CM.pairings(tuple(range(n))))
        match=min(pairings,key=lambda p:(-sum(abs(weights.get(e,0)) for e in p),p))
        reps=[b for b in states if b<((1<<n)-1)^b]
        ix=np.array([states.index(b) for b in reps])
        jx=self.rev[ix]
        t=perf_counter()
        for p in (1,-1):
            block=h[np.ix_(ix,ix)]+p*h[np.ix_(ix,jx)]
            vs,us,meta,name=seed_data(n,reps,p,block,weights,match)
            v=np.zeros(len(states),dtype=np.int64); v[ix]=vs[name]; v[jx]=p*vs[name]
            assert quotient(h,v)==us[name] and np.array_equal(v[self.rev],p*v)
            key=f"p{p:+d}"
            self.vectors[key]=v
            self.rows[key]=dict(chosen=name,quotients={a:str(b) for a,b in us.items()},
                                meta=meta, support=int(np.count_nonzero(v)),trial=str(us[name]))
        self.parity_seconds=perf_counter()-t
        t=perf_counter()
        fixed=tuple((i,i+1) for i in range(0,n,2))
        cat=np.zeros(len(states),dtype=np.int64)
        cat[int(np.argmin(np.diag(h)))]=1
        for s in range(n//2+1):
            pcount=n//2-s
            options={p for matching in pairings for p in combinations(matching,pcount)}
            best=min(options,key=lambda p:(-sum(weights.get(e,0) for e in p),p))
            candidates={"FIXED":pair_vector(n,states,fixed[:pcount]),
                        "MATCH":pair_vector(n,states,best),
                        "PROJECTED_CAT":spin_project(c,n,s,cat)}
            u={}
            for name,v in candidates.items():
                if not np.any(v): continue
                assert np.array_equal(c@v,s*(s+1)*v)
                u[name]=quotient(h,v)
            chosen=min(u,key=u.get)
            v=candidates[chosen]
            key=f"s{s}"
            self.vectors[key]=v
            self.rows[key]=dict(chosen=chosen,quotients={a:str(b) for a,b in u.items()},
                                fixed=fixed[:pcount],match=best,matching_candidates=len(options),
                                support=int(np.count_nonzero(v)),trial=str(u[chosen]))
        self.spin_seconds=perf_counter()-t

    def project(self,key,v):
        if key.startswith("p"):
            return v+int(key[1:])*v[self.rev]
        return spin_project(self.c,self.n,int(key[1:]),v)


class Trajectories:
    def __init__(self, seeds, edges, M):
        self.seeds=seeds; self.edges=edges; self.dt=math.pi/M
        self.columns={}; self.rows={}; self.actual_evolved=0; self.seconds=0.; self.quotient_seconds=0.

    def prefix(self,key,r):
        cachekey=(key,r)
        if cachekey in self.rows: return self.rows[cachekey]
        t=perf_counter()
        n=self.seeds.n; h=self.seeds.h
        if key not in self.columns:
            v=np.asarray(self.seeds.vectors[key],dtype=float)
            f=np.zeros(1<<n,complex); f[self.seeds.states]=v/la.norm(v)
            self.columns[key]=[f]
        cols=self.columns[key]
        while len(cols)<r:
            cols.append(CM.step(cols[-1],self.edges,self.dt,5)); self.actual_evolved+=1
        full=np.column_stack(cols[:r])
        w=full[self.seeds.states,:]
        assert np.max(abs(la.norm(full,axis=0)-1))<1e-10
        complement=np.ones(1<<n,dtype=bool); complement[self.seeds.states]=False
        leak=float(np.max(la.norm(full[complement],axis=0)))
        assert leak<1e-10
        if key.startswith("p"):
            symerr=float(np.max(la.norm(w[self.seeds.rev]-int(key[1:])*w,axis=0)))
        else:
            s=int(key[1:]); symerr=float(np.max(la.norm(self.seeds.c@w-s*(s+1)*w,axis=0)))
        assert symerr<1e-9
        energy,coef,rank,gram=CM.gevp(w.conj().T@h@w,w.conj().T@w,1e-10,relative=True)
        v=w@coef; v/=la.norm(v)
        rq=float(np.vdot(v,h@v).real)
        assert abs(energy-rq)<1e-6
        t0=perf_counter()
        re,im=dyadic_vectors(v)
        re=self.seeds.project(key,re); im=self.seeds.project(key,im)
        exact=quotient(h,re,im)
        self.quotient_seconds+=perf_counter()-t0
        assert exact is None or abs(float(exact)-rq)<1e-8
        row=dict(key=key,r=r,rank=rank,energy=rq,gevp_direct_error=abs(energy-rq),
                 residual=float(la.norm(h@v-rq*v)),magnetization_leak=leak,
                 symmetry_residual=symerr,gram_min=float(gram[0]),
                 upper=None if exact is None else str(exact),
                 real=[float(z.real).hex() for z in v],imag=[float(z.imag).hex() for z in v])
        self.rows[cachekey]=row
        self.seconds+=perf_counter()-t
        return row


class Screens:
    def __init__(self,moments,M):
        self.moments=moments; self.M=M; self.cache={}; self.polys={}; self.seconds=0.
        self.calls=0

    def poly(self,key,k):
        if (key,k) not in self.polys:
            s=k//2; m=self.moments[key]
            q=[[m[i+j] for j in range(s+1)] for i in range(s+1)]
            p=None
            if SC.exact_pd(q):
                inv=sp.Matrix(q).inv()
                a=[sp.Rational(0)]*(2*s+1); a[0]=-1
                for i in range(s+1):
                    for j in range(s+1): a[i+j]+=inv[i,j]
                p=sp.Poly.from_list(a[::-1],gens=X,domain=sp.QQ)
            self.polys[key,k]=p
        return self.polys[key,k]

    def test(self,key,U,full):
        cachekey=(key,U,full)
        if cachekey in self.cache: return self.cache[cachekey]
        t=perf_counter(); self.calls+=1
        T=F(self.M)-U
        result=None
        for k in SC.LADDER:
            if SC.power(self.moments[key],k,T):
                result=dict(source=key,order=k,method="power"); break
            if full and T>0:
                p=self.poly(key,k)
                x=sp.Rational(T.numerator,T.denominator)
                if p is not None and p.eval(x)>0 and p.count_roots(x,sp.oo)==0:
                    result=dict(source=key,order=k,method="atom_removal"); break
        self.cache[cachekey]=result
        self.seconds+=perf_counter()-t
        return result


def policy(name,n,seeds,traj,screens,edges):
    parity=name.startswith("parity")
    keys=["p+1","p-1"] if parity else [f"s{s}" for s in range(n//2+1)]
    u0={key:F(seeds.rows[key]["trial"]) for key in keys}
    order=sorted(keys,key=lambda k:u0[k])
    passive=set(keys); removed={}; history=[]; used={}
    U=min(u0.values()); startU=U
    leader=order[0] if parity else None
    screening=name not in ("parity-all","spin-all")
    full=name!="spin-power"
    check_time=0.; checks=0

    def screen_active():
        nonlocal check_time,checks
        if not screening: return
        t=perf_counter()
        for key in order:
            if key not in passive or (parity and key==leader): continue
            sources=[key] if parity else [key]+[f"m{i}" for i in range(1,int(key[1:])+1)]
            for src in sources:
                checks+=1
                test=screens.test(src,U,full)
                if test is not None:
                    removed[key]=dict(U=str(U),**test)
                    passive.remove(key)
                    break
        assert passive
        check_time+=perf_counter()-t

    def request(key,r):
        nonlocal U
        if key not in passive or key==f"s{n//2}": return
        row=traj.prefix(key,r)
        if row["upper"] is not None: U=min(U,F(row["upper"]))
        used[key]=r
        history.append(dict(key=key,r=r,U=str(U)))
        if name in ("parity-adaptive","spin-adaptive","spin-power"): screen_active()

    screen_active()
    if parity:
        for key in order:
            for r in RUNGS[1:]: request(key,r)
    elif name in ("spin-all","spin-static"):
        for key in order:
            for r in RUNGS[1:]: request(key,r)
    else:
        for r in RUNGS[1:]:
            for key in order: request(key,r)
    return dict(initial_U=str(startU),U=str(U),exclusions=removed,remaining=sorted(passive),
                requests=history,prefixes=used,jobs=len(used),columns=sum(used.values()),
                evolved=sum(r-1 for r in used.values()),matrix_proxy=sum(2*r*r for r in used.values()),
                bond_exponentials=2*5*len(edges)*sum(r-1 for r in used.values()),
                screen_requests=checks,screen_seconds_with_shared_cache=check_time)


def moments_for(n,edges,M):
    native={}; elapsed=0.; calls=0
    for m in range(n//2+1):
        states=half_states(n,n//2+m); h=CM.h_bit(n,edges,states)
        a=M*np.eye(len(h),dtype=np.int64)-h
        vals,t=SC.native_moments(a,12)
        native[f"m{m}"]=vals; elapsed+=t; calls+=2*len(h)
    k=n//2
    for s in range(k+1):
        native[f"s{s}"]=[a-b for a,b in zip(native[f"m{s}"],native.get(f"m{s+1}",[0]*13))]
        assert native[f"s{s}"][0]==math.comb(n,k-s)-(math.comb(n,k-s-1) if s<k else 0)
        assert min(native[f"s{s}"])>=0
    for p in (1,-1):
        native[f"p{p:+d}"]=[sum(native[f"s{s}"][j] for s in range(k+1) if (-1)**(k+s)==p) for j in range(13)]
    return native,elapsed,calls


def truth(case,h,M,moments,policies):
    n=case["n"]; edges=case["edges"]; k=n//2
    t=perf_counter(); truthpoly={}
    for m in range(k+1):
        h2,ss=swap_matrix(n,edges,k+m)
        assert np.array_equal(h2, CM.h_bit(n,edges,ss))
        if m==0: assert np.array_equal(h,h2)
        truthpoly[f"m{m}"]=charpoly(M*np.eye(len(ss),dtype=np.int64)-h2)
    for s in range(k+1):
        truthpoly[f"s{s}"]=truthpoly[f"m{s}"].exquo(truthpoly.get(f"m{s+1}",sp.Poly(1,X,domain=sp.ZZ)))
    for p in (1,-1):
        poly=sp.Poly(1,X,domain=sp.ZZ)
        for s in range(k+1):
            if (-1)**(k+s)==p: poly*=truthpoly[f"s{s}"]
        truthpoly[f"p{p:+d}"]=poly
    for key,poly in truthpoly.items(): assert newton(poly)==moments[key],key
    count=0
    for pol in policies.values():
        for key,ex in pol["exclusions"].items():
            T=F(M)-F(ex["U"])
            assert strict_below(truthpoly[ex["source"]],T),ex
            assert strict_below(truthpoly[key],T),ex
            count+=1
    exact_seconds=perf_counter()-t
    t=perf_counter(); floor=float(la.eigvalsh(h,subset_by_index=(0,0))[0]); dense=perf_counter()-t
    t=perf_counter()
    sparse=float(eigsh(csr_matrix(h,dtype=float),k=1,which="SA",tol=1e-10,
                      v0=np.random.default_rng(20261222).standard_normal(len(h)),return_eigenvectors=False)[0])
    sparse_sec=perf_counter()-t
    assert abs(floor-sparse)<1e-8
    for pol in policies.values():
        dq=float(F(pol["U"]))-floor
        assert dq>=-1e-8
        pol.update(error=abs(dq),correct=abs(dq)<=TOL)
    return dict(floor=floor,sparse_floor=sparse,exact_moments=len(truthpoly),exact_exclusions=count,
                exact_seconds=exact_seconds,dense_seconds=dense,sparse_seconds=sparse_sec)


def analyze(case):
    n=case["n"]; edges=case["edges"]; M=3*sum(abs(j) for _,_,j in edges)
    ss=half_states(n,n//2); h=CM.h_bit(n,edges,ss); c=spin_matrix(n,ss)
    assert np.array_equal(h@c,c@h)
    seeds=Seeds(n,edges,ss,h,c)
    assert F(seeds.rows[f"s{n//2}"]["trial"])==sum(j for _,_,j in edges)
    moments,ntime,calls=moments_for(n,edges,M)
    screens=Screens(moments,M); traj=Trajectories(seeds,edges,M)
    policies={}
    for name in ("parity-adaptive","spin-adaptive","spin-power","spin-static","parity-all","spin-all"):
        policies[name]=policy(name,n,seeds,traj,screens,edges)
    verified=truth(case,h,M,moments,policies)
    return dict(**case,M=M,seed_data=seeds.rows,seed_seconds={"parity":seeds.parity_seconds,"spin":seeds.spin_seconds},
                moments=moments,native_seconds=ntime,native_calls=calls,screen_seconds=screens.seconds,
                unique_screen_checks=screens.calls,trajectory_seconds=traj.seconds,quotient_seconds=traj.quotient_seconds,
                actual_evolved=traj.actual_evolved,prefix_receipts=list(traj.rows.values()),policies=policies,validation=verified)


def summary(rows):
    out={}
    for name in TRACKS:
        p=[row["policies"][name] for row in rows]
        out[name]={k:sum(r[k] for r in p) for k in ("jobs","columns","evolved","matrix_proxy","bond_exponentials","screen_requests")}
        out[name].update(correct=sum(r["correct"] for r in p),max_error=max(r["error"] for r in p),
                         exclusions=sum(len(r["exclusions"]) for r in p))
    def compare(a,b,key):
        lost=[r["id"] for r in rows if r["policies"][b]["correct"] and not r["policies"][a]["correct"]]
        saved=1-out[a][key]/out[b][key]
        return dict(saved_fraction=saved,lost_correct_ids=lost,pass_gate=saved>=.25 and not lost)
    p=compare("parity-adaptive","parity-all","jobs")
    s=compare("spin-adaptive","spin-all","matrix_proxy")
    times={k:sum(r[k] for r in rows) for k in ("native_seconds","native_calls","screen_seconds","trajectory_seconds","quotient_seconds","actual_evolved")}
    times.update({k:sum(r["validation"][k] for r in rows) for k in ("exact_moments","exact_exclusions","dense_seconds","sparse_seconds","exact_seconds")})
    return dict(count=len(rows),policies=out,parity_gate=p,spin_gate=s,pass_gate=p["pass_gate"] and s["pass_gate"],resources=times)


def main():
    # No case generation before confirmed public registration and old replay.
    head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=HERE,text=True).strip()
    if head!=REG:
        subprocess.check_call(["git","merge-base","--is-ancestor",REG,head],cwd=HERE)
    assert load(HERE/"previous-verification.json")["passed"]
    assert load(STUDY/"baseline-receipt.json")["pass_gate"]
    assert load(STUDY/"helike-replay.json")["pass_gate"]
    assert sha(SC.EXE)==load(STUDY/"results.json")["engine_sha256"]
    c=SC.controls()
    save("controls.json",c)
    panel=freeze()
    print("Frozen panel",sha(HERE/"panel.json"),flush=True)
    rows=[]
    for case in panel:
        t=perf_counter()
        row=analyze(case)
        save(case["id"]+".json",row)
        rows.append(row)
        print(case["id"], f"{perf_counter()-t:.2f}s",
              [(a,row["policies"][a]["jobs"],round(row["policies"][a]["error"],6)) for a in TRACKS],flush=True)
    report=dict(registration=REG,panel_sha256=sha(HERE/"panel.json"),engine_sha256=sha(SC.EXE),
                primary=summary(rows[:32]),larger=summary(rows[32:]),passed_exact_checks=True)
    save("results.json",report)
    print(json.dumps(report,indent=2),flush=True)


if __name__=="__main__": main()
