"""Reconstruct physical duals, exact upper witnesses, and demand decisions."""
from fractions import Fraction as F
from pathlib import Path
import importlib.util
import json
import math
import random
import sys

HERE=Path(__file__).resolve().parent; STUDY=HERE.parent
OLD=STUDY/"rdm-overlap-20261222"; BASE=STUDY/"spin-constrained-bound-20261222"
sys.path[:0]=[str(OLD),str(BASE),str(STUDY)]
spec=importlib.util.spec_from_file_location("rdm_verify_original",OLD/"verify.py")
v=importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
from audit_selection import verify_plan, padded_audit, missing_control, edges, path
from audit_maps import matching_overlaps, windows
from audit_rdm import audit
from common import sha


def load(p): return json.loads(p.read_text(encoding="utf-8"))
def close(a,b): assert math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12), (a,b)
def serial(x): return json.loads(json.dumps(x))


def check_case(case,row,counts):
    n=case["n"]; k=n//2
    assert all(row[x]==value for x,value in case.items())
    certified_paths=verify_plan(n,row["plan"])
    assert row["paths"]==serial(certified_paths); counts["omitted_paths"]+=len(certified_paths)
    counts["local_cuts"]+=v.all_cuts(row)
    counts["magnon_roots"]+=v.verify_magnon(case,row["one_magnon"])
    old={}
    for key,r in row["prior_lower"]["records"].items():
        cuts=row["local_cuts"] if key.endswith("local") else []
        if key.startswith("global"):
            old[key]=v.verify_dual(case,r,cuts,None);counts["prior_duals"]+=old[key] is not None
        else:
            old[key]={s:v.verify_dual(case,a,cuts,int(s)) for s,a in r.items()}
            counts["prior_duals"]+=sum(z is not None for z in old[key].values())
    lower={}; cuts=row["local_cuts"]
    for role,r in row["rdm"].items():
        if role=="global-overlap":
            assert r["spin"] is None and r["overlap"]
            L,b=audit(case,cuts,r);lower[role]=L
            counts["rdm_duals"]+=L is not None;counts["psd_blocks"]+=b
        else:
            assert set(r)=={str(s) for s in range(k-1)}
            lower[role]={}
            for s,a in r.items():
                assert a["spin"]==int(s) and a["overlap"]==(role!="pair")
                L,b=padded_audit(case,cuts,a,row["plan"]) if role=="compressed" else audit(case,cuts,a)
                lower[role][s]=L;counts["rdm_duals"]+=L is not None;counts["psd_blocks"]+=b
                counts["compressed_duals"]+=role=="compressed" and L is not None
    counts["upper_witnesses"]+=v.verify_upper(case,row["upper"])
    polys=v.PV.polynomials(case) if n<=10 else None
    for group in (lower,old):
        for vals in group.values():
            if polys is not None:
                if isinstance(vals,dict):
                    for s,L in vals.items():
                        if L is not None:assert v.PV.all_at_least(polys[int(s)],L)
                elif vals is not None: assert all(v.PV.all_at_least(p,vals) for p in polys)
    if polys is not None: counts["exact_sector_spectra"]+=len(polys)
    original={key:z for key,z in lower.items() if key!="compressed"}
    counts["exclusions"]+=v.verify_policies(row,old,original,polys)
    comp={**original,"overlap":lower["compressed"]}
    counts["exclusions"]+=v.verify_policies({**row,"policies":row["compressed_policy"]},old,comp,polys)
    arms=row["arms"]; pair=arms["pair"]
    assert pair==row["policies"]["arms"]["pair"]==row["compressed_policy"]["arms"]["pair"]
    assert arms["full"]==row["policies"]["arms"]["overlap"]
    assert arms["compressed"]==row["compressed_policy"]["arms"]["overlap"]
    U=F(pair["U"]); holder=pair["holder"]
    target=[s for s in range(k-1) if str(s) not in pair["excluded"] and s!=holder]
    assert row["targets"]==target
    assert load(HERE/(case["id"]+"-targets.json"))==dict(id=case["id"],U=str(U),holder=holder,remaining=pair["remaining"],targets=target)
    counts["targets"]+=len(target)
    for name,role,allname in (("full-demand","overlap","full"),("selective","compressed","compressed")):
        a=arms[name];certs={s:F(x) for s,x in pair["lower_bounds"].items()};ex=dict(pair["excluded"])
        for s in target:
            t=str(s); f=lower[role][t]
            if f is not None: certs[t]=max(certs[t],f)
            if certs[t]>U:
                ex[t]=dict(lower=str(certs[t]),U=str(U),round="target")
                if polys is not None:assert v.PV.all_at_least(polys[s],certs[t])
        remaining=[s for s in range(k+1) if str(s) not in ex]
        assert holder in remaining and a["U"]==str(U) and a["holder"]==holder
        assert a["lower_bounds"]=={s:str(x) for s,x in certs.items()} and a["excluded"]==ex
        assert a["remaining"]==remaining and a["certified_spin"]==(remaining[0] if len(remaining)==1 else None)
        assert a["lower_spin_exclusions"]==sum(int(s)<k-1 for s in ex)
        assert F(arms[allname]["U"])==U and remaining==arms[allname]["remaining"]
        counts["exclusions"]+=len(ex)
        err=abs(float(U)-row["reference"]["floor"]);close(a["error"],err);assert a["correct"]==(err<=.05)
        if len(remaining)==1 and row["reference"]["spins"] is not None: assert remaining[0] in row["reference"]["spins"]
    ref=row["reference"]["sector_floors"]
    if ref:
        for a in arms.values():
            for s,L in a["lower_bounds"].items(): assert float(F(L))<=ref[s]+1e-7
    def secs(a):
        vals=[a.get(t,0) for t in ("setup_seconds","solve_seconds","repair_seconds")]
        assert all(math.isfinite(x) and x>=0 for x in vals);return sum(vals)
    r=row["rdm"]; c=row["costs"];p=c["plan_seconds"];assert p>=0
    close(c["common"],secs(r["global-overlap"])+sum(map(secs,r["pair"].values())))
    expected={"pair":0,"full":sum(map(secs,r["overlap"].values())),"compressed":p+sum(map(secs,r["compressed"].values())),
              "full-demand":sum(secs(r["overlap"][str(s)]) for s in target),"selective":p+sum(secs(r["compressed"][str(s)]) for s in target)}
    for name,x in expected.items():close(c["incremental"][name],x)


