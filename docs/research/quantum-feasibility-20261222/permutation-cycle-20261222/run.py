"""Frozen cycle-character acquisition experiment; all arithmetic local."""
from fractions import Fraction as F
from pathlib import Path
from time import perf_counter
import json
import math
import random
import statistics
import subprocess
import sys

import numpy as np
from scipy.sparse import csr_matrix, identity
import sympy as sp

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
ADAPT=STUDY/"spin-adaptive-20261222"
ACQ=STUDY/"exact-spin-moments-20261222"
sys.path.insert(0,str(STUDY))
import screens as SC
sys.path.insert(0,str(ADAPT))
from verify_previous import swap_matrix,charpoly,newton,strict_below,sha
import importlib.util
spec=importlib.util.spec_from_file_location("previous_acquisition",ACQ/"run.py")
PREV=importlib.util.module_from_spec(spec)
spec.loader.exec_module(PREV)

REG="66b2f82b2562b10e270bca46712356b3bc9250bc"
KERNEL=HERE/"kernel"
EXE=KERNEL/"target"/"release"/"permutation-cycle-moments.exe"
ORDERS=(2,4,6)
METHODS=("cycle2","sparse2","cycle4","sparse4","cycle6","sparse6","ground-sparse","ground-dense")


def load(path): return json.loads(Path(path).read_text(encoding="utf-8"))


def save(name,obj):
    with (HERE/name).open("x",encoding="utf-8",newline="\n") as f:
        json.dump(obj,f,indent=1,allow_nan=False);f.write("\n")


def prepare():
    runs=[]
    for cmd in (["cargo","test","--release","--locked","--offline","--quiet"],
                ["cargo","build","--release","--locked","--offline","--quiet"]):
        t=perf_counter();p=subprocess.run(cmd,cwd=KERNEL,capture_output=True,text=True)
        runs.append(dict(command=cmd,seconds=perf_counter()-t,returncode=p.returncode,
                         stdout=p.stdout,stderr=p.stderr.replace(str(KERNEL),"kernel")))
        if p.returncode:
            save("build-failure.json",runs);raise RuntimeError("build/test failed")
    save("build.json",dict(runs=runs,exe_sha256=sha(EXE),
         rustc=subprocess.check_output(["rustc","--version"],text=True).strip()))


