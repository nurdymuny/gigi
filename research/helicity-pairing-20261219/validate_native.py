"""Compare native GIGI probe rows against independent registered receipts."""
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: validate_native.py NATIVE_LOG")
    receipt = json.loads((HERE/"receipts/study.json").read_text(encoding="utf-8"))
    expected = {}
    keys = ("original", "shifted", "backward")
    for r in receipt["historical"]:
        expected[r["name"],r["L"],"base"] = ({k:r[k] for k in keys},False)
    for r in [receipt["planted"], *receipt["dense"]]:
        for phase in ("base","gauge"):
            expected[r["name"],r["L"],phase] = (r[phase],True)
    for r in receipt["smooth"]["rows"]:
        for phase in ("base","gauge"):
            expected[r["name"],r["L"],phase] = (r[phase],False)
    native = {}
    raw = Path(sys.argv[1]).read_text(encoding="utf-8-sig", errors="strict")
    for line in raw.splitlines():
        if "HELICITY_PAIRING_ROW " in line:
            row = json.loads(line.partition("HELICITY_PAIRING_ROW ")[2])
            k = (row["name"],row["L"],row["phase"])
            if k in native:
                raise RuntimeError(f"duplicate native row {k}")
            native[k] = row
    rows = []
    for k,(target,exact) in expected.items():
        if k not in native:
            continue
        row = native[k]
        fields = {"native_original":"original","direct_original":"original","shifted":"shifted","backward":"backward"}
        diffs = {f:abs(row[f]-target[t]) for f,t in fields.items()}
        passed = all(math.isfinite(row[f]) and diffs[f] <= (0. if exact else 1e-9*max(1.,abs(target[t])))
                     for f,t in fields.items())
        rows.append({"name":k[0],"L":k[1],"phase":k[2],"exact_integer":exact,
                     "values":row,"python_reference":target,"absolute_differences":diffs,"pass":passed})
    output = {"rows":rows,"expected_rows":len(expected),"actual_rows":len(native),
              "missing":[list(k) for k in expected.keys()-native.keys()],
              "unexpected":[list(k) for k in native.keys()-expected.keys()],
              "pass":expected.keys()==native.keys() and all(r["pass"] for r in rows)}
    out = HERE/"receipts/native-comparison.json"
    if out.exists():
        raise RuntimeError("preserve previous native comparison")
    out.write_text(json.dumps(output,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(f"{len(rows)}/{len(expected)} native rows; {sum(r['pass'] for r in rows)} matched; pass={output['pass']}")
    return 0 if output["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
