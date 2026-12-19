"""Run only after committing the complete held-out prediction receipt."""
import concurrent.futures
import json
import sys
from collections import Counter
from pathlib import Path
from predict import ROOT,OUT,PREV,sha,load,save,serial,tuples,get_full,confusion
import sector_core as sec

FREEZE_SHA="407d4e7eafc603d53c3310f04c55a1a8d80065c7d7921d5956038804acef6d45"
FREEZE_COMMIT="7b2e168ad9594765513fcb31af6bb0049486c3f1"
FULL=OUT/"full"
BLOCK=OUT/"full-sector"
FULL.mkdir(exist_ok=True);BLOCK.mkdir(exist_ok=True)


def run_one(item):
    name,S=item
    full=get_full()
    full.ART=FULL
    # This is the preceding independently compiled original walk module,
    # not the short-feature class adapter.
    assert sha(full.ENGINE/"src/walks.rs")==full.PIN
    V=full.group(5,17)
    out=full.certify(5,17,V,tuples(S),name)
    return out


def score(data,kind):
    keys=("A","B","C","E","always-safe")
    stats={}
    for k in keys:
        rows=[r for r in data if r["predictions"][k] is not None]
        ys=[r["truth"] for r in rows];ps=[r["predictions"][k] for r in rows]
        stats[k]={"n":len(rows),"unresolved":len(data)-len(rows),**confusion(ys,ps)}
    selective=[r for r in data if r["selective"]!="unresolved"]
    stats["selective"]={"n":len(data),"decisions":len(selective),"abstentions":len(data)-len(selective),
                        "true_fails":sum(r["truth"] and r["selective"]=="fail" for r in selective),
                        "false_fails":sum(not r["truth"] and r["selective"]=="fail" for r in selective),
                        "true_safes":sum(not r["truth"] and r["selective"]=="safe" for r in selective),
                        "false_safes":sum(r["truth"] and r["selective"]=="safe" for r in selective),
                        "actual_failing_unresolved":sum(r["truth"] and r["selective"]=="unresolved" for r in data)}
    stats["unit"]=kind
    return stats


def main():
    assert len(sys.argv)==2 and sys.argv[1]==FREEZE_COMMIT
    receipt=OUT/"PREDICTION.json"
    assert sha(receipt)==FREEZE_SHA
    freeze=load(receipt)
    assert sha(OUT/"holdout-short.json")==freeze["holdout_short_sha256"]
    assert sha(OUT/"development.json")==freeze["development_sha256"]
    assert sha(OUT/"class-table-17.json")==freeze["class_table_sha256"]
    assert sha(OUT/"selection/perturbations-pinned.json")==freeze["selection_sha256"]
    for path,h in freeze["source_hashes"].items():assert sha(ROOT/path)==h
    assert sha(PREV/"study.py")==freeze["prior_full_source_sha256"]
    # Reproduce the known baseline first, after the prediction freeze.
    base=run_one(("lps-5-17",freeze["holdout_graph"]["generators"]))
    assert base["counts"][0]==0 and base["bipartite"]
    # All raw registered replacements and the control, no use of their
    # predicted labels in the exact calculation. Keep parallelism modest.
    inputs=[("whole-conjugation",freeze["conjugation_control"]["generators"])]
    inputs += [(a["name"],a["generators"]) for a in freeze["selected"]]
    with concurrent.futures.ProcessPoolExecutor(max_workers=2) as pool:
        full=[base]+list(pool.map(run_one,inputs))
    assert full[0]["factors"]==full[1]["factors"] and full[0]["polynomial"]==full[1]["polynomial"]
    save(FULL/"full-results.json",full)
    sec.OUT=BLOCK;sec.PRIOR=FULL
    table=sec.class_data(5,17)
    assert sha(BLOCK/"class-table-17.json")==freeze["class_table_sha256"]
    sectors=[sec.calculate(r,table) for r in full]
    assert sectors[0]["field_polynomials"]==sectors[1]["field_polynomials"]
    assert sectors[0]["unsquared_moments"]==sectors[1]["unsquared_moments"]
    save(BLOCK/"sector-results.json",sectors)
    # No label-dependent selection: compare exactly the frozen row keys.
    lookup={(r["name"],s["sector"]):s for r in sectors[2:] for s in r["sectors"] if not s["trivial"]}
    assert len(lookup)==len(freeze["rows"])
    scored=[]
    for pred in freeze["rows"]:
        s=lookup[pred["name"],pred["sector"]]
        scored.append({**pred,"truth":s["block_counts"][0]>0,"block_counts":s["block_counts"],
                       "regular_counts":s["regular_counts"],"max_interval":s["max_decimal"]})
    groups={"deduplicated":[r for r in scored if r["dedup"]],
            "raw_orbit":[r for r in scored if r["sector"]==r["orbit"]],
            "raw_individual":scored}
    stats={k:score(v,k) for k,v in groups.items()}
    primary=stats["deduplicated"]
    m1=(primary["A"]["balanced"]>0.5 and primary["A"]["balanced"]>primary["E"]["balanced"]
        if primary["A"]["balanced"] is not None and primary["E"]["balanced"] is not None else None)
    s=primary["selective"]
    m2=(not s["false_fails"] and not s["false_safes"])
    receipts={"freeze_sha256":FREEZE_SHA,"freeze_commit":FREEZE_COMMIT,
              "M1":m1,"M2":m2,"M3":True,"scored_rows":scored,"scores":serial(stats),
              "graph_counts":[{"name":r["name"],"counts":r["counts"],"vertices":r["vertices"]} for r in full],
              "full_walk_values_verified":sum(r["walk_values_verified"] for r in full),
              "full_class_values_verified":sum(r["class_values_verified"] for r in sectors)}
    save(OUT/"OUTCOMES.json",receipts)
    print("M1",m1,"M2",m2,"M3",True,flush=True)
    print(json.dumps(serial(primary),indent=2),flush=True)


if __name__=="__main__":main()
