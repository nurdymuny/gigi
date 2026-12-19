"""Read-only integrity and gate check of the registered centered study."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REC = HERE/"receipts"


def require(q, reason):
    if not q:
        raise RuntimeError(reason)


def main():
    manifest = {}
    for line in (HERE/"SHA256SUMS").read_text(encoding="utf-8-sig").splitlines():
        digest, name = line.split("  ",1)
        require(Path(name).name==name and name not in manifest,"invalid manifest")
        manifest[name]=digest
    require(set(manifest)=={p.name for p in REC.iterdir() if p.is_file()},"inventory")
    for name,digest in manifest.items():
        require(hashlib.sha256((REC/name).read_bytes()).hexdigest()==digest,name)
    r=json.loads((REC/"study.json").read_text(encoding="utf-8"))
    require(r["registration"]=="435be572c783996f37de94be4cc755c6e146ec41","registration")
    require(r["source"]=="ff87d8e484c922050f43a896e669f83d010c9db4","source")
    require(r["C0"]["pass"] and len(r["C0"]["rows"])==12 and
            all(x["pass"] for x in r["C0"]["rows"]),"C0")
    require(r["C1"] and r["C2"] and r["C3"],"registered gates")
    require([x["L"] for x in r["integers"]]==[3,4,5],"integer inventory")
    for x in r["integers"]:
        d=x["residual_nonzero"]
        require(x["passed"] and x["CG_nonzero"]==d["C8"]==d["C64"]==0 and
                d["original"]>0 and d["mutant"]>0 and
                x["changes"]["C8_numerator"]==x["changes"]["C64_numerator"]==0,"C1")
    require(r["integers"][0]["changes"]["mutant_numerator"]==-1,"mutant")
    n=json.loads((REC/"native-comparison.json").read_text(encoding="utf-8"))
    require(n["C4"] and n["expected"]==n["actual"]==len(n["rows"])==18 and
            not n["missing"] and not n["unexpected"] and all(x["pass"] for x in n["rows"])
            and sum(x["integer"] for x in n["rows"])==6,"C4")
    require("1 passed; 0 failed; 0 ignored" in
            (REC/"native-probe.log").read_text(encoding="utf-8-sig"),"native test")
    native={(x["name"],x["L"],x["phase"]):x["native"] for x in n["rows"]}
    for name in ("oblique","no-head-phase"):
        rows=r[name]
        require([x["L"] for x in rows]==[12,24,48],"wave inventory")
        for x in rows:
            require(x["pass"] and all(x["checks"].values()) and x["max_face_change"]<=1e-12,
                    "smooth checks")
            a=native[name,x["L"],"base"]
            g=native[name,x["L"],"gauge"]
            for stencil in ("C8","C64"):
                require(abs(a[stencil]-x["formula"][stencil])<=1e-9*abs(x["continuum"]),
                        "native Fourier comparison")
                require(abs(g[stencil]-a[stencil])<=1e-10*max(1,abs(a[stencil])),
                        "native gauge comparison")
                require(a[stencil]*x["continuum"]>0,"native sign")
    rows=r["oblique"]
    for stencil,cut in (("C8",.45),("C64",.65)):
        errors=[x["relative_errors"][stencil] for x in rows]
        require(rows[0]["retained_fraction"][stencil]>=cut and errors[-1]<.1 and
                all(errors[i]>=1.5*errors[i+1] for i in range(2)),"C2 accuracy")
        e=r["no-head-phase"][0]["relative_errors"]
        require(e["shifted"]<e[stencil],"C3 counter-control")
    print(f"{len(manifest)} receipt hashes; C0-C4 PASS; 18/18 native rows "
          "(6 exact integer); direct native Fourier/gauge checks PASS.")


if __name__=="__main__":
    main()
