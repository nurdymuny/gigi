"""Fresh selective-overlap comparison, with original RDM code unchanged."""
from fractions import Fraction as F
from pathlib import Path
from time import perf_counter
import importlib.util
import json
import random
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
OLD = STUDY / "rdm-overlap-20261222"
sys.path.insert(0, str(OLD))
spec = importlib.util.spec_from_file_location("old_rdm_run", OLD / "run.py")
prior = importlib.util.module_from_spec(spec); spec.loader.exec_module(prior)
from selection import plan, compressed
from audit_selection import verify_plan, missing_control

REG = "c4b0eb89"
ARMS = ("pair", "full", "compressed", "full-demand", "selective")


def save(name, value):
    with (HERE / name).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=1, allow_nan=False); f.write("\n")


def freeze():
    rng = random.Random(2026122208); panel = []
    for n, count in ((8, 4), (10, 4), (12, 4), (14, 2), (16, 2)):
        edges = sorted({tuple(sorted((i, (i+d) % n))) for i in range(n) for d in (1, 2)})
        for j in range(count):
            panel.append(dict(id=f"sel-n{n}-{j:02}", n=n,
                              edges=[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in edges]))
    past = [prior.load(STUDY / "panel.json")] + [prior.load(STUDY / x / "panel.json") for x in (*prior.OLD, OLD.name)]
    keys = [repr(c["edges"]) for c in panel]
    assert len(set(keys)) == 16 and not set(keys) & {repr(c["edges"]) for p in past for c in p}
    save("panel.json", panel)
    return panel


