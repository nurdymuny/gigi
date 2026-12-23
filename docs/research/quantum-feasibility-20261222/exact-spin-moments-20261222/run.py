"""Prospective exact moment acquisition study and independent tensor audit."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from time import perf_counter
import json
import math
import random
import statistics
import subprocess
import sys

import numpy as np
import scipy.linalg as la
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh
import sympy as sp

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
ADAPT=STUDY/"spin-adaptive-20261222"
sys.path.insert(0,str(STUDY))
import common as CM
import screens as SC
sys.path.insert(0,str(ADAPT))
from verify_previous import swap_matrix, charpoly, newton, sha

REG="369850e46bfa47b308bd556e1c44eb2ef035b983"
KERNEL=HERE/"kernel"
EXE=KERNEL/"target"/"release"/"exact-spin-moments.exe"
METHODS=("native","mag","spin","sparse","dense")


def load(path): return json.loads(Path(path).read_text(encoding="utf-8"))


def save(name,value):
    with (HERE/name).open("x",encoding="utf-8",newline="\n") as f:
        json.dump(value,f,indent=1,allow_nan=False); f.write("\n")


def prepare():
    runs=[]
    for args in (["cargo","test","--release","--locked","--offline","--quiet"],
                 ["cargo","build","--release","--locked","--offline","--quiet"]):
        t=perf_counter()
        p=subprocess.run(args,cwd=KERNEL,capture_output=True,text=True)
        runs.append(dict(command=args,seconds=perf_counter()-t,returncode=p.returncode,
                         stdout=p.stdout,stderr=p.stderr.replace(str(KERNEL),"kernel")))
        if p.returncode!=0:
            save("build-failure.json",runs); raise RuntimeError("offline Rust build/test gate failed")
    save("build.json",dict(runs=runs,exe_sha256=sha(EXE),
                            rustc=subprocess.check_output(["rustc","--version"],text=True).strip()))


def kernel(case,mode):
    n=case["n"]; e=case["edges"]
    req=f"{n} {len(e)}\n"+"\n".join(" ".join(map(str,x)) for x in e)+"\n"
    t=perf_counter()
    p=subprocess.run([str(EXE),mode],input=req,capture_output=True,text=True,check=True,timeout=1200)
    r=json.loads(p.stdout)
    r["end_to_end_seconds"]=perf_counter()-t
    assert r["n"]==n and r["mode"]==mode
    return r


def as_int_moments(r): return [[int(x) for x in row] for row in r["spin_moments"]]


def native(case):
    n=case["n"]; edges=case["edges"]; k=n//2
    M=3*sum(abs(j) for _,_,j in edges)
    start=perf_counter(); magnet=[]; elapsed=0.; native_calls=0
    for m in range(k+1):
        st=[b for b in range(1<<n) if b.bit_count()==k+m]
        h=CM.h_bit(n,edges,st)
        a=M*np.eye(len(st),dtype=np.int64)-h
        vals,dt=SC.native_moments(a,12)
        magnet.append(vals); elapsed+=dt; native_calls+=2*len(st)
    spin=[[a-b for a,b in zip(magnet[s],magnet[s+1] if s<k else [0]*13)] for s in range(k+1)]
    return dict(spin_moments=spin,magnetization_moments=magnet,native_calls=native_calls,
                process_seconds=elapsed,end_to_end_seconds=perf_counter()-start)


def exact_poly(case):
    n=case["n"]; k=n//2; M=3*sum(abs(j) for _,_,j in case["edges"])
    t=perf_counter(); p=[]
    for m in range(k+1):
        h,st=swap_matrix(n,case["edges"],k+m)
        p.append(charpoly(M*np.eye(len(st),dtype=np.int64)-h))
    p.append(sp.Poly(1,sp.Symbol("x"),domain=sp.ZZ))
    return dict(moments=[newton(p[s].exquo(p[s+1])) for s in range(k+1)],
                seconds=perf_counter()-t)


def add(out,k,v):
    if not v:return
    x=out.get(k,0)+v
    if x:out[k]=x
    elif k in out:del out[k]


def expand_pattern(links,n,s):
    arcs=[(a,b) for a,b in enumerate(links) if a<b<n]
    assert len(arcs)==n//2-s
    assert all(links[b]==a and (a-b)%2==1 for a,b in arcs)
    assert all(x==n or (0<=x<n and x!=i and links[x]==i) for i,x in enumerate(links))
    assert not any(a<c<b<d or c<a<d<b for a,b in arcs for c,d in arcs)
    assert not any(a<i<b and links[i]==n for a,b in arcs for i in range(n))
    out={}
    for bits in range(1<<len(arcs)):
        down=[p[(bits>>i)&1] for i,p in enumerate(arcs)]
        b=((1<<n)-1)^sum(1<<j for j in down)
        out[b]=(-1)**sum(j%2==0 for j in down)
    pivot=sum(1<<b for a,b in arcs)
    assert max(((1<<n)-1)^b for b in out)==pivot
    assert all(b.bit_count()==n//2+s for b in out)
    # Raising kills every link state exactly.
    up={}
    for b,v in out.items():
        for i in range(n):
            if not (b>>i)&1: add(up,b|(1<<i),v)
    assert not up
    return out,pivot


def audit(case,expected):
    # Independent computational-basis action via 2*SWAP-I, no local
    # link-reconnection rules are used in this verifier.
    t=perf_counter()
    data=kernel(case,"audit")
    n=case["n"]; edges=case["edges"]; M=data["shift"]
    constant=M+sum(j for _,_,j in edges)
    swap_masks=[(p,q,(1<<p)|(1<<q),-2*j) for p,q,j in edges]
    cols_checked=0; nnz_checked=0; dim_checked=0; terms_checked=0
    for block in data["sectors"]:
        s=block["s"]; d=block["dimension"]; p=n//2-s
        assert d==math.comb(n,p)-(math.comb(n,p-1) if p else 0)
        assert d==expected[s][0]
        expanded=[]; pivots=[]
        for pat in block["basis"]:
            vec,pivot=expand_pattern(pat,n,s); expanded.append(vec); pivots.append(pivot)
        assert len(expanded)==d and len(set(pivots))==d
        columns=[[] for _ in range(d)]
        for i,row in enumerate(block["matrix"]):
            assert len({j for j,v in row})==len(row) and all(v!=0 for j,v in row)
            for j,v in row: columns[j].append((i,v))
        assert sum(len(x) for x in columns)==block["nonzeros"]
        for j,vec in enumerate(expanded):
            left={}; right={}
            for b,v in vec.items():
                add(left,b,constant*v)
                for a,c,mask,factor in swap_masks:
                    target=b^mask if ((b>>a)^(b>>c))&1 else b
                    add(left,target,v*factor)
            for i,coef in columns[j]:
                for b,v in expanded[i].items(): add(right,b,coef*v)
            assert left==right,(case["id"],s,j)
            cols_checked+=1; terms_checked+=len(vec)
        nnz_checked+=block["nonzeros"]; dim_checked+=d
    return dict(columns_intertwined=cols_checked,nonzeros=nnz_checked,dimension=dim_checked,
                tensor_terms=terms_checked,seconds=perf_counter()-t)


def sparse_h(case):
    n=case["n"]
    states=np.array([x for x in range(1<<n) if x.bit_count()==n//2],dtype=np.int64)
    dim=len(states); ix=np.full(1<<n,-1,dtype=np.int64); ix[states]=np.arange(dim)
    row=[];col=[];val=[];diag=np.zeros(dim,dtype=np.int64)
    for p,q,j in case["edges"]:
        diff=((states>>p)^(states>>q))&1
        diag+=j*(1-2*diff)
        i=np.flatnonzero(diff)
        row.append(i);col.append(ix[states[i]^(1<<p)^(1<<q)])
        val.append(np.full(len(i),2*j,dtype=np.int64))
    row.append(np.arange(dim)); col.append(np.arange(dim));val.append(diag)
    h=csr_matrix((np.concatenate(val),(np.concatenate(row),np.concatenate(col))),shape=(dim,dim))
    h.sum_duplicates();h.eliminate_zeros()
    return h


def ground(case,kind):
    start=perf_counter(); h=sparse_h(case); assembly=perf_counter()-start
    t=perf_counter()
    if kind=="dense":
        w,v=la.eigh(h.toarray(),subset_by_index=(0,0),check_finite=False)
    else:
        w,v=eigsh(h.astype(float),k=1,which="SA",tol=1e-10,
                  v0=np.random.default_rng(20261222).standard_normal(h.shape[0]))
    solve=perf_counter()-t
    residual=float(la.norm(h@v[:,0]-float(w[0])*v[:,0]))
    assert residual<1e-6
    return dict(floor=float(w[0]),residual=residual,dimension=h.shape[0],
                nonzeros=h.nnz,assembly_seconds=assembly,
                solve_seconds=solve,end_to_end_seconds=assembly+solve)


def archived():
    panel=load(ADAPT/"panel.json")
    out=[]
    for case in panel:
        original=load(ADAPT/(case["id"]+".json"))
        expected=[original["moments"][f"s{s}"] for s in range(case["n"]//2+1)]
        a=kernel(case,"mag"); b=kernel(case,"spin")
        assert as_int_moments(a)==as_int_moments(b)==expected
        extra=None
        if case["id"] in ("fresh-n6-00","fresh-n8-00"):
            extra=exact_poly(case)
            assert extra["moments"]==expected
        r=dict(id=case["id"],n=case["n"],old_sha256=sha(ADAPT/(case["id"]+".json")),
               mag=a,spin=b,independent_poly=extra)
        out.append(r)
        print("Archive",case["id"],"exact",flush=True)
    save("archive-replay.json",out)


def freeze():
    rng=random.Random(2026122203); rows=[]
    for n,count in ((6,8),(8,8),(10,8),(12,4),(14,2)):
        pairs=sorted({tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)})
        for c in range(count):
            rows.append(dict(id=f"moment-n{n}-{c:02}",n=n,
                             edges=[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in pairs]))
    keys=[str(r["edges"]) for r in rows]
    old=load(STUDY/"panel.json")+load(ADAPT/"panel.json")
    assert len(set(keys))==30 and not set(keys)&{str(c["edges"]) for c in old}
    save("panel.json",rows);return rows


def execute(case,i):
    scale=case["n"]>10; reps=1 if scale else 3
    methods=["mag","spin","sparse"] if scale else list(METHODS)
    receipts={key:[] for key in methods}
    def dispatch(name):
        if name=="native":return native(case)
        if name in ("mag","spin"):return kernel(case,name)
        return ground(case,name)
    order=methods[i%len(methods):]+methods[:i%len(methods)]
    for rep in range(reps):
        for name in order: receipts[name].append(dispatch(name))
    expected=as_int_moments(receipts["mag"][0])
    for name in ("mag","spin","native"):
        for rec in receipts.get(name,[]): assert as_int_moments(rec)==expected
    for s,m in enumerate(expected):
        p=case["n"]//2-s
        assert m[0]==math.comb(case["n"],p)-(math.comb(case["n"],p-1) if p else 0)
        assert min(m)>=0
    poly=None
    if case["n"]<=8:
        poly=exact_poly(case);assert poly["moments"]==expected
    verified=audit(case,expected)
    floor=receipts["sparse"][0]["floor"]
    for method in ("sparse","dense"):
        for rec in receipts.get(method,[]):assert abs(rec["floor"]-floor)<1e-8
    med={name:dict(end_to_end_seconds=statistics.median(r["end_to_end_seconds"] for r in rec))
         for name,rec in receipts.items()}
    for name in ("mag","spin"):
        r=receipts[name]
        med[name]["internal_seconds"]=statistics.median(x["total_seconds"] for x in r)
        med[name]["assembly_seconds"]=statistics.median(sum(z["assembly_seconds"] for z in x["sectors"]) for x in r)
        med[name]["trace_seconds"]=statistics.median(sum(z["trace_seconds"] for z in x["sectors"]) for x in r)
    return dict(**case,method_order=order,repetitions=reps,receipts=receipts,medians=med,
                independent_poly=poly,intertwining=verified)


def summarize(rows):
    groups={}
    for n in (6,8,10,12,14):
        items=[r for r in rows if r["n"]==n]
        sums={}
        for method in items[0]["medians"]:
            sums[method]={k:sum(r["medians"][method][k] for r in items)
                          for k in items[0]["medians"][method]}
        faster=sum(min(r["medians"][name]["end_to_end_seconds"] for name in ("dense","sparse")
                       if name in r["medians"]) for r in items)
        groups[str(n)]=dict(count=len(items),sums=sums,fastest_ground_seconds=faster,
                            spin_vs_ground=sums["spin"]["end_to_end_seconds"]/faster,
                            mag_over_spin=sums["mag"]["internal_seconds"]/sums["spin"]["internal_seconds"],
                            native_over_spin=(sums["native"]["end_to_end_seconds"]/sums["spin"]["end_to_end_seconds"] if "native" in sums else None),
                            spin_dimensions=sum(sum(z["dimension"] for z in r["receipts"]["spin"][0]["sectors"]) for r in items),
                            mag_dimensions=sum(sum(z["dimension"] for z in r["receipts"]["mag"][0]["sectors"]) for r in items),
                            spin_nnz=sum(sum(z["nonzeros"] for z in r["receipts"]["spin"][0]["sectors"]) for r in items),
                            mag_nnz=sum(sum(z["nonzeros"] for z in r["receipts"]["mag"][0]["sectors"]) for r in items),
                            spin_mad=sum(sum(z["stats"]["multiply_adds"] for z in r["receipts"]["spin"][0]["sectors"]) for r in items),
                            mag_mad=sum(sum(z["stats"]["multiply_adds"] for z in r["receipts"]["mag"][0]["sectors"]) for r in items),
                            spin_fallback=sum(sum(z["stats"]["fallback"] for z in r["receipts"]["spin"][0]["sectors"]) for r in items),
                            mag_fallback=sum(sum(z["stats"]["fallback"] for z in r["receipts"]["mag"][0]["sectors"]) for r in items))
    ten=groups["10"]
    return dict(by_size=groups,cheaper_vs_mag=ten["mag_over_spin"]>=2,
                cheaper_vs_native=ten["native_over_spin"]>=2,
                practical_classical_hurdle=ten["spin_vs_ground"]<=1,
                columns_intertwined=sum(r["intertwining"]["columns_intertwined"] for r in rows),
                charpoly_cases=sum(r["independent_poly"] is not None for r in rows),
                exactness_gate=True)


def main():
    assert load(HERE/"build.json")["exe_sha256"]==sha(EXE)
    assert load(ADAPT/"verification.json")["passed"]
    assert sha(SC.EXE)==load(STUDY/"results.json")["engine_sha256"]
    save("controls.json",SC.controls())
    archived()
    panel=freeze()
    print("Frozen panel",sha(HERE/"panel.json"),flush=True)
    rows=[]
    for i,case in enumerate(panel):
        t=perf_counter(); r=execute(case,i)
        save(case["id"]+".json",r);rows.append(r)
        print(case["id"],round(perf_counter()-t,4),"s; medians",
              {key:round(v["end_to_end_seconds"],6) for key,v in r["medians"].items()},flush=True)
    report=dict(registration=REG,panel_sha256=sha(HERE/"panel.json"),
                archive_sha256=sha(HERE/"archive-replay.json"),exe_sha256=sha(EXE),
                summary=summarize(rows))
    save("results.json",report);print(json.dumps(report,indent=2),flush=True)


if __name__=="__main__":
    if sys.argv[1:]==["--prepare"]:prepare()
    else:main()