class Worker:
    def __init__(self):
        t=perf_counter()
        self.proc=subprocess.Popen([str(EXE)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE,text=True,bufsize=1)
        assert self.proc.stdout.readline().strip()=="READY"
        self.startup=perf_counter()-t
    def ask(self,case,k,mode=None):
        if mode is None:mode="closed" if k==2 else "connected"
        t=perf_counter()
        req=f"{mode} {case['n']} {k} {len(case['edges'])} "+" ".join(str(x) for e in case["edges"] for x in e)
        self.proc.stdin.write(req+"\n");self.proc.stdin.flush()
        line=self.proc.stdout.readline()
        if not line:raise RuntimeError("cycle worker stopped: "+self.proc.stderr.read())
        r=json.loads(line);r["end_to_end_seconds"]=perf_counter()-t
        assert r["n"]==case["n"] and r["order"]==k and r["mode"]==mode
        return r
    def close(self):
        if self.proc.poll() is None:
            self.proc.stdin.write("quit\n");self.proc.stdin.flush()
            self.proc.wait(timeout=30)
        if self.proc.returncode!=0:raise RuntimeError("worker failed: "+self.proc.stderr.read())
        self.proc.stdin.close();self.proc.stdout.close();self.proc.stderr.close()


def moments(r):return [[int(x) for x in seq] for seq in r["spin_moments"]]
def prefix(m,k):return [seq[:k+1] for seq in m]


def block(case,m,M):
    n=case["n"]
    states=np.array([x for x in range(1<<n) if x.bit_count()==n//2+m],dtype=np.int64)
    dim=len(states);ix=np.full(1<<n,-1,dtype=np.int64);ix[states]=np.arange(dim)
    row=[];col=[];val=[];diag=np.full(dim,M,dtype=np.int64)
    for a,b,j in case["edges"]:
        diff=((states>>a)^(states>>b))&1
        diag-=j*(1-2*diff)
        z=np.flatnonzero(diff)
        row.append(z);col.append(ix[states[z]^(1<<a)^(1<<b)])
        val.append(np.full(len(z),-2*j,dtype=np.int64))
    row.append(np.arange(dim));col.append(np.arange(dim));val.append(diag)
    out=csr_matrix((np.concatenate(val),(np.concatenate(row),np.concatenate(col))),shape=(dim,dim))
    out.sum_duplicates();out.eliminate_zeros()
    return out


def sparse_exact(case,k):
    t=perf_counter();n=case["n"];M=3*sum(abs(j) for _,_,j in case["edges"])
    rows=[];mag=[];bounds=[];fallback=0
    for m in range(n//2+1):
        A=block(case,m,M);d=A.shape[0]
        B=int(np.max(np.asarray(abs(A).sum(axis=1)).ravel()))
        assert B<=2*M and B**k<=np.iinfo(np.int64).max
        # Every product and individual contraction entry fits i64 by row bound.
        # Use arbitrary precision for reduction when a full sum might not fit.
        prev=identity(d,dtype=np.int64,format="csr")
        vals=[d]; nnz=[d]
        for r in range(1,k//2+1):
            p=prev@A;p.eliminate_zeros();nnz.append(p.nnz)
            for order,mat in ((2*r-1,prev.multiply(p)),(2*r,p.multiply(p))):
                if d*B**order<=np.iinfo(np.int64).max:
                    vals.append(int(mat.data.sum(dtype=np.int64)))
                else:
                    vals.append(sum(int(v) for v in mat.data));fallback+=1
            prev=p
        mag.append(vals);bounds.append(B);rows.append(nnz)
    mu=[[x-y for x,y in zip(mag[s],mag[s+1] if s<n//2 else [0]*(k+1))]
        for s in range(n//2+1)]
    return dict(mode="sparse-exact",order=k,spin_moments=mu,magnetization=mag,
                power_nonzeros=rows,row_bounds=bounds,python_reductions=fallback,
                end_to_end_seconds=perf_counter()-t)


def ground(case,name):
    return PREV.ground(case,"sparse" if name=="ground-sparse" else "dense")


def cert(mu,T,k):
    for order in SC.LADDER:
        if order>k:break
        if SC.power(mu,order,T):return dict(order=order,method="power")
        if SC.christoffel(mu,order,T)["excluded"]:return dict(order=order,method="atom_removal")
    return None


def incumbent(case):
    t=perf_counter();e=case["edges"]
    pol=sum(j for _,_,j in e)
    alt=sum(j*(-1)**(a+b) for a,b,j in e)
    sing=-3*sum(j for a,b,j in e if a%2==0 and b==a+1)
    return min(pol,alt,sing),dict(polarized=pol,alternating=alt,singlets=sing),perf_counter()-t


def poly_reference(case):
    n=case["n"];M=3*sum(abs(j) for _,_,j in case["edges"]);p=[]
    for m in range(n//2+1):
        h,st=swap_matrix(n,case["edges"],n//2+m)
        p.append(charpoly(M*np.eye(len(st),dtype=np.int64)-h))
    p.append(sp.Poly(1,sp.Symbol("x"),domain=sp.ZZ))
    return [p[s].exquo(p[s+1]) for s in range(n//2+1)]


def controls(w):
    cases=[dict(id="positive",n=2,edges=[[0,1,1]]),
           dict(id="negative",n=2,edges=[[0,1,-1]]),
           dict(id="empty",n=4,edges=[]),
           dict(id="disjoint",n=4,edges=[[0,1,1],[2,3,1]]),
           dict(id="triangle-wrap",n=6,edges=[[0,1,1],[1,2,-2],[0,2,3],[0,5,1],[4,5,-1]])]
    out=[]
    for case in cases:
        a=w.ask(case,2); b=w.ask(case,6); ref=sparse_exact(case,6)
        assert moments(a)==prefix(moments(ref),2) and moments(b)==moments(ref)
        c=w.ask(case,2,"connected");assert moments(c)==moments(a)
        out.append(dict(case=case,closed=a,connected=b,independent=ref))
    return dict(original_gigi=SC.controls(),cycle_fixtures=out)


def archives(w):
    adaptive=load(ADAPT/"panel.json");prior=load(ACQ/"panel.json")
    rows=[];diagnostic_counts={k:0 for k in ORDERS};excluded_count=0
    for source,panel in ((ADAPT,adaptive),(ACQ,prior)):
        for case in panel:
            p=source/(case["id"]+".json");r=load(p)
            if source==ADAPT:
                exact=[r["moments"][f"s{s}"] for s in range(case["n"]//2+1)]
            else:exact=moments(r["receipts"]["spin"][0])
            a=w.ask(case,2);b=w.ask(case,6)
            assert moments(a)==prefix(exact,2) and moments(b)==prefix(exact,6)
            diagnostic=[]
            if source==ADAPT:
                for key,ex in r["policies"]["spin-adaptive"]["exclusions"].items():
                    s=int(key[1:]);T=F(r["M"])-F(ex["U"])
                    first=cert(moments(b)[s],T,6)
                    row=dict(spin=s,U=ex["U"],old_order=ex["order"],order=None if first is None else first["order"])
                    # The original final spin exclusions were individual tests.
                    if ex["source"]==key:
                        assert row["order"]==(ex["order"] if ex["order"]<=6 else None)
                    for k in ORDERS:
                        if first and first["order"]<=k:diagnostic_counts[k]+=1
                    diagnostic.append(row);excluded_count+=1
            rows.append(dict(source=source.name,id=case["id"],n=case["n"],source_sha256=sha(p),
                             cycle2=a,cycle6=b,archive_exclusions=diagnostic))
            print("Archive",source.name,case["id"],"exact",flush=True)
    return dict(rows=rows,retrospective=dict(total=excluded_count,count_by_order=diagnostic_counts))


def freeze():
    rng=random.Random(2026122204);rows=[]
    for n,count in ((6,8),(8,8),(10,8),(12,4),(14,2)):
        pairs=sorted({tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)})
        for c in range(count):
            rows.append(dict(id=f"cycle-n{n}-{c:02}",n=n,
                             edges=[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in pairs]))
    keys=[str(r["edges"]) for r in rows]
    old=load(STUDY/"panel.json")+load(ADAPT/"panel.json")+load(ACQ/"panel.json")
    assert len(set(keys))==30 and not set(keys)&{str(c["edges"]) for c in old}
    save("panel.json",rows);return rows


def execute(w,case,i):
    scale=case["n"]>10;reps=1 if scale else 3
    methods=list(METHODS[:-1] if scale else METHODS)
    order=methods[i%len(methods):]+methods[:i%len(methods)]
    receipts={k:[] for k in methods}
    for rep in range(reps):
        for name in order:
            if name.startswith("cycle"):
                r=w.ask(case,int(name[-1]))
            elif name.startswith("sparse"):
                r=sparse_exact(case,int(name[-1]))
            else:r=ground(case,name)
            receipts[name].append(r)
    full=PREV.kernel(case,"spin");expected=moments(full)
    for k in ORDERS:
        for name in (f"cycle{k}",f"sparse{k}"):
            for rec in receipts[name]:assert moments(rec)==prefix(expected,k)
    polys=None
    if case["n"]<=8:
        polys=poly_reference(case)
        assert [newton(p) for p in polys]==expected
    floor=receipts["ground-sparse"][0]["floor"]
    for name in ("ground-sparse","ground-dense"):
        for rec in receipts.get(name,[]):assert abs(rec["floor"]-floor)<1e-8
    U,seed,trial_seconds=incumbent(case)
    assert U>=floor-1e-8
    M=int(full["shift"]);T=F(M-U)
    screens={}
    for k in (*ORDERS,12):
        t=perf_counter();first={}
        # Use exactly the data acquired by this arm, not the full reference
        # disguised as an early prefix.
        acquired=expected if k==12 else moments(receipts[f"cycle{k}"][0])
        for s,seq in enumerate(acquired):
            hit=cert(seq,T,k)
            if hit:
                first[str(s)]=hit
        screens[str(k)]=dict(exclusions=first,seconds=perf_counter()-t)
        if polys is not None:
            for s in first:assert strict_below(polys[int(s)],T)
    for k in ORDERS:
        assert screens[str(k)]["exclusions"]=={s:e for s,e in screens["12"]["exclusions"].items() if e["order"]<=k}
    med={name:dict(end_to_end_seconds=statistics.median(r["end_to_end_seconds"] for r in rr))
         for name,rr in receipts.items()}
    for k in ORDERS:
        med[f"cycle{k}"]["internal_seconds"]=statistics.median(r["internal_seconds"] for r in receipts[f"cycle{k}"])
    return dict(**case,method_order=order,repetitions=reps,receipts=receipts,full_reference=full,
                charpoly_verified=polys is not None,incumbent=U,seeds=seed,incumbent_seconds=trial_seconds,
                screens=screens,medians=med)


def summarize(rows):
    out={}
    for n in (6,8,10,12,14):
        group=[r for r in rows if r["n"]==n]
        fastest=sum(min(r["medians"][m]["end_to_end_seconds"] for m in ("ground-sparse","ground-dense") if m in r["medians"]) for r in group)
        methods={name:sum(r["medians"][name]["end_to_end_seconds"] for r in group) for name in group[0]["medians"]}
        times={}
        for k in ORDERS:
            acq=methods[f"cycle{k}"]
            static=sum(r["incumbent_seconds"]+r["screens"][str(k)]["seconds"] for r in group)
            times[str(k)]=dict(cycle_seconds=acq,cycle_internal_seconds=sum(r["medians"][f"cycle{k}"]["internal_seconds"] for r in group),
                               sparse_seconds=methods[f"sparse{k}"],sparse_over_cycle=methods[f"sparse{k}"]/acq,
                               acquire_over_ground=acq/fastest,screen_and_incumbent_seconds=static,
                               combined_over_ground=(acq+static)/fastest)
        counts={str(k):sum(len(r["screens"][str(k)]["exclusions"]) for r in group) for k in (*ORDERS,12)}
        out[str(n)]=dict(count=len(group),fastest_ground_seconds=fastest,methods=methods,timing_by_order=times,
                         static_exclusions=counts)
    ten=out["10"]["timing_by_order"];primary=rows[:24]
    counts={str(k):sum(len(r["screens"][str(k)]["exclusions"]) for r in primary) for k in (*ORDERS,12)}
    return dict(by_size=out,primary_static_exclusions=counts,
                exactness_gate=True,cheap_prefix_gate=ten["6"]["sparse_over_cycle"]>=2,
                practical_acquisition={str(k):ten[str(k)]["acquire_over_ground"]<=1 for k in ORDERS},
                practical_combined={str(k):ten[str(k)]["combined_over_ground"]<=1 for k in ORDERS},
                utility_gate=counts["12"]>0 and counts["6"]*5>=counts["12"]*4)


def main():
    assert load(HERE/"build.json")["exe_sha256"]==sha(EXE)
    assert load(ACQ/"verification.json")["passed"]
    assert sha(PREV.EXE)==load(ACQ/"build.json")["exe_sha256"]
    assert sha(SC.EXE)==load(STUDY/"results.json")["engine_sha256"]
    w=Worker()
    try:
        save("controls.json",controls(w))
        save("archive-replay.json",archives(w))
        panel=freeze();print("Panel",sha(HERE/"panel.json"),flush=True)
        rows=[]
        for i,case in enumerate(panel):
            t=perf_counter();r=execute(w,case,i)
            save(case["id"]+".json",r);rows.append(r)
            print(case["id"],round(perf_counter()-t,3),"s",
                  {key:round(z["end_to_end_seconds"],6) for key,z in r["medians"].items()},
                  "certificates",{key:len(z["exclusions"]) for key,z in r["screens"].items()},flush=True)
        report=dict(registration=REG,panel_sha256=sha(HERE/"panel.json"),exe_sha256=sha(EXE),
                    previous_link_sha256=sha(PREV.EXE),archive_sha256=sha(HERE/"archive-replay.json"),
                    worker_startup_seconds=w.startup,
                    summary=summarize(rows))
        save("results.json",report);print(json.dumps(report,indent=2),flush=True)
    finally:w.close()


if __name__=="__main__":
    if sys.argv[1:]==["--prepare"]:prepare()
    else:main()
