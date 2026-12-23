"""Descriptive arithmetic on existing receipts only; no new spectral or circuit runs.

The exact rival floor is used only to compute an oracle eligibility ceiling.
No changed-threshold moment certificate is evaluated here.
"""
from fractions import Fraction
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE=HERE/"results.json"
OUTPUT=HERE/"archive-diagnosis.json"
LADDER=(1,2,4,6,8,10)
MARGINS=(0,.05,.1)


def build(data):
    rows=[]
    for case in data["rows"]:
        plus,minus=(case["sectors"][p] for p in ("1","-1"))
        def incumbent(s): return Fraction(s["seeds"][s["chosen"]]["trial_energy"])
        p,m=incumbent(plus),incumbent(minus)
        leader,rival,sign=(plus,minus,1) if p<=m else (minus,plus,-1)
        u=min(p,m)
        ground=min(plus["floor"],minus["floor"])
        opposing_floor=max(plus["floor"],minus["floor"])
        bounds={str(e["r"]):min(float(u),e["energy"]) for e in leader["seeds"][leader["chosen"]]["trotter"]}
        assert set(bounds)==set(map(str,LADDER))
        gap=opposing_floor-ground
        rows.append(dict(id=case["id"],initial_incumbent=str(u),trial_tie=p==m,
                         first_sector=sign,first_sector_is_lower=leader["floor"]<rival["floor"],
                         exact_truth_ground=ground,exact_truth_rival_of_first=rival["floor"],
                         truth_sector_gap=gap,trial_excess=float(u)-ground,
                         best_possible_original_margin=opposing_floor-float(u),
                         prefix_ritz_numeric_upper_candidates=bounds,
                         rival_minus_numeric_candidate={k:rival["floor"]-v for k,v in bounds.items()}))
    counts={str(margin):{str(k):sum(r["rival_minus_numeric_candidate"][str(k)]>margin for r in rows)
                         for k in LADDER} for margin in MARGINS}
    return dict(status="retrospective numeric oracle ceiling, not a certificate or new protocol",
                source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                first_sector_is_lower=sum(r["first_sector_is_lower"] for r in rows),
                initial_trial_ties=sum(r["trial_tie"] for r in rows),
                original_strictly_excludable=sum(r["best_possible_original_margin"]>0 for r in rows),
                prefix_eligibility_counts_by_numeric_margin=counts,rows=rows)


if __name__=="__main__":
    result=build(json.loads(SOURCE.read_text(encoding="utf-8")))
    text=json.dumps(result,indent=2,allow_nan=False)+"\n"
    if OUTPUT.exists():
        assert OUTPUT.read_bytes()==text.encode("utf-8")
        print("Archive diagnostic reproduced byte for byte")
    else:
        OUTPUT.write_bytes(text.encode("utf-8"))
        print("Archive diagnostic written")
    print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2))
