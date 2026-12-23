"""Independent exact replay of completed bounded large-window attempts."""
from fractions import Fraction as F
import math
import json

from run import HERE,OLD,inputs,read,sha,controls,save
from audit8 import audit,verify_plan
from audit_selection import edges,path


def close(a,b):assert math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b)
def serial(x):return json.loads(json.dumps(x))


def main():
    ledger=read(HERE/"inputs.json");assert ledger==inputs()
    ctl=read(HERE/"controls.json");assert ctl==serial(controls())
    path_count=0
    for n,z in ctl["plans"].items():
        proof=verify_plan(int(n),z["plan"]);assert serial(proof)==z["paths"];path_count+=len(proof)
        deleted,failed=edges([z["deleted_edge"][k] for k in ("removed","failed_implication")])
        assert path([e for e in edges(z["plan"]["kept"]) if e!=deleted],failed) is None
    counts=dict(cases=0,targets=0,verified_duals=0,psd_blocks=0,strict_new_exclusions=0,refusals=0,timeouts=0,
                worker_failures=0,unique=0,improved=0,omitted_paths=path_count,map_checks=ctl["map_checks"])
    actual=read(HERE/"results.json");assert actual["inputs_sha256"]==sha(HERE/"inputs.json")
    old_total=0.;worker_total=0.;ground_total=0.;classical_wall=0.
    for spec,row in zip(ledger["cases"],actual["rows"]):
        name=spec["id"];archive=read(OLD/(name+".json"));previous=archive["arms"]["selective"]
        assert row==read(HERE/(name+"-summary.json")) and row["id"]==name
        assert row["targets"]==spec["targets"] and row["prior_remaining"]==previous["remaining"]
        U=F(previous["U"]);holder=previous["holder"];assert F(row["U"])==U and row["holder"]==holder
        # All preceding exact bounds and upper witnesses were independently
        # verified, and the pinned bytes are checked above. Only new exact
        # lower bounds can add exclusions; never alter the incumbent.
        bounds={s:F(v) for s,v in previous["lower_bounds"].items()};extra=[];statuses=[];cost=0.
        for s in spec["targets"]:
            counts["targets"]+=1;a=read(HERE/f"{name}-s{s}-attempt.json");assert a["spin"]==s
            cost+=a["seconds"];assert a["seconds"]>=0;statuses.append(a["status"])
            if a["status"]=="certified":
                p=HERE/a["file"];assert sha(p)==a["sha256"];rec=read(p);assert rec["spin"]==s
                L,blocks=audit(archive,archive["local_cuts"],rec,ctl["plans"][str(archive["n"])]["plan"])
                assert L is not None and L==F(a["lower"]);counts["verified_duals"]+=1;counts["psd_blocks"]+=blocks
                # Exact dual validity establishes the bound; the numerical
                # reference does not enter this decision.
                bounds[str(s)]=max(bounds[str(s)],L)
                if bounds[str(s)]>U:extra.append(s);counts["strict_new_exclusions"]+=1
            else:
                assert a["lower"] is None and a["status"] in ("refused","timeout","worker_failed","phase_budget")
                counts["refusals"]+=1;counts["timeouts"]+=a["status"]=="timeout";counts["worker_failures"]+=a["status"]=="worker_failed"
                if "file" in a:
                    p=HERE/a["file"];assert sha(p)==a["sha256"] and read(p)["status"]=="refused"
            if "partial_file" in a:assert sha(HERE/a["partial_file"])==a["partial_sha256"]
        remain=[s for s in previous["remaining"] if s not in extra]
        assert holder in remain and row["remaining"]==remain and row["extra"]==extra
        assert row["bounds"]=={s:str(v) for s,v in bounds.items()} and row["attempt_status"]==statuses
        spin=remain[0] if len(remain)==1 else None;assert row["certified_spin"]==spin
        improved=sum(bounds[str(s)]>F(previous["lower_bounds"][str(s)]) for s in spec["targets"])
        assert row["improved"]==improved;counts["improved"]+=improved;counts["unique"]+=spin is not None
        ref=row["classical"];assert abs(ref["floor"]-archive["reference"]["floor"])<1e-7 and ref["spins"]==archive["reference"]["spins"]
        assert max(ref["residuals"])<1e-6
        if spin is not None and ref["spins"] is not None:assert spin in ref["spins"]
        close(row["upper_error"],abs(float(U)-ref["floor"]));close(row["worker_seconds"],cost)
        z=archive["costs"];prior=z["common"]+z["incremental"]["selective"]+sum(z[k] for k in ("local_seconds","prior_seconds","upper_seconds","easy_seconds"))
        close(row["previous_pipeline_seconds"],prior);close(row["previous_ground_seconds"],archive["reference"]["ground_seconds"])
        old_total+=prior;worker_total+=cost;ground_total+=row["previous_ground_seconds"];classical_wall+=row["classical_wall_seconds"]
        counts["cases"]+=1; print(name,"verified",flush=True)
    assert counts["cases"]==4 and counts["targets"]==11
    assert counts["unique"]==actual["unique"] and counts["strict_new_exclusions"]==actual["extra_exclusions"] and counts["improved"]==actual["improved"]
    for k,expected in (("old_pipeline_seconds",old_total),("added_worker_seconds",worker_total),("combined_seconds",old_total+worker_total),
                       ("previous_ground_seconds",ground_total),("new_classical_wall_seconds",classical_wall)):
        close(actual[k],expected)
    assert actual["mathematical_gate"]==(counts["unique"]>=2 and counts["strict_new_exclusions"]>=1)
    assert actual["runtime_gate"]==(old_total+worker_total<classical_wall) and actual["stop"]
    receipt=dict(passed=True,**counts,results_sha256=sha(HERE/"results.json"));save("verification.json",receipt);print(receipt,flush=True)


if __name__=="__main__": main()
