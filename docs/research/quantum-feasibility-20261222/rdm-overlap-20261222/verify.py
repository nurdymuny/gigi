"""Independent dual, upper and policy replay for overlapping RDM bounds."""
from fractions import Fraction as F
from pathlib import Path
import importlib.util
import json
import random
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
PREV=STUDY/"spin-constrained-bound-20261222"
sys.path.insert(0,str(PREV))
from audit_lower import all_cuts,verify_magnon,verify_dual,ldl_minors
from audit_upper import verify_upper
from exact import elementary
spec=importlib.util.spec_from_file_location("previous_verify",PREV/"verify.py")
PV=importlib.util.module_from_spec(spec);spec.loader.exec_module(PV)
from audit_rdm import audit
from audit_maps import basis,ladder,residual,pair
from rdm_maps import maps
from common import sha

ARMS=("all","baseline","pair","overlap")


def load(p):return json.loads(Path(p).read_text(encoding="utf-8"))


def map_check():
    checks=0
    for p,m in enumerate(maps(6)):
        W,weights,den=ladder(6,p)
        assert den==m.den and weights==m.weights
        assert all(np.array_equal(a,b) for a,b in zip(W,m.W))
        for a,b in ((0,1),(0,5),(2,4)):
            O=pair(6,a,b);r,d=residual(O,p)
            assert d==m.den and np.array_equal(r,m.adjoint(O));checks+=1
        assert ldl_minors(m.metric)
    return checks


def verify_policies(row,prior,rdm,polys):
    n=row["n"];k=n//2;mag=row["one_magnon"];ub=row["upper"];anderson=row["anderson"]
    def val(z):return elementary(row) if z is None else z
    global_base=max(elementary(row),*(F(x["lower"]) for x in anderson),val(prior["global-plain"]),val(prior["global-local"]))
    global_rdm=val(rdm["global-overlap"])
    assert F(row["policies"]["global_base"])==global_base and F(row["policies"]["global_rdm"])==global_rdm
    up0={k:F(mag["W"]),k-1:F(mag["upper"])}
    up0.update({int(s):F(z["trial"]) for s,z in ub["sectors"].items()})
    assert row["policies"]["upper_seeds"]=={str(s):str(v) for s,v in up0.items()}
    checked=0
    for name in ARMS:
        arm=row["policies"]["arms"][name]
        bounds={k:F(mag["W"]),k-1:F(mag["lower"])}
        for s in range(k-1):
            z=max(global_base,val(prior["spin-plain"][str(s)]),val(prior["spin-local"][str(s)]))
            if name in ("pair","overlap"):
                z=max(z,global_rdm,val(rdm["pair"][str(s)]))
            if name=="overlap":z=max(z,val(rdm["overlap"][str(s)]))
            bounds[s]=None if name=="all" else z
        assert arm["lower_bounds"]=={str(s):str(z) if z is not None else None for s,z in bounds.items()}
        active=set(up0);holder=min(up0,key=lambda s:(up0[s],s));U=up0[holder]
        order=sorted(range(k-1),key=lambda s:(up0[s],s));excluded={};req=[];prefix={}
        def screen(round):
            nonlocal checked
            if name=="all":return
            for s in sorted(active):
                if bounds[s] is not None and bounds[s]>U:
                    assert s!=holder
                    if polys is not None:assert PV.all_at_least(polys[s],bounds[s])
                    active.remove(s);excluded[str(s)]=dict(lower=str(bounds[s]),U=str(U),round=round);checked+=1
        screen(1)
        for r in (2,4,6):
            for s in order:
                if s not in active:continue
                z=F(ub["sectors"][str(s)]["prefix"][str(r)]["upper"])
                if z<U:U=z;holder=s
                req.append(dict(s=s,r=r,U=str(U),holder=holder));prefix[str(s)]=r
                screen(r)
        assert req==arm["requests"] and excluded==arm["excluded"] and prefix==arm["prefixes"]
        assert F(arm["U"])==U and arm["holder"]==holder and arm["remaining"]==sorted(active)
        assert arm["certified_spin"]==(next(iter(active)) if len(active)==1 and name!="all" else None)
        assert arm["lower_spin_exclusions"]==sum(int(s)<k-1 for s in excluded)
        assert arm["matrix_proxy"]==sum(2*r*r for r in prefix.values())
        assert arm["prefix_columns"]==sum(r-1 for r in prefix.values())
        if arm["certified_spin"] is not None and row["reference"]["spins"] is not None:assert arm["certified_spin"] in row["reference"]["spins"]
        error=abs(float(U)-row["reference"]["floor"])
        assert abs(error-arm["error"])<1e-8 and (error<=.05)==arm["correct"]
    return checked


