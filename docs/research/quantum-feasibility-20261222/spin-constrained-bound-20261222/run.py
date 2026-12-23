"""Frozen spin-sector lower-bound experiment."""
from fractions import Fraction as F
from pathlib import Path
from time import perf_counter
import json
import random
import sys

import numpy as np
import cvxpy as cp
from exact import HERE,STUDY,local_cuts,one_magnon,elementary,pd_minors,local_floor
from lower import lower_study
from upper import upper_study,RUNGS
from reference import reference
sys.path.insert(0,str(STUDY))
import screens as SC
from common import sha

REG="83405b08c74ce1f9a4a461cd68a0ee4cf40f7c43"
ARMS=("all","global-local","spin","spin-local")
OLD=("spin-adaptive-20261222","exact-spin-moments-20261222","permutation-cycle-20261222","integrated-adaptive-20261222")


def load(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def save(name,obj):
    with (HERE/name).open("x",encoding="utf-8",newline="\n") as f:
        json.dump(obj,f,indent=1,allow_nan=False);f.write("\n")


def controls():
    sing=np.array([[3,-3],[-3,3]])
    trip=np.array([[3,1],[1,3]])
    assert np.linalg.eigvalsh(sing)[0]==0 and sing.sum()==0 and np.all(sing@np.ones(2)==0)
    assert np.linalg.eigvalsh(trip)[0]>=0 and trip.sum()==8
    assert pd_minors([[2,1],[1,2]]) is not None and pd_minors([[0,1],[1,0]]) is None
    c=dict(n=4,edges=[[0,1,2],[1,2,2],[0,2,-1],[2,3,1]])
    mag=one_magnon(c);assert int(mag["restricted"][-1])==0
    local=local_floor([0,1],[(0,1,1)])
    assert -3.00001<float(F(local["lower_num"],local["lower_den"]))<-3
    assert not F(1)>F(1)
    return dict(singlet_X=sing.tolist(),triplet_X=trip.tolist(),mutated_dual_refused=True,
                extra_zero_one_magnon=mag,local_singlet=local,strict_tie_refused=True,original=SC.controls(),
                solver_versions={"cvxpy":cp.__version__,"solvers":cp.installed_solvers()})


def freeze():
    rng=random.Random(2026122206);rows=[]
    for n,count in ((8,4),(10,4),(12,4),(14,4),(16,2),(18,2)):
        pairs=sorted({tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)})
        for c in range(count):
            rows.append(dict(id=f"spin-bound-n{n}-{c:02}",n=n,
                             edges=[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in pairs]))
    old=load(STUDY/"panel.json")+sum((load(STUDY/x/"panel.json") for x in OLD),[])
    keys=[str(x["edges"]) for x in rows]
    assert len(set(keys))==20 and not set(keys)&{str(x["edges"]) for x in old}
    save("panel.json",rows);return rows


def selection(case,low,upper,mag,anderson):
    n=case["n"];k=n//2;records=low["records"]
    def val(r):return F(r["lower"]) if r["lower"] is not None else elementary(case)
    global_bound=max(elementary(case),*(F(x["lower"]) for x in anderson),
                     val(records["global-plain"]),val(records["global-local"]))
    easy={k:F(mag["W"]),k-1:F(mag["lower"])}
    up0={k:F(mag["W"]),k-1:F(mag["upper"])}
    up0.update({int(s):F(r["trial"]) for s,r in upper["sectors"].items()})
    per={}
    for name in ARMS:
        if name=="all":lb={**easy,**{s:None for s in range(k-1)}}
        elif name=="global-local":lb={**easy,**{s:global_bound for s in range(k-1)}}
        else:
            lb={**easy,**{s:max(global_bound,val(records["spin-plain"][str(s)])) for s in range(k-1)}}
            if name=="spin-local":
                lb.update({s:max(lb[s],val(records["spin-local"][str(s)])) for s in range(k-1)})
        U=min(up0.values());holder=min(up0,key=lambda s:(up0[s],s))
        active=set(up0);excluded={};prefixes={};history=[]
        order=sorted(range(k-1),key=lambda s:(up0[s],s))
        def screen(r):
            if name=="all":return
            for s in sorted(active):
                if lb[s] is not None and lb[s]>U:
                    assert s!=holder
                    active.remove(s);excluded[str(s)]=dict(lower=str(lb[s]),U=str(U),round=r)
            assert active and holder in active
        screen(1)
        for r in RUNGS[1:]:
            for s in order:
                if s not in active:continue
                z=F(upper["sectors"][str(s)]["prefix"][str(r)]["upper"])
                if z<U:U=z;holder=s
                history.append(dict(s=s,r=r,U=str(U),holder=holder))
                prefixes[str(s)]=r;screen(r)
        lo={str(s):str(x) if x is not None else None for s,x in lb.items()}
        per[name]=dict(lower_bounds=lo,initial_U=str(min(up0.values())),U=str(U),holder=holder,
                       remaining=sorted(active),excluded=excluded,prefixes=prefixes,
                       requests=history,certified_spin=next(iter(active)) if len(active)==1 and name!="all" else None,
                       lower_spin_exclusions=sum(int(s)<k-1 for s in excluded),
                       matrix_proxy=sum(2*r*r for r in prefixes.values()),
                       requested_prefix_columns=sum(r-1 for r in prefixes.values()))
    return dict(global_lower=str(global_bound),upper_seeds={str(s):str(u) for s,u in up0.items()},arms=per)


