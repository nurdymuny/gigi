"""Bounded final larger-window proposals; no new panel and no retries."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from time import perf_counter
import hashlib
import json
import subprocess
import sys

import model
import audit8
import numpy as np
import sympy as sp
from rdm_maps import maps, pair_operator, observables, lift
from audit_maps import ladder, pair
from audit_selection import missing_control
from controls import partial
from reference import reference

HERE=Path(__file__).resolve().parent;OLD=HERE.parent/"selective-overlap-20261222"
IDS=("sel-n14-00","sel-n14-01","sel-n16-00","sel-n16-01")
EXPECTED=((0,2),(0,2,3),(0,2,3,4),(1,2))


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding="utf-8"))
def save(name,obj):
    path=HERE/name;tmp=path.with_suffix(path.suffix+".partial")
    assert not path.exists()
    with tmp.open("x",encoding="utf-8",newline="\n") as f:json.dump(obj,f,indent=1,allow_nan=False);f.write("\n")
    tmp.rename(path)


def inputs():
    expected={name:h for h,name in (l.split("  ",1) for l in (OLD/"SHA256SUMS").read_text().splitlines())}
    names=["verification.json","results.json"]+[name for case in IDS for name in (case+".json",case+"-targets.json")]
    hashes={name:sha(OLD/name) for name in names};assert all(hashes[name]==expected[name] for name in names)
    assert read(OLD/"verification.json")["passed"]
    cases=[]
    for name,expected_spins in zip(IDS,EXPECTED):
        r=read(OLD/(name+".json"));a=r["arms"]["selective"]
        target=[s for s in a["remaining"] if s!=a["holder"] and s<r["n"]//2-1]
        assert tuple(target)==expected_spins and r["targets"]==target and a["certified_spin"] is None
        cases.append(dict(id=name,n=r["n"],targets=target,U=a["U"],holder=a["holder"],remaining=a["remaining"]))
    return dict(previous_manifest_sha256=sha(OLD/"SHA256SUMS"),hashes=hashes,cases=cases)


def controls():
    map_checks=0
    for p,m in enumerate(maps(8)):
        W,q,den=ladder(8,p)
        assert den==m.den and q==m.weights and all(np.array_equal(x,y) for x,y in zip(W,m.W))
        for O in (pair(8,0,7),pair(8,2,4),np.eye(256,dtype=np.int64),audit8.lift8((0,1,2,3,4,5),3)):
            r,d=audit8.residual(O,p);assert d==m.den and np.array_equal(r,m.adjoint(O));map_checks+=1
    v=np.zeros(256,dtype=np.int64)
    for bits in product((0,1),repeat=4):v[sum(1<<(2*i+x) for i,x in enumerate(bits))]=(-1)**sum(bits)
    B=sp.Matrix(audit8.basis(8,4).tolist());rhs=sp.Matrix(v.tolist());coef=B.gauss_jordan_solve(rhs)[0]
    assert B*coef==rhs and int(v@v)==16
    rho=np.outer(v,v).astype(object);assert np.trace(rho)==16
    checked={};proposals={}
    for n in (14,16):
        p=model.plan(n);proof=audit8.verify_plan(n,p);win=p["windows"];count=0
        assert 4 in model.allowed(n,0)
        for a,b,L in p["full"]:
            left=partial(rho,8,tuple(win[a].index(x) for x in L));right=partial(rho,8,tuple(win[b].index(x) for x in L))
            assert np.array_equal(left,right);count+=1
        checked[str(n)]=count;proposals[str(n)]=dict(plan=p,paths=proof,deleted_edge=missing_control(p))
    return dict(map_checks=map_checks,physical_trace="1",physical_singlet=True,consistent_overlap_pairs=checked,plans=proposals)


def worker(case_id,spin):
    case=read(OLD/(case_id+".json"))
    cert=model.solve(case,case["local_cuts"],spin)
    save(f"{case_id}-s{spin}-dual.json",cert)


def clean(text):
    if isinstance(text,bytes):text=text.decode("utf-8",errors="replace")
    return (text or "").replace(str(HERE.parent),"<study>").replace(str(HERE.parent).replace("\\","/"),"<study>")


def main():
    ledger=inputs();save("inputs.json",ledger)
    ctl=controls();save("controls.json",ctl)
    print("Controls passed; windows",{k:(z["plan"]["full_equalities"],z["plan"]["kept_equalities"]) for k,z in ctl["plans"].items()},flush=True)
    start=perf_counter();rows=[]
    for spec in ledger["cases"]:
        name=spec["id"];r=read(OLD/(name+".json"));base=r["arms"]["selective"]
        bounds={s:F(x) for s,x in base["lower_bounds"].items()};U=F(base["U"]);extra=[];records=[]
        for s in spec["targets"]:
            filename=f"{name}-s{s}-dual.json";elapsed=perf_counter()-start;seconds=min(45.,600.-elapsed)
            tick=perf_counter();tmp=HERE/(filename+".partial")
            if seconds<=0:
                a=dict(spin=s,status="phase_budget",seconds=0.,lower=None)
            else:
                try:
                    proc=subprocess.run([sys.executable,"-u",str(HERE/"run.py"),"--worker",name,str(s)],
                                        cwd=HERE,capture_output=True,timeout=seconds)
                    if proc.returncode==0 and (HERE/filename).exists():
                        result=read(HERE/filename);a=dict(spin=s,status=result["status"],lower=result["lower"],file=filename,sha256=sha(HERE/filename))
                    else:a=dict(spin=s,status="worker_failed",lower=None,returncode=proc.returncode)
                    a.update(stdout=clean(proc.stdout),stderr=clean(proc.stderr))
                except subprocess.TimeoutExpired as e:
                    a=dict(spin=s,status="timeout",lower=None,stdout=clean(e.stdout),stderr=clean(e.stderr))
                a["seconds"]=perf_counter()-tick
            if tmp.exists():a["partial_file"]=tmp.name;a["partial_sha256"]=sha(tmp)
            if a["status"]=="certified":
                bounds[str(s)]=max(bounds[str(s)],F(a["lower"]))
                if bounds[str(s)]>U:extra.append(s)
            records.append(a);save(f"{name}-s{s}-attempt.json",a)
            print(name,s,a["status"],round(a["seconds"],2),"excluded",s in extra,flush=True)
        remain=[s for s in base["remaining"] if s not in extra];assert spec["holder"] in remain
        # Classical rerun comes after target decisions; it cannot feed back.
        t=perf_counter();ref=reference(r);ref_wall=perf_counter()-t
        assert abs(ref["floor"]-r["reference"]["floor"])<1e-7 and ref["spins"]==r["reference"]["spins"]
        cost=r["costs"];old_total=cost["common"]+cost["incremental"]["selective"]+sum(cost[k] for k in ("local_seconds","prior_seconds","upper_seconds","easy_seconds"))
        row=dict(id=name,targets=spec["targets"],prior_remaining=base["remaining"],remaining=remain,holder=spec["holder"],U=str(U),
                 bounds={s:str(x) for s,x in bounds.items()},extra=extra,certified_spin=remain[0] if len(remain)==1 else None,
                 improved=sum(bounds[str(s)]>F(base["lower_bounds"][str(s)]) for s in spec["targets"]),
                 previous_pipeline_seconds=old_total,worker_seconds=sum(a["seconds"] for a in records),
                 previous_ground_seconds=r["reference"]["ground_seconds"],classical=ref,classical_wall_seconds=ref_wall,
                 upper_error=abs(float(U)-ref["floor"]),attempt_status=[a["status"] for a in records])
        save(name+"-summary.json",row);rows.append(row)
    old=sum(r["previous_pipeline_seconds"] for r in rows);new=sum(r["worker_seconds"] for r in rows)
    direct=sum(r["classical_wall_seconds"] for r in rows);original=sum(r["previous_ground_seconds"] for r in rows)
    unique=sum(r["certified_spin"] is not None for r in rows);excluded=sum(len(r["extra"]) for r in rows)
    results=dict(registration="07f0e678",inputs_sha256=sha(HERE/"inputs.json"),rows=rows,unique=unique,extra_exclusions=excluded,
                 improved=sum(r["improved"] for r in rows),mathematical_gate=unique>=2 and excluded>=1,
                 old_pipeline_seconds=old,added_worker_seconds=new,combined_seconds=old+new,previous_ground_seconds=original,
                 new_classical_wall_seconds=direct,runtime_gate=old+new<direct,phase_wall_seconds=perf_counter()-start,stop=True)
    save("results.json",results);print(json.dumps({k:v for k,v in results.items() if k!="rows"},indent=1),flush=True)


if __name__=="__main__":
    if len(sys.argv)==4 and sys.argv[1]=="--worker":worker(sys.argv[2],int(sys.argv[3]))
    else:assert len(sys.argv)==1;main()