def main():
    result=load(HERE/"results.json");panel=load(HERE/"panel.json")
    assert result["panel_sha256"]==sha(HERE/"panel.json") and len(panel)==16
    old=sum((load((STUDY/p/"panel.json") if p else STUDY/"panel.json") for p in
            ("","spin-adaptive-20261222","exact-spin-moments-20261222","permutation-cycle-20261222",
             "integrated-adaptive-20261222","spin-constrained-bound-20261222")),[])
    assert len({str(p["edges"]) for p in panel})==16 and not {str(p["edges"]) for p in panel}&{str(p["edges"]) for p in old}
    rng=random.Random(2026122207);rows=[]
    counts=dict(local_cuts=0,prior_duals=0,rdm_duals=0,rdm_psd_blocks=0,upper_witnesses=0,
                exact_sector_spectra=0,one_magnon_roots=0,exclusions=0,map_checks=map_check())
    for case in panel:
        n=case["n"];edges=sorted({tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)})
        assert case["edges"]==[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in edges]
        row=load(HERE/(case["id"]+".json"));rows.append(row)
        assert all(row[k]==v for k,v in case.items())
        counts["one_magnon_roots"]+=verify_magnon(case,row["one_magnon"])
        counts["local_cuts"]+=all_cuts(row)
        prior={}
        for name,r in row["prior_lower"]["records"].items():
            cuts=row["local_cuts"] if name.endswith("local") else []
            if name.startswith("global"):
                prior[name]=verify_dual(case,r,cuts,None);counts["prior_duals"]+=prior[name] is not None
            else:
                prior[name]={s:verify_dual(case,z,cuts,int(s)) for s,z in r.items()}
                counts["prior_duals"]+=sum(z is not None for z in prior[name].values())
        rdm={}
        for name,r in row["rdm"].items():
            if name=="global-overlap":
                assert r["spin"] is None and r["overlap"]
                val,blocks=audit(case,row["local_cuts"],r)
                rdm[name]=val;counts["rdm_duals"]+=val is not None;counts["rdm_psd_blocks"]+=blocks
            else:
                rdm[name]={}
                for s,z in r.items():
                    assert z["spin"]==int(s) and z["overlap"]==(name=="overlap")
                    val,blocks=audit(case,row["local_cuts"],z)
                    rdm[name][s]=val;counts["rdm_duals"]+=val is not None;counts["rdm_psd_blocks"]+=blocks
        counts["upper_witnesses"]+=verify_upper(case,row["upper"])
        polys=PV.polynomials(case) if n<=10 else None
        if polys is not None:
            counts["exact_sector_spectra"]+=len(polys)
            for name,z in prior.items():
                if name.startswith("global"):
                    if z is not None:assert all(PV.all_at_least(p,z) for p in polys)
                else:
                    for s,L in z.items():
                        if L is not None:assert PV.all_at_least(polys[int(s)],L)
            for name,z in rdm.items():
                if name=="global-overlap":
                    if z is not None:assert all(PV.all_at_least(p,z) for p in polys)
                else:
                    for s,L in z.items():
                        if L is not None:assert PV.all_at_least(polys[int(s)],L)
        counts["exclusions"]+=verify_policies(row,prior,rdm,polys)
        print(case["id"],"verified",flush=True)
    for key,group in (("primary",rows[:12]),("scale",rows[12:])):
        summary=result[key]
        for name,a in summary["arms"].items():
            ps=[x["policies"]["arms"][name] for x in group]
            assert a["certified_spins"]==sum(p["certified_spin"] is not None for p in ps)
            for k in ("lower_spin_exclusions","correct","matrix_proxy","prefix_columns"):assert a[k]==sum(p[k] for p in ps)
            assert a["total_exclusions"]==sum(len(p["excluded"]) for p in ps)
        base=0;pair=0;improved_base=0;improved_pair=0
        for row in group:
            a=row["policies"]["arms"];k=row["n"]//2
            for s in a["overlap"]["excluded"]:
                if int(s)<k-1:
                    base+=s not in a["baseline"]["excluded"];pair+=s not in a["pair"]["excluded"]
            for s in range(k-1):
                L=F(a["overlap"]["lower_bounds"][str(s)])
                improved_base+=L>F(a["baseline"]["lower_bounds"][str(s)])
                improved_pair+=L>F(a["pair"]["lower_bounds"][str(s)])
        assert base==summary["extra_vs_baseline"] and pair==summary["extra_vs_pair"]
        assert improved_base==summary["improved_vs_baseline"] and improved_pair==summary["improved_vs_pair"]
    primary=result["primary"];gap=primary["mean_gap"]
    assert result["primary_signal"]==(primary["arms"]["overlap"]["certified_spins"]>=3 and primary["extra_vs_baseline"]>0)
    assert result["overlap_specific"]==(primary["extra_vs_pair"]>0 or (gap["pair"]>0 and gap["overlap"]<=.9*gap["pair"]))
    receipt=dict(passed=True,cases=len(rows),**counts,results_sha256=sha(HERE/"results.json"))
    with (HERE/"verification.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump(receipt,f,indent=1);f.write("\n")
    print(receipt,flush=True)


if __name__=="__main__":main()
