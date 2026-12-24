"""Run the registered arithmetic gate and fixed-input checks."""
from pathlib import Path
import hashlib
import json
import runpy
import small
import replay
import check


def main():
    root = Path(__file__).resolve().parent
    runpy.run_path(str(root/"bounds.py"))
    check.controls()
    receipt = dict(small=[],large=[],mutation="rejected")
    for name,n,F in small.cases():
        row,faces = small.measure(name,n,F)
        for a,b,u in faces:
            check.check(F,a,b,u)
        receipt["small"].append(row)
        print(name,row["levels"],row["hist"],flush=True)
    for n in (1000,2000):
        for seed in (1,2):
            row = replay.measure(n,seed)
            receipt["large"].append(row)
            print(n,seed,row["flips"],row.get("distance"),
                  [{k:v for k,v in s.items() if k not in ("bits","face")}
                   for s in row["solutions"]],flush=True)
    data = json.dumps(receipt,sort_keys=True,indent=2).encode()+b"\n"
    (root/"receipt.json").write_bytes(data)
    print("PASS",hashlib.sha256(data).hexdigest())


if __name__=="__main__":
    main()
