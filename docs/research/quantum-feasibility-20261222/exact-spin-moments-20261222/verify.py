"""Independent receipt and cost-ledger check; no new timing measurements."""
from hashlib import sha256
from pathlib import Path
from statistics import median
import json
import math
import random

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
ADAPT=STUDY/"spin-adaptive-20261222"


def load(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def sha(p): return sha256(Path(p).read_bytes()).hexdigest()
def moments(r): return [[int(v) for v in seq] for seq in r["spin_moments"]]


def check_raw(record,expected,n):
    assert moments(record)==expected
    if "sectors" not in record:
        assert len(record["magnetization_moments"])==n//2+1
        seq=record["magnetization_moments"]
    else:
        seq=[[int(x) for x in r["moments"]] for r in record["sectors"]]
        for s,r in enumerate(record["sectors"]):
            assert r["s"]==s and r["dimension"]==seq[s][0]
            assert r["stats"]["propagations"]==6*r["dimension"]*(1 if r["stats"]["symmetric"] else 2)
            assert r["stats"]["multiply_adds"]>=0 and r["stats"]["dot_products"]>=0
        assert record["total_seconds"]>=0
    if record.get("mode")=="spin":
        assert seq==expected
    else:
        for s in range(n//2+1):
            assert seq[s]==[sum(expected[t][j] for t in range(s,n//2+1)) for j in range(13)]


def main():
    data=load(HERE/"results.json")
    assert data["panel_sha256"]==sha(HERE/"panel.json")
    assert data["archive_sha256"]==sha(HERE/"archive-replay.json")
    assert data["exe_sha256"]==load(HERE/"build.json")["exe_sha256"]
    assert load(HERE/"build.json")["runs"][0]["returncode"]==0
    panel=load(HERE/"panel.json")
    assert len(panel)==30
    old=load(STUDY/"panel.json")+load(ADAPT/"panel.json")
    assert not set(map(lambda p:str(p["edges"]),old))&set(map(lambda p:str(p["edges"]),panel))
    assert len({str(p["edges"]) for p in panel})==len(panel)
    rng=random.Random(2026122203)
    nlist=[n for n,k in ((6,8),(8,8),(10,8),(12,4),(14,2)) for _ in range(k)]
    assert [p["n"] for p in panel]==nlist
    rows=[]; entries=0; ar_entries=0
    for r in load(HERE/"archive-replay.json"):
        prior=ADAPT/(r["id"]+".json")
        assert sha(prior)==r["old_sha256"]
        oldr=load(prior)
        expected=[oldr["moments"][f"s{s}"] for s in range(r["n"]//2+1)]
        for key in ("mag","spin"): check_raw(r[key],expected,r["n"])
        if r["independent_poly"] is not None: assert r["independent_poly"]["moments"]==expected
        ar_entries+=sum(map(len,expected))
    assert len(load(HERE/"archive-replay.json"))==36
    for idx,case in enumerate(panel):
        n=case["n"]
        edges=sorted({tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)})
        assert case["edges"]==[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in edges]
        r=load(HERE/(case["id"]+".json"));rows.append(r)
        assert all(r[k]==v for k,v in case.items())
        expected=moments(r["receipts"]["mag"][0])
        assert len(expected)==n//2+1
        for s,seq in enumerate(expected):
            p=n//2-s
            assert len(seq)==13 and seq[0]==math.comb(n,p)-(math.comb(n,p-1) if p else 0)
            assert all(v>=0 for v in seq)
        entries+=sum(map(len,expected))
        if n<=8: assert r["independent_poly"]["moments"]==expected
        else: assert r["independent_poly"] is None
        assert r["intertwining"]["columns_intertwined"]==sum(seq[0] for seq in expected)
        assert r["intertwining"]["dimension"]==math.comb(n,n//2)
        methods=["mag","spin","sparse"] if n>10 else ["native","mag","spin","sparse","dense"]
        assert r["method_order"]==methods[idx%len(methods):]+methods[:idx%len(methods)]
        assert r["repetitions"]==(1 if n>10 else 3)
        for name,rs in r["receipts"].items():
            assert len(rs)==r["repetitions"]
            if name in ("mag","spin","native"):
                for rec in rs:check_raw(rec,expected,n)
            else:
                for rec in rs:
                    assert rec["residual"]<1e-6
                    assert abs(rec["floor"]-r["receipts"]["sparse"][0]["floor"])<1e-8
            assert r["medians"][name]["end_to_end_seconds"]==median(x["end_to_end_seconds"] for x in rs)
            if name in ("mag","spin"):
                assert r["medians"][name]["internal_seconds"]==median(x["total_seconds"] for x in rs)
                for field in ("assembly_seconds","trace_seconds"):
                    assert r["medians"][name][field]==median(sum(z[field] for z in x["sectors"]) for x in rs)
        assert set(r["receipts"])==set(methods)
    for n in (6,8,10,12,14):
        group=[r for r in rows if r["n"]==n]
        out=data["summary"]["by_size"][str(n)]
        assert out["count"]==len(group)
        for method,times in out["sums"].items():
            for k,v in times.items(): assert v==sum(r["medians"][method][k] for r in group)
        fastest=sum(min(r["medians"][name]["end_to_end_seconds"] for name in ("dense","sparse") if name in r["medians"]) for r in group)
        assert fastest==out["fastest_ground_seconds"]
        assert out["spin_vs_ground"]==out["sums"]["spin"]["end_to_end_seconds"]/fastest
        assert out["mag_over_spin"]==out["sums"]["mag"]["internal_seconds"]/out["sums"]["spin"]["internal_seconds"]
        if n<=10: assert out["native_over_spin"]==out["sums"]["native"]["end_to_end_seconds"]/out["sums"]["spin"]["end_to_end_seconds"]
        for method in ("mag","spin"):
            stats=[z for r in group for z in r["receipts"][method][0]["sectors"]]
            assert out[f"{method}_dimensions"]==sum(z["dimension"] for z in stats)
            assert out[f"{method}_nnz"]==sum(z["nonzeros"] for z in stats)
            assert out[f"{method}_mad"]==sum(z["stats"]["multiply_adds"] for z in stats)
            assert out[f"{method}_fallback"]==sum(z["stats"]["fallback"] for z in stats)
    ten=data["summary"]["by_size"]["10"]
    assert data["summary"]["cheaper_vs_mag"]==(ten["mag_over_spin"]>=2)
    assert data["summary"]["cheaper_vs_native"]==(ten["native_over_spin"]>=2)
    assert data["summary"]["practical_classical_hurdle"]==(ten["spin_vs_ground"]<=1)
    count=sum(r["intertwining"]["columns_intertwined"] for r in rows)
    assert count==data["summary"]["columns_intertwined"]
    assert data["summary"]["charpoly_cases"]==16
    out=dict(passed=True,cases=len(rows),archived_cases=36,fresh_exact_moment_entries=entries,
             archived_moment_entries=ar_entries,full_intertwining_columns=count,
             fresh_independent_charpoly_cases=16,all_timing_medians_and_gates_checked=True,
             results_sha256=sha(HERE/"results.json"))
    with (HERE/"verification.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump(out,f,indent=2);f.write("\n")
    print(out)


if __name__=="__main__":main()