def target_list(case, pair):
    return [s for s in pair["remaining"] if s < case["n"]//2-1 and s != pair["holder"]]


def demand(case, pair, proposals, targets):
    U = F(pair["U"]); bounds = {str(s): F(v) for s,v in pair["lower_bounds"].items()}
    excluded = dict(pair["excluded"])
    for s in targets:
        k = str(s); r = proposals[k]
        if r["status"] == "certified":
            bounds[k] = max(bounds[k], F(r["lower"]))
        if bounds[k] > U:
            excluded[k] = dict(lower=str(bounds[k]), U=str(U), round="target")
    remaining = [s for s in range(case["n"]//2+1) if str(s) not in excluded]
    assert pair["holder"] in remaining
    return dict(U=str(U), holder=pair["holder"], lower_bounds={k:str(v) for k,v in bounds.items()},
                excluded=excluded, remaining=remaining,
                certified_spin=remaining[0] if len(remaining)==1 else None,
                lower_spin_exclusions=sum(int(s)<case["n"]//2-1 for s in excluded))


def cost(record):
    return sum(record.get(k,0) for k in ("setup_seconds","solve_seconds","repair_seconds"))


def analyze(case, i):
    start = perf_counter(); n = case["n"]; spins=list(range(n//2-1))
    if i%2: spins.reverse()
    t=perf_counter(); selected=plan(n); plan_seconds=perf_counter()-t
    paths=verify_plan(n,selected)
    mag=prior.one_magnon(case)
    t=perf_counter(); cuts,anderson=prior.local_cuts(case); local_seconds=perf_counter()-t
    t=perf_counter(); corr=prior.lower_study(case,cuts); prior_seconds=perf_counter()-t
    rdm={"global-overlap":prior.solve(case,cuts,None,True),"pair":{}}
    for s in spins:
        rdm["pair"][str(s)]=prior.solve(case,cuts,s,False)
    upper=prior.upper_study(case)
    # Prior policy's pair arm ignores the overlap dictionary. Supply its
    # pair records for that unused slot to keep the frozen policy unchanged.
    pair=prior.policy(case,corr,{**rdm,"overlap":rdm["pair"]},mag,anderson,upper)["arms"]["pair"]
    targets=target_list(case,pair)
    save(case["id"]+"-targets.json",dict(id=case["id"],U=pair["U"],holder=pair["holder"],
                                          remaining=pair["remaining"],targets=targets))
    comp={}; full={}
    for s in spins:
        if s in targets:
            comp[str(s)]=compressed(case,cuts,s,selected["kept"])
    selective=demand(case,pair,comp,targets)

    def all_full():
        for s in spins: full[str(s)]=prior.solve(case,cuts,s,True)

    def rest_comp():
        for s in spins:
            if s not in targets:
                comp[str(s)]=compressed(case,cuts,s,selected["kept"])

    if i%2: rest_comp(); all_full()
    else: all_full(); rest_comp()
    fpol=prior.policy(case,corr,{**rdm,"overlap":full},mag,anderson,upper)
    cpol=prior.policy(case,corr,{**rdm,"overlap":comp},mag,anderson,upper)
    fdemand=demand(case,pair,full,targets)
    arms=dict(pair=pair,full=fpol["arms"]["overlap"],compressed=cpol["arms"]["overlap"],
              selective=selective, **{"full-demand":fdemand})
    ref=prior.reference(case)
    for a in arms.values():
        a["error"]=abs(float(F(a["U"]))-ref["floor"]); a["correct"]=a["error"]<=.05
    # Provide the exact old-format policies for independent replay.
    for r in (fpol,cpol):
        for a in r["arms"].values():
            a["error"]=abs(float(F(a["U"]))-ref["floor"]); a["correct"]=a["error"]<=.05
    common=cost(rdm["global-overlap"])+sum(map(cost,rdm["pair"].values()))
    incremental=dict(pair=0.,full=sum(map(cost,full.values())),
                     compressed=plan_seconds+sum(map(cost,comp.values())),
                     selective=plan_seconds+sum(cost(comp[str(s)]) for s in targets),
                     **{"full-demand":sum(cost(full[str(s)]) for s in targets)})
    return dict(**case,local_cuts=cuts,anderson=anderson,one_magnon=mag,prior_lower=corr,
                rdm={**rdm,"overlap":full,"compressed":comp},upper=upper,reference=ref,
                plan=selected,paths=paths,targets=targets,policies=fpol,compressed_policy=cpol,
                arms=arms,costs=dict(common=common,incremental=incremental,plan_seconds=plan_seconds,
                                     local_seconds=local_seconds,prior_seconds=prior_seconds,
                                     upper_seconds=upper["elapsed"],easy_seconds=mag["seconds"],ground_seconds=ref["ground_seconds"],
                                     wall_seconds=perf_counter()-start))


def summarize(rows):
    out={}; gaps={}
    for name in ARMS:
        a=[r["arms"][name] for r in rows]
        out[name]=dict(unique=sum(z["certified_spin"] is not None for z in a),
                       lower_exclusions=sum(z["lower_spin_exclusions"] for z in a),
                       all_exclusions=sum(len(z["excluded"]) for z in a),
                       energy_within=sum(z["correct"] for z in a),
                       incremental_seconds=sum(r["costs"]["incremental"][name] for r in rows),
                       total_seconds=sum(r["costs"]["common"]+r["costs"]["incremental"][name] for r in rows))
        g=[r["reference"]["sector_floors"][s]-float(F(v)) for r in rows if r["reference"]["sector_floors"] is not None
           for s,v in r["arms"][name]["lower_bounds"].items() if int(s)<r["n"]//2-1]
        gaps[name]=sum(g)/len(g) if g else None
    def labels(name): return {(r["id"],r["arms"][name]["certified_spin"]) for r in rows if r["arms"][name]["certified_spin"] is not None}
    def decisions(name): return {(r["id"],int(s)) for r in rows for s in r["arms"][name]["excluded"] if int(s)<r["n"]//2-1}
    lost_l=sorted(labels("full")-labels("selective")); lost_d=sorted(decisions("full")-decisions("selective"))
    gained_l=sorted(labels("selective")-labels("full")); gained_d=sorted(decisions("selective")-decisions("full"))
    new_full=sorted(decisions("full")-decisions("pair"))
    targets=sum(len(r["targets"]) for r in rows)
    d=dict(targets=targets,sectors=sum(r["n"]//2-1 for r in rows),arms=out,
           mean_gap=gaps,lost_labels=lost_l,lost_exclusions=lost_d,gained_labels=gained_l,gained_exclusions=gained_d,
           full_new_vs_pair=new_full,
           demand_equivalent=all(r["arms"]["full"]["remaining"]==r["arms"]["full-demand"]["remaining"] and
                                 r["arms"]["compressed"]["remaining"]==r["arms"]["selective"]["remaining"] and
                                 len({a["U"] for a in r["arms"].values()})==1 for r in rows),
           common_seconds=sum(r["costs"]["common"] for r in rows),
           shared_other={k:sum(r["costs"][k] for r in rows) for k in ("local_seconds","prior_seconds","upper_seconds","easy_seconds","ground_seconds")},
           full_eq=sum(r["plan"]["full_equalities"]*(r["n"]//2-1) for r in rows),
           compressed_eq=sum(r["plan"]["kept_equalities"]*(r["n"]//2-1) for r in rows),
           demand_eq=sum(r["plan"]["full_equalities"]*len(r["targets"]) for r in rows),
           selective_eq=sum(r["plan"]["kept_equalities"]*len(r["targets"]) for r in rows))
    d.update(retention=not(lost_l or lost_d),nonvacuous=out["full"]["unique"]>0 and targets>0,
             cost_full=out["selective"]["total_seconds"]<=.75*out["full"]["total_seconds"],
             cost_demand=(out["selective"]["total_seconds"]<=.85*out["full-demand"]["total_seconds"]) if targets else None)
    return d


def main():
    assert prior.load(OLD/"verification.json")["passed"]
    ctl=prior.controls(); p=plan(8); ctl["deleted_edge"]=missing_control(p);ctl["omitted_paths"]=verify_plan(8,p)
    ctl["previous_verification_sha256"]=prior.sha(OLD/"verification.json")
    save("controls.json",ctl)
    panel=freeze(); print("Panel",prior.sha(HERE/"panel.json"),flush=True); rows=[]
    for i,c in enumerate(panel):
        r=analyze(c,i);save(c["id"]+".json",r);rows.append(r)
        print(c["id"],"targets",r["targets"],"eq",r["plan"]["full_equalities"],r["plan"]["kept_equalities"],
              {k:(r["arms"][k]["certified_spin"],r["arms"][k]["lower_spin_exclusions"],round(v,3)) for k,v in r["costs"]["incremental"].items()},flush=True)
    result=dict(registration=REG,panel_sha256=prior.sha(HERE/"panel.json"),
                primary=summarize(rows[:12]),scale=summarize(rows[12:]))
    save("results.json",result);print(json.dumps(result,indent=1),flush=True)


if __name__=="__main__": main()
