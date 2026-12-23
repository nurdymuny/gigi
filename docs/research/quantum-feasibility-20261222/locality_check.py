"""Check the locality/matching identity against the already archived moments.

No new Hamiltonian assembly, eigensolve, walk query or quantum simulation.
"""
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE=HERE/"results.json"


def matching_sum(vertices,weights):
    if not vertices:
        return 1
    i,*rest=vertices
    return sum(weights.get((i,j),0)*matching_sum([x for x in rest if x!=j],weights) for j in rest)


def check(rows):
    out=[]
    for case in rows:
        n=case["n"]; k=n//2
        p,m=(list(map(int,case["sectors"][s]["screen"]["m"])) for s in ("1","-1"))
        assert p[:k]==m[:k]
        weights={(i,j):w for i,j,w in case["edges"]}
        signed=matching_sum(list(range(n)),weights)
        predicted=(-4)**k*math.factorial(k)*signed
        observed=p[k]-m[k]
        assert predicted==observed
        first=next((j for j,(a,b) in enumerate(zip(p,m,strict=True)) if a!=b),None)
        assert first is None or first>=k
        out.append(dict(id=case["id"],n=n,first_possible=k,first_observed=first,
                        signed_weighted_matching_sum=signed,predicted_first_possible_contrast=str(predicted),
                        archived_first_possible_contrast=str(observed)))
    return out


if __name__=="__main__":
    rows=check(json.loads(SOURCE.read_text(encoding="utf-8"))["rows"])
    counts=Counter(f"n{r['n']}-order{r['first_observed']}" for r in rows)
    report=dict(status="analytic identity checked against existing archived moments only",
                source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                pass_gate=True,checked_cases=len(rows),first_contrast_counts=dict(sorted(counts.items())),rows=rows)
    raw=(json.dumps(report,indent=2)+"\n").encode("utf-8")
    path=HERE/"locality-check.json"
    if path.exists(): assert path.read_bytes()==raw
    else: path.write_bytes(raw)
    print(report["first_contrast_counts"])
    print("zero leading contrast",[r["id"] for r in rows if r["signed_weighted_matching_sum"]==0])
