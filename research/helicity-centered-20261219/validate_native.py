"""Compare native direct tensor reads with independently filtered receipts."""
import json
import math
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent


def main():
    source=json.loads((HERE/"receipts/study.json").read_text(encoding="utf-8"))
    expected={}
    for row in source["integers"]:
        for phase in ("base","gauge"):
            vals={k:v for k,v in row[phase].items() if k!="mutant_numerator"}
            vals["native_original"]=vals["original"]
            expected[row["name"],row["L"],phase]=(vals,True)
    for row in source["oblique"]+source["no-head-phase"]:
        for phase in ("base","gauge"):
            vals=dict(row[phase])
            vals["native_original"]=vals["original"]
            expected[row["name"],row["L"],phase]=(vals,False)
    native={}
    for line in Path(sys.argv[1]).read_text(encoding="utf-8-sig").splitlines():
        if "CENTERED_ROW " in line:
            r=json.loads(line.partition("CENTERED_ROW ")[2])
            k=r["name"],r["L"],r["phase"]
            if k in native:
                raise RuntimeError(f"duplicate native row {k}")
            native[k]=r
    rows=[]
    for k,(target,integer) in expected.items():
        if k not in native:
            continue
        r=native[k]
        errors={f:abs(r[f]-v) for f,v in target.items()}
        passed=all(math.isfinite(r[f]) and errors[f]<=(0 if integer else 1e-9*max(1,abs(v)))
                   for f,v in target.items())
        rows.append({"name":k[0],"L":k[1],"phase":k[2],"integer":integer,
                     "native":r,"reference":target,"absolute_differences":errors,"pass":passed})
    passed=expected.keys()==native.keys() and all(r["pass"] for r in rows)
    out=HERE/"receipts/native-comparison.json"
    if out.exists():
        raise RuntimeError("preserve previous receipt")
    out.write_text(json.dumps({"expected":len(expected),"actual":len(native),
                               "missing":[list(k) for k in expected.keys()-native.keys()],
                               "unexpected":[list(k) for k in native.keys()-expected.keys()],
                               "rows":rows,"C4":passed},indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(f"{sum(r['pass'] for r in rows)}/{len(expected)} native rows, C4={passed}")
    return 0 if passed else 1


if __name__=="__main__":
    sys.exit(main())