def analyze(case):
    t=perf_counter();mag=one_magnon(case)
    x=perf_counter();cuts,anderson=local_cuts(case);local_seconds=perf_counter()-x
    x=perf_counter();low=lower_study(case,cuts);lower_seconds=perf_counter()-x
    upper=upper_study(case)
    policies=selection(case,low,upper,mag,anderson)
    ref=reference(case);floor=ref["floor"]
    for name,r in policies["arms"].items():
        err=float(F(r["U"]))-floor;assert err>=-1e-7
        r.update(error=abs(err),correct=abs(err)<=.05)
        if r["certified_spin"] is not None and ref["spins"] is not None:
            assert r["certified_spin"] in ref["spins"]
        if ref["sector_floors"] is not None:
            for s,L in r["lower_bounds"].items():
                if L is not None:assert float(F(L))<=ref["sector_floors"][s]+1e-7
    return dict(**case,one_magnon=mag,local_cuts=cuts,anderson=anderson,local_seconds=local_seconds,
                lower=low,lower_seconds=lower_seconds,upper=upper,policies=policies,reference=ref,
                wall_seconds=perf_counter()-t)


def summarize(rows):
    arms={}
    for name in ARMS:
        ps=[r["policies"]["arms"][name] for r in rows]
        arms[name]=dict(certified_spins=sum(p["certified_spin"] is not None for p in ps),
                        lower_spin_exclusions=sum(p["lower_spin_exclusions"] for p in ps),
                        total_exclusions=sum(len(p["excluded"]) for p in ps),
                        matrix_proxy=sum(p["matrix_proxy"] for p in ps),prefix_columns=sum(p["requested_prefix_columns"] for p in ps),
                        correct=sum(p["correct"] for p in ps),max_error=max(p["error"] for p in ps),
                        later_lower_exclusions=sum(int(s)<r["n"]//2-1 and x["round"]>1 for r,p in zip(rows,ps) for s,x in p["excluded"].items()))
    def records(r):
        for name,z in r["lower"]["records"].items():
            if name.startswith("global"):yield z
            else:yield from z.values()
    allcert=[z for r in rows for z in records(r)]
    truth=[]
    for r in rows:
        floors=r["reference"]["sector_floors"]
        if floors:
            for s in range(r["n"]//2-1):
                truth.append({name:floors[str(s)]-float(F(r["policies"]["arms"][name]["lower_bounds"][str(s)]))
                              for name in ("global-local","spin","spin-local")})
    improvements=sum(F(r["policies"]["arms"]["spin-local"]["lower_bounds"][str(s)])>F(r["policies"]["arms"]["global-local"]["lower_bounds"][str(s)])
                     for r in rows for s in range(r["n"]//2-1))
    return dict(cases=len(rows),arms=arms,strictly_improved_lower_spin_bounds=improvements,
                mean_gap={k:sum(z[k] for z in truth)/len(truth) for k in truth[0]} if truth else None,
                gap_cases=len(truth),dual_proposals=len(allcert),dual_certified=sum(z["status"]=="certified" for z in allcert),
                max_repair_loss=max(float(F(z["repair_energy_loss"])) for z in allcert if z["status"]=="certified"),
                costs={**{k:sum(r[k] for r in rows) for k in ("local_seconds","lower_seconds","wall_seconds")},
                       "one_magnon_seconds":sum(r["one_magnon"]["seconds"] for r in rows),
                       "upper_reference_seconds":sum(r["upper"]["elapsed"] for r in rows),
                       "ground_seconds":sum(r["reference"]["ground_seconds"] for r in rows),
                       "optimizer_seconds":sum(z["solve_seconds"] for z in allcert),
                       "exact_repair_seconds":sum(z.get("repair_seconds",0) for z in allcert)})


def main():
    assert all(load(STUDY/x/"verification.json")["passed"] for x in OLD)
    save("controls.json",controls())
    panel=freeze();print("Frozen panel",sha(HERE/"panel.json"),flush=True)
    rows=[]
    for case in panel:
        r=analyze(case);save(case["id"]+".json",r);rows.append(r)
        print(case["id"],round(r["wall_seconds"],3),"s spin",r["reference"]["spins"],
              {name:(p["lower_spin_exclusions"],p["certified_spin"],round(p["error"],5)) for name,p in r["policies"]["arms"].items()},flush=True)
    primary=summarize(rows[:16]);larger=summarize(rows[16:])
    new=0
    for r in rows[:16]:
        a=r["policies"]["arms"];new+=sum(int(s)<r["n"]//2-1 for s in set(a["spin-local"]["excluded"])-set(a["global-local"]["excluded"]))
    result=dict(registration=REG,panel_sha256=sha(HERE/"panel.json"),primary=primary,scale=larger,
                extra_lower_spin_exclusions=new,
                primary_signal=primary["arms"]["spin-local"]["certified_spins"]>=4 and new>0)
    save("results.json",result);print(json.dumps(result,indent=2),flush=True)


if __name__=="__main__":main()