def check_summary(rows,summary):
    labels={};decisions={}
    for name,a in summary["arms"].items():
        labels[name]={(r["id"],r["arms"][name]["certified_spin"]) for r in rows if r["arms"][name]["certified_spin"] is not None}
        decisions[name]={(r["id"],int(s)) for r in rows for s in r["arms"][name]["excluded"] if int(s)<r["n"]//2-1}
        assert a["unique"]==len(labels[name]) and a["lower_exclusions"]==len(decisions[name])
        assert a["all_exclusions"]==sum(len(r["arms"][name]["excluded"]) for r in rows)
        assert a["energy_within"]==sum(r["arms"][name]["correct"] for r in rows)
        close(a["incremental_seconds"],sum(r["costs"]["incremental"][name] for r in rows))
        close(a["total_seconds"],a["incremental_seconds"]+sum(r["costs"]["common"] for r in rows))
        g=[]
        for row in rows:
            ref=row["reference"]["sector_floors"]
            if ref is not None:
                for s in range(row["n"]//2-1):g.append(ref[str(s)]-float(F(row["arms"][name]["lower_bounds"][str(s)])))
        if g:close(summary["mean_gap"][name],sum(g)/len(g))
        else:assert summary["mean_gap"][name] is None
    for field,vals in (("lost_labels",labels["full"]-labels["selective"]),("lost_exclusions",decisions["full"]-decisions["selective"]),
                       ("gained_labels",labels["selective"]-labels["full"]),("gained_exclusions",decisions["selective"]-decisions["full"]),
                       ("full_new_vs_pair",decisions["full"]-decisions["pair"])):
        assert summary[field]==serial(sorted(vals))
    assert summary["retention"]==not_(summary["lost_labels"] or summary["lost_exclusions"])
    targets=sum(len(r["targets"]) for r in rows);assert summary["targets"]==targets
    assert summary["sectors"]==sum(r["n"]//2-1 for r in rows)
    assert summary["nonvacuous"]==bool(labels["full"] and targets)
    totals={name:a["total_seconds"] for name,a in summary["arms"].items()}
    assert summary["cost_full"]==(totals["selective"]<=.75*totals["full"])
    assert summary["cost_demand"]==((totals["selective"]<=.85*totals["full-demand"]) if targets else None)
    for field,key,demand in (("full_eq","full_equalities",False),("compressed_eq","kept_equalities",False),
                             ("demand_eq","full_equalities",True),("selective_eq","kept_equalities",True)):
        assert summary[field]==sum(r["plan"][key]*(len(r["targets"]) if demand else r["n"]//2-1) for r in rows)
    close(summary["common_seconds"],sum(r["costs"]["common"] for r in rows))
    for key,x in summary["shared_other"].items():close(x,sum(r["costs"][key] for r in rows))
    assert summary["demand_equivalent"]


def not_(x):return not x


def main():
    result=load(HERE/"results.json");panel=load(HERE/"panel.json")
    assert len(panel)==16 and result["panel_sha256"]==sha(HERE/"panel.json")
    sources=("", "spin-adaptive-20261222","exact-spin-moments-20261222","permutation-cycle-20261222",
             "integrated-adaptive-20261222","spin-constrained-bound-20261222",OLD.name)
    past={repr(c["edges"]) for name in sources for c in load(STUDY/name/"panel.json")}
    assert len({repr(c["edges"]) for c in panel})==16 and not past.intersection(repr(c["edges"]) for c in panel)
    rng=random.Random(2026122208);rows=[]
    counts=dict(omitted_paths=0,local_cuts=0,magnon_roots=0,prior_duals=0,rdm_duals=0,compressed_duals=0,
                psd_blocks=0,upper_witnesses=0,exact_sector_spectra=0,exclusions=0,targets=0,map_checks=v.map_check())
    for i,c in enumerate(panel):
        n=c["n"];assert n==([8]*4+[10]*4+[12]*4+[14]*2+[16]*2)[i]
        pairs=sorted({tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)})
        assert c["edges"]==[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in pairs]
        r=load(HERE/(c["id"]+".json"));rows.append(r);check_case(c,r,counts)
        print(c["id"],"verified",flush=True)
    control=load(HERE/"controls.json");first=rows[0]["plan"]
    assert control["omitted_paths"]==serial(verify_plan(8,first))
    assert control["deleted_edge"]==serial(missing_control(first))
    deleted,failed=edges([control["deleted_edge"][k] for k in ("removed","failed_implication")])
    assert path([e for e in edges(first["kept"]) if e!=deleted],failed) is None
    original=load(OLD/"controls.json")
    for key in ("exact_singlet_windows","consistent_overlap_pairs","forbidden_blocks_zero","planted_overlap_different",
                "all_planted_pair_expectations_equal","violated_overlap_observables","planted_differences"):
        assert control[key]==original[key]
    check_summary(rows[:12],result["primary"]);check_summary(rows[12:],result["scale"])
    receipt=dict(passed=True,cases=len(rows),**counts,results_sha256=sha(HERE/"results.json"))
    with (HERE/"verification.json").open("x",encoding="utf-8",newline="\n") as f:json.dump(receipt,f,indent=1);f.write("\n")
    print(receipt,flush=True)


if __name__=="__main__":main()
