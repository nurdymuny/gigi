"""Prospective RDM overlap lower-bound study."""
from fractions import Fraction as F
from pathlib import Path
from time import perf_counter
import json
import random
import sys
import cvxpy as cp

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
PREV=STUDY/"spin-constrained-bound-20261222"
sys.path.insert(0,str(PREV))
from exact import local_cuts,one_magnon,elementary
from lower import lower_study
from upper import upper_study
from reference import reference
from rdm_dual import solve
from controls import controls
sys.path.insert(0,str(STUDY))
from common import sha

REG="000cd070406ce87666a3f3465ef3d87bb503c14b"
OLD=("spin-adaptive-20261222","exact-spin-moments-20261222","permutation-cycle-20261222",
     "integrated-adaptive-20261222","spin-constrained-bound-20261222")
ARMS=("all","baseline","pair","overlap")


def load(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def save(name,obj):
    with (HERE/name).open("x",encoding="utf-8",newline="\n") as f:
        json.dump(obj,f,indent=1,allow_nan=False);f.write("\n")


def freeze():
    rng=random.Random(2026122207);rows=[]
    for n,count in ((8,4),(10,4),(12,4),(14,2),(16,2)):
        pairs=sorted({tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)})
        for c in range(count):
            rows.append(dict(id=f"rdm-n{n}-{c:02}",n=n,
                             edges=[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in pairs]))
    old=load(STUDY/"panel.json")+sum((load(STUDY/x/"panel.json") for x in OLD),[])
    keys=[str(x["edges"]) for x in rows]
    assert len(set(keys))==16 and not set(keys)&{str(x["edges"]) for x in old}
    save("panel.json",rows);return rows


def policy(case,prior,rdm,mag,anderson,upper):
    n=case["n"];k=n//2;r=prior["records"]
    def value(z):return F(z["lower"]) if z["lower"] is not None else elementary(case)
    global_base=max(elementary(case),*(F(x["lower"]) for x in anderson),value(r["global-plain"]),value(r["global-local"]))
    global_rdm=value(rdm["global-overlap"])
    easy={k:F(mag["W"]),k-1:F(mag["lower"])}
    seeds={k:F(mag["W"]),k-1:F(mag["upper"])}
    seeds.update({int(s):F(z["trial"]) for s,z in upper["sectors"].items()})
    out={}
    for name in ARMS:
        bounds={**easy}
        for s in range(k-1):
            b=max(global_base,value(r["spin-plain"][str(s)]),value(r["spin-local"][str(s)]))
            if name in ("pair","overlap"):b=max(b,global_rdm,value(rdm["pair"][str(s)]))
            if name=="overlap":b=max(b,value(rdm["overlap"][str(s)]))
            bounds[s]=None if name=="all" else b
        U=min(seeds.values());holder=min(seeds,key=lambda s:(seeds[s],s))
        active=set(seeds);excluded={};requests=[];prefixes={}
        order=sorted(range(k-1),key=lambda s:(seeds[s],s))
        def screen(round):
            if name=="all":return
            for s in sorted(active):
                L=bounds[s]
                if L is not None and L>U:
                    assert s!=holder
                    excluded[str(s)]=dict(lower=str(L),U=str(U),round=round);active.remove(s)
            assert active and holder in active
        screen(1)
        for size in (2,4,6):
            for s in order:
                if s not in active:continue
                z=F(upper["sectors"][str(s)]["prefix"][str(size)]["upper"])
                if z<U:U=z;holder=s
                requests.append(dict(s=s,r=size,U=str(U),holder=holder));prefixes[str(s)]=size
                screen(size)
        out[name]=dict(U=str(U),holder=holder,initial_U=str(min(seeds.values())),
                       lower_bounds={str(s):str(z) if z is not None else None for s,z in bounds.items()},
                       excluded=excluded,remaining=sorted(active),prefixes=prefixes,requests=requests,
                       lower_spin_exclusions=sum(int(s)<k-1 for s in excluded),
                       certified_spin=next(iter(active)) if len(active)==1 and name!="all" else None,
                       matrix_proxy=sum(2*z*z for z in prefixes.values()),prefix_columns=sum(z-1 for z in prefixes.values()))
    return dict(arms=out,global_base=str(global_base),global_rdm=str(global_rdm),upper_seeds={str(s):str(z) for s,z in seeds.items()})


