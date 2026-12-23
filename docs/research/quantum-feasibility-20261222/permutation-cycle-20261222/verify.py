"""Independent receipt, full weight-polynomial and timing verification."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import median
import json
import math
import random

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
ADAPT=STUDY/"spin-adaptive-20261222"
ACQ=STUDY/"exact-spin-moments-20261222"
ORDERS=(2,4,6)


def load(path):return json.loads(Path(path).read_text(encoding="utf-8"))
def sha(path):return sha256(Path(path).read_bytes()).hexdigest()
def moments(r):return [[int(x) for x in row] for row in r["spin_moments"]]
def prefix(m,k):return [x[:k+1] for x in m]


def check_cycle(rec,mag,spin,n,C,W):
    k=rec["order"]
    assert int(rec["C"])==C
    assert moments(rec)==prefix(spin,k)
    assert moments(rec)[-1]==[(int(rec["M"])-W)**j for j in range(k+1)]
    if rec["mode"]=="closed":
        assert k==2 and rec["B_weight_polynomials"]==[]
        return 0
    poly=[[int(x) for x in p] for p in rec["B_weight_polynomials"]]
    assert len(poly)==k+1
    for j,coeff in enumerate(poly):
        assert len(coeff)==n+1 and coeff==coeff[::-1]
        assert coeff[0]==coeff[-1]==W**j
        for p in range(n//2+1):
            m=n//2-p
            # Invert the shift: B=(C I-A)/2. This independently checks
            # every coefficient, not only differences of neighboring weights.
            value=F(sum(math.comb(j,l)*C**(j-l)*(-1)**l*mag[m][l] for l in range(j+1)),2**j)
            assert value==coeff[p]
    return sum(len(x) for x in poly)


def order2_answer(seq,T):
    d,a,b=map(F,seq[:3]);det=d*b-a*a
    if T<=0:return None
    if b<T*T:return "power"
    # The vertex of the order-two atom-removal polynomial has value
    # 1/d-1<=0, so the threshold must lie strictly to its right and
    # above zero. This is equivalent to the full root test at this order.
    if det>0 and d*T>a and d*T*T-2*a*T+b>det:return "atom_removal"
    return None


def main():
    result=load(HERE/"results.json")
    assert result["panel_sha256"]==sha(HERE/"panel.json")
    assert result["archive_sha256"]==sha(HERE/"archive-replay.json")
    assert result["exe_sha256"]==load(HERE/"build.json")["exe_sha256"]
    panel=load(HERE/"panel.json")
    assert len(panel)==30
    old=load(STUDY/"panel.json")+load(ADAPT/"panel.json")+load(ACQ/"panel.json")
    assert len({str(x["edges"]) for x in panel})==30
    assert not {str(x["edges"]) for x in panel}&{str(x["edges"]) for x in old}
    rng=random.Random(2026122204)
    archive=load(HERE/"archive-replay.json")
    assert len(archive["rows"])==66
    counts={str(k):0 for k in ORDERS};total=0;arc_entries=0;poly_entries=0
    for row in archive["rows"]:
        dest=STUDY/row["source"]/(row["id"]+".json")
        assert row["source_sha256"]==sha(dest)
        parent=load(dest);n=parent["n"]
        if row["source"]==ADAPT.name:
            spin=[parent["moments"][f"s{s}"] for s in range(n//2+1)]
            mag=[parent["moments"][f"m{s}"] for s in range(n//2+1)]
            original=parent["policies"]["spin-adaptive"]["exclusions"]
            assert {int(key[1:]) for key in original}=={q["spin"] for q in row["archive_exclusions"]}
        else:
            spin=moments(parent["receipts"]["spin"][0])
            mag=[[int(v) for v in z["moments"]] for z in parent["receipts"]["mag"][0]["sectors"]]
            original={}
        W=sum(j for _,_,j in parent["edges"]);C=3*sum(abs(j) for _,_,j in parent["edges"])+W
        arc_entries+=7*len(spin)
        for k in (2,6):poly_entries+=check_cycle(row[f"cycle{k}"],mag,spin,n,C,W)
        for ex in row["archive_exclusions"]:
            assert ex["U"]==original[f"s{ex['spin']}"]["U"]
            assert ex["old_order"]==original[f"s{ex['spin']}"]["order"]
            assert ex["order"]==(ex["old_order"] if ex["old_order"]<=6 else None)
            if ex["order"]==2:
                assert order2_answer(spin[ex["spin"]],F(C-W)-F(ex["U"])) is not None
            for k in ORDERS:
                counts[str(k)]+=int(ex["order"] is not None and ex["order"]<=k)
            total+=1
    assert archive["retrospective"]==dict(total=total,count_by_order=counts)
    rows=[];fresh_entries=0;orders2=0;exclusions_checked=0
    for i,case in enumerate(panel):
        n=case["n"]
        pairs=sorted({tuple(sorted((j,(j+d)%n))) for j in range(n) for d in (1,2)})
        assert case["edges"]==[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in pairs]
        r=load(HERE/(case["id"]+".json"));rows.append(r)
        assert all(r[k]==v for k,v in case.items())
        W=sum(j for _,_,j in case["edges"]);M=3*sum(abs(j) for _,_,j in case["edges"]);C=M+W
        spin=moments(r["full_reference"])
        fresh_entries+=7*len(spin)
        methods=["cycle2","sparse2","cycle4","sparse4","cycle6","sparse6","ground-sparse"]
        if n<=10:methods.append("ground-dense")
        assert r["method_order"]==methods[i%len(methods):]+methods[:i%len(methods)]
        assert r["repetitions"]==(3 if n<=10 else 1)
        for k in ORDERS:
            mag=r["receipts"][f"sparse{k}"][0]["magnetization"]
            for sparse in r["receipts"][f"sparse{k}"]:
                assert sparse["magnetization"]==mag and moments(sparse)==prefix(spin,k)
            for cyc in r["receipts"][f"cycle{k}"]:
                poly_entries+=check_cycle(cyc,mag,spin,n,C,W)
        for method,rr in r["receipts"].items():
            assert len(rr)==r["repetitions"]
            assert r["medians"][method]["end_to_end_seconds"]==median(z["end_to_end_seconds"] for z in rr)
            if method.startswith("cycle"):
                assert r["medians"][method]["internal_seconds"]==median(z["internal_seconds"] for z in rr)
            if method.startswith("ground"):
                assert all(z["residual"]<1e-6 and abs(z["floor"]-r["receipts"]["ground-sparse"][0]["floor"])<1e-8 for z in rr)
        U=min(W,sum(j*(-1)**(a+b) for a,b,j in case["edges"]),
              -3*sum(j for a,b,j in case["edges"] if a%2==0 and b==a+1))
        assert U==r["incumbent"]
        for k in ORDERS:
            assert r["screens"][str(k)]["exclusions"]=={s:x for s,x in r["screens"]["12"]["exclusions"].items() if x["order"]<=k}
        for s,seq in enumerate(spin):
            actual=r["screens"]["2"]["exclusions"].get(str(s))
            method=order2_answer(seq,F(M-U))
            assert method==(actual["method"] if actual else None)
            orders2+=1
        exclusions_checked+=len(r["screens"]["12"]["exclusions"])
    for n in (6,8,10,12,14):
        group=[r for r in rows if r["n"]==n];s=result["summary"]["by_size"][str(n)]
        assert s["count"]==len(group)
        fastest=sum(min(r["medians"][m]["end_to_end_seconds"] for m in ("ground-dense","ground-sparse") if m in r["medians"]) for r in group)
        assert s["fastest_ground_seconds"]==fastest
        for method,t in s["methods"].items():assert t==sum(r["medians"][method]["end_to_end_seconds"] for r in group)
        for k in ORDERS:
            a=s["methods"][f"cycle{k}"];b=s["methods"][f"sparse{k}"]
            add=sum(r["incumbent_seconds"]+r["screens"][str(k)]["seconds"] for r in group)
            entry=s["timing_by_order"][str(k)]
            assert entry["cycle_seconds"]==a and entry["sparse_seconds"]==b
            assert entry["sparse_over_cycle"]==b/a
            assert entry["acquire_over_ground"]==a/fastest
            assert entry["screen_and_incumbent_seconds"]==add
            assert entry["combined_over_ground"]==(a+add)/fastest
        for k in (*ORDERS,12):
            assert s["static_exclusions"][str(k)]==sum(len(r["screens"][str(k)]["exclusions"]) for r in group)
    primary={str(k):sum(len(r["screens"][str(k)]["exclusions"]) for r in rows[:24]) for k in (*ORDERS,12)}
    summary=result["summary"]
    assert primary==summary["primary_static_exclusions"]
    assert summary["utility_gate"]==(primary["12"]>0 and primary["6"]*5>=primary["12"]*4)
    ten=summary["by_size"]["10"]["timing_by_order"]
    assert summary["cheap_prefix_gate"]==(ten["6"]["sparse_over_cycle"]>=2)
    for k in ORDERS:
        assert summary["practical_acquisition"][str(k)]==(ten[str(k)]["acquire_over_ground"]<=1)
        assert summary["practical_combined"][str(k)]==(ten[str(k)]["combined_over_ground"]<=1)
    out=dict(passed=True,archived_cases=66,fresh_cases=30,archived_spin_moment_entries=arc_entries,
             fresh_spin_moment_entries=fresh_entries,weight_polynomial_entries_checked=poly_entries,
             fresh_order_two_decisions_checked=orders2,fresh_full_static_exclusions=exclusions_checked,
             all_timing_and_gate_arithmetic_checked=True,results_sha256=sha(HERE/"results.json"))
    with (HERE/"verification.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump(out,f,indent=1);f.write("\n")
    print(out)


if __name__=="__main__":main()
