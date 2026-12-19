"""Read-only check of the published-in-draft tables, not a research runner."""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path
from math import comb

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]/"research/arithmetic-spectrum-20261219"
LPS=BASE/"lps-arithmetic-study-20261219"
IR=BASE/"lps-irreducible-sectors-20261219"
MIX=BASE/"lps-mixed-product-study-20261219"
SEQ=BASE/"lps-sequential-certification-20261219"
def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def manifest(root):
    n=0
    for line in (root/"SHA256SUMS").read_text().splitlines():
        h,name=line.split("  ",1)
        p=(root/name).resolve()
        assert p.is_relative_to(root.resolve()) and sha(p)==h,name
        n+=1
    return n

def main():
    verified=sum(manifest(r) for r in (LPS,IR,MIX,SEQ))
    assert verified==46+41+193+62
    # Earlier abelian correction and the four certified LPS baselines.
    ab=load(BASE/"arithmetic-spectrum-revisit-20261219"/"walk_certificate.json")
    assert [g["violations"] for g in ab["graphs"]]==[0,0,0,24]
    old=load(LPS/"receipts/baseline-passed.json")
    assert [(g["vertices"],g["degree"],g["counts"]) for g in old]==[
        (2184,6,[0,2182,0]),(2448,14,[0,2447,0])]
    new=load(MIX/"receipts/OUTCOMES.json")
    assert new["graph_counts"][0]=={"name":"lps-5-17","counts":[0,4894,0],"vertices":4896}
    seq=load(SEQ/"receipts/OUTCOMES.json")
    assert seq["graph_counts"][0]=={"name":"lps-5-29","counts":[0,12179,0]}
    # Matched graph counterexample and explicit pairs.
    d=LPS/"receipts"
    h,l=[list(map(int,(d/(n+"-walks.txt")).read_text().split())) for n in ("H-43","L-0")]
    assert h[:8]==l[:8]==[1,0,6,0,66,0,888,0] and (h[8],l[8])==(13682,13634)
    b={r["name"]:r["outward_decimal"] for r in load(d/"postcheck.json")["validation"]}
    assert [b[k] for k in ("lps-5-13","H-43","L-0")]==[
        ["4.249720849","4.249720850"],["4.445540918","4.445540919"],["4.555252843","4.555252844"]]
    pairs=load(d/"perturbations-pinned.json")
    assert pairs["removed"]==[[1,0,0,6],[1,0,0,11]]
    assert pairs["retained"]==[[1,2,11,1],[1,3,3,1],[1,10,10,1],[1,11,2,1]]
    assert [r["pair"] for r in pairs["selected"] if r["name"] in ("H-43","L-0")]==[
        [[1,11,0,11],[1,12,0,6]],[[0,1,5,3],[1,4,7,0]]]
    sectors=load(IR/"receipts/sector-results.json")
    assert sectors["R1"] and sectors["R2"] and sectors["R3"]
    assert sectors["class_walk_values_verified"]==6601
    assert sum(g["sector_count"] for g in sectors["graphs"])==161
    pairs_ids=[("F08.1","F08.2"),("F09.3","F10.3"),("F09.2","F10.1")]
    expected={"H-0":[0,0,0],"H-14":[28,24,0],"H-28":[28,24,0],"H-43":[0,0,0],
              "L-0":[28,0,0],"L-14":[0,0,24],"L-28":[0,0,24],"L-43":[0,0,0]}
    for g in sectors["graphs"][3:]:
        r=[sum(s["regular_counts"][0] for s in g["sectors"] if s["sector"] in ids) for ids in pairs_ids]
        assert r==expected[g["name"]] and sum(r)==g["nontrivial_counts"][0]
    assert load(IR/"receipts/torus-check.json")["class_entries_verified"]==225
    assert load(MIX/"receipts/torus-labels-17.json")["class_entries_verified"]==361
    # Frozen prediction and all five held-out confusion matrices.
    frozen=load(MIX/"receipts/PREDICTION.json")
    assert sha(MIX/"receipts/PREDICTION.json")==new["freeze_sha256"]
    assert [frozen["thresholds"][k] for k in ("A","B","C","E")]==[
        "316896/524761","19932195/1048576","9135299/524288","7040439/1048576"]
    s=new["scores"]["deduplicated"]
    for k,want in (("A",(11,12,48,1)),("B",(6,0,60,6)),("C",(9,2,58,3)),
                   ("E",(6,5,55,6)),("always-safe",(0,0,60,12))):
        assert tuple(s[k][x] for x in ("TP","FP","TN","FN"))==want
    sr=s["selective"]
    assert (sr["decisions"],sr["abstentions"],sr["true_fails"],sr["true_safes"],
            sr["false_fails"],sr["false_safes"])==(37,35,3,34,0,0)
    # Exact final worked example: compute only from the existing moments.
    early=load(SEQ/"receipts/EARLY.json")
    assert sha(SEQ/"receipts/EARLY.json")==seq["freeze_sha256"]
    example=next(a for a in early["cases"] if a["name"]=="H-0")
    m=[F(v[0]) for v in example["moments"]["F02"][:6]]
    assert m==[28,164,1812,23618,330980,4827214] and m[5]>20**5
    c=[F(12057739,109099619),F(-9364346,109099619),F(710822,109099619)]
    shift=[sum(c[i]*comb(i,j)*20**(i-j) for i in range(j,3)) for j in range(3)]
    assert shift==[1,F(19068534,109099619),F(710822,109099619)]
    trace=sum(c[i]*c[j]*m[i+j] for i in range(3) for j in range(3))
    assert trace==F(89873412,109099619)<1
    assert sum(F(15*y-163,137)**2 for y in (9,9,16,16))==F(98,137)
    # Exact final coverage and graph counts, including controls.
    assert all(seq[k] for k in ("Q0","Q1","Q2","Q3"))
    d=seq["deduplicated"];assert (d["n"],d["failing"])==(96,20)
    assert [x["moment_calls"] for x in d["P"]["coverage"]]==[0,0,24,61,84,94,95,95]
    assert [x["moment_calls"] for x in d["W"]["coverage"]]==[0,0,56,83,92,96,96,96]
    assert all(x["moment_errors"]==x["stop_errors"]==0 for k in ("P","W") for x in d[k]["coverage"])
    assert [d[k]["sum_stop"] for k in ("P","W")]==[1598,1230]
    assert d["full_only"]["sum_budget"]==5520
    assert [sum(d[k]["graph_max"].values()) for k in ("P","W","full_only")]==[200,146,360]
    assert d["W"]["stop_kinds"]=={"polynomial-safe":56,"localizing":20,"power-safe":20}
    assert (seq["early_class_values_verified"],seq["full_class_values_verified"])==(5576,8296)
    names=["lps-5-29","whole-conjugation","H-0","H-53","H-107","L-0","L-161","L-323"]
    want=[0,0,104,104,148,56,84,142];blocks=[0,0,4,4,5,1,1,5]
    maxp=[60,60,28,28,28,60,28,28];maxw=[20,20,28,28,28,20,14,28]
    for name,n,b,p,w in zip(names,want,blocks,maxp,maxw,strict=True):
        q=load(SEQ/("receipts/full/"+name+".json"))
        assert q["nontrivial_counts"]==[n,12179-n,0]
        assert sum(x["truth"] for x in q["rows"])==b
        assert max(x["P"]["stop_budget"] for x in q["rows"])==p
        assert max(x["W"]["stop_budget"] for x in q["rows"])==w
    print("PASS",verified,"artifact hashes; all printed baseline, paired, sector, prediction and sequential tables")
    print("PASS rational worked witness:",trace,"shifted",list(map(str,shift)))
    print("No spectral runners or new scientific experiments were invoked.")

if __name__=="__main__":main()