def analyze(case):
    t=perf_counter();mag=one_magnon(case)
    q=perf_counter();cuts,anderson=local_cuts(case);local_seconds=perf_counter()-q
    q=perf_counter();prior=lower_study(case,cuts);prior_seconds=perf_counter()-q
    q=perf_counter();rdm={"global-overlap":solve(case,cuts,None,True),"pair":{},"overlap":{}}
    for s in range(case["n"]//2-1):
        for name,overlap in (("pair",False),("overlap",True)):
            rdm[name][str(s)]=solve(case,cuts,s,overlap)
            print("  RDM",case["id"],s,name,rdm[name][str(s)]["status"],
                  round(rdm[name][str(s)]["solve_seconds"],3),flush=True)
    rdm_seconds=perf_counter()-q
    upper=upper_study(case)
    result=policy(case,prior,rdm,mag,anderson,upper)
    ref=reference(case);floor=ref["floor"]
    for name,arm in result["arms"].items():
        error=float(F(arm["U"]))-floor;assert error>=-1e-7
        arm.update(error=abs(error),correct=abs(error)<=.05)
        if arm["certified_spin"] is not None and ref["spins"] is not None:
            assert arm["certified_spin"] in ref["spins"]
        if ref["sector_floors"] is not None:
            for s,L in arm["lower_bounds"].items():
                if L is not None:assert float(F(L))<=ref["sector_floors"][s]+1e-7
    return dict(**case,one_magnon=mag,local_cuts=cuts,anderson=anderson,
                local_seconds=local_seconds,prior_lower=prior,prior_seconds=prior_seconds,
                rdm=rdm,rdm_seconds=rdm_seconds,upper=upper,
                policies=result,reference=ref,wall_seconds=perf_counter()-t)


def summarize(rows):
    out={};gaps={}
    for name in ARMS:
        ps=[r["policies"]["arms"][name] for r in rows]
        out[name]=dict(certified_spins=sum(p["certified_spin"] is not None for p in ps),
                       lower_spin_exclusions=sum(p["lower_spin_exclusions"] for p in ps),
                       total_exclusions=sum(len(p["excluded"]) for p in ps),
                       correct=sum(p["correct"] for p in ps),max_error=max(p["error"] for p in ps),
                       matrix_proxy=sum(p["matrix_proxy"] for p in ps),prefix_columns=sum(p["prefix_columns"] for p in ps))
        if name=="all":continue
        gap=[]
        for r,p in zip(rows,ps):
            f=r["reference"]["sector_floors"]
            if f:
                gap.extend(f[str(s)]-float(F(p["lower_bounds"][str(s)])) for s in range(r["n"]//2-1))
        gaps[name]=sum(gap)/len(gap) if gap else None
    improved=0;overlap_gain=0;extra_base=0;extra_pair=0
    for r in rows:
        a=r["policies"]["arms"];k=r["n"]//2
        for s in range(k-1):
            L=F(a["overlap"]["lower_bounds"][str(s)])
            improved+=L>F(a["baseline"]["lower_bounds"][str(s)])
            overlap_gain+=L>F(a["pair"]["lower_bounds"][str(s)])
        for s in a["overlap"]["excluded"]:
            if int(s)<k-1:
                extra_base+=s not in a["baseline"]["excluded"]
                extra_pair+=s not in a["pair"]["excluded"]
    recs=[z for r in rows for z in [r["rdm"]["global-overlap"],*r["rdm"]["pair"].values(),*r["rdm"]["overlap"].values()]]
    return dict(cases=len(rows),arms=out,mean_gap=gaps,improved_vs_baseline=improved,improved_vs_pair=overlap_gain,
                extra_vs_baseline=extra_base,extra_vs_pair=extra_pair,dual_proposals=len(recs),
                dual_certified=sum(z["status"]=="certified" for z in recs),
                costs={**{k:sum(r[k] for r in rows) for k in ("local_seconds","prior_seconds","rdm_seconds","wall_seconds")},
                       "ground_seconds":sum(r["reference"]["ground_seconds"] for r in rows),
                       "one_magnon_seconds":sum(r["one_magnon"]["seconds"] for r in rows),
                       "upper_seconds":sum(r["upper"]["elapsed"] for r in rows),
                       "rdm_setup_seconds":sum(z["setup_seconds"] for z in recs),
                       "rdm_solve_seconds":sum(z["solve_seconds"] for z in recs),
                       "rdm_repair_seconds":sum(z.get("repair_seconds",0) for z in recs)})


def main():
    assert load(PREV/"verification.json")["passed"]
    ctl=controls();ctl["previous_verification_sha256"]=sha(PREV/"verification.json")
    ctl["solver"]={"cvxpy":cp.__version__,"installed":cp.installed_solvers()}
    save("controls.json",ctl)
    panel=freeze();print("Frozen panel",sha(HERE/"panel.json"),flush=True)
    rows=[]
    for case in panel:
        r=analyze(case);save(case["id"]+".json",r);rows.append(r)
        print(case["id"],round(r["wall_seconds"],3),"s",
              {name:(p["lower_spin_exclusions"],p["certified_spin"],round(p["error"],5)) for name,p in r["policies"]["arms"].items()},flush=True)
    primary=summarize(rows[:12]);scale=summarize(rows[12:])
    gap=primary["mean_gap"]
    result=dict(registration=REG,panel_sha256=sha(HERE/"panel.json"),primary=primary,scale=scale,
                primary_signal=primary["arms"]["overlap"]["certified_spins"]>=3 and primary["extra_vs_baseline"]>0,
                overlap_specific=primary["extra_vs_pair"]>0 or (gap["pair"]>0 and gap["overlap"]<=.9*gap["pair"]))
    save("results.json",result);print(json.dumps(result,indent=2),flush=True)


if __name__=="__main__":main()
