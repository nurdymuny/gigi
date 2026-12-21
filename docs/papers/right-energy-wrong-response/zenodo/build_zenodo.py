"""Build deterministic Zenodo upload artifacts from reviewed git blobs only."""
import hashlib
import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path

PIN="38c292af470743d719b5b82a20963f188537482b"
REL="docs/papers/right-energy-wrong-response"
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
SLUG="right-energy-wrong-response"


def blob(path):
    return subprocess.check_output(["git","show",f"{PIN}:{path}"],cwd=ROOT)


def h(data):
    return hashlib.sha256(data).hexdigest()


def archive(files):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,12,20,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    data=b.getvalue()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert z.testzip() is None
        assert {n:z.read(n) for n in z.namelist()}==files
    return data


def main(out):
    sums=blob(REL+"/SHA256SUMS")
    expected=dict((name,sha) for sha,name in (line.split("  ",1) for line in sums.decode().splitlines()))
    files={name:blob(REL+"/"+name) for name in expected}
    assert len(files)==26 and all(h(v)==expected[k] for k,v in files.items())
    files["SHA256SUMS"]=sums
    # Check exact original study evidence against the prior review commit.
    changed={"README.md","REVIEW.md","paper.tex","paper.pdf","SHA256SUMS"}
    for n,b in files.items():
        if n not in changed:
            original=subprocess.check_output(["git","show",f"c332028d:{REL}/{n}"],cwd=ROOT)
            assert b==original,n
    text=files["paper.tex"].decode()
    assert "This work received no funding. The author declares no competing interests." in text
    assert "version 1" in text and "private working draft" not in text
    rights=(HERE/"RIGHTS.md").read_bytes()
    license_=blob("LICENSE")
    latex={n:files[n] for n in ("paper.tex","floor-response.pdf","dgstyle.tex")}
    latex.update({"RIGHTS.md":rights,"LICENSE-GIGI.txt":license_})
    evidence=dict(files,**{"RIGHTS.md":rights,"LICENSE-GIGI.txt":license_,"REPRODUCE.md":(HERE/"REPRODUCE.md").read_bytes()})
    for name,data in evidence.items():
        if name.endswith((".md",".tex",".json",".py",".log",".txt")):
            lower=data.lower()
            assert b"c:/users/" not in lower and b"c:\\users\\" not in lower and b"/users/" not in lower,name
    payload={SLUG+".pdf":files["paper.pdf"],SLUG+"-latex.zip":archive(latex),
             SLUG+"-code-and-data.zip":archive(evidence)}
    manifest=(f"Version 1 manuscript and evidence pin: {PIN}\n"
              +"SHA256  Filename\n"+"".join(f"{h(v)}  {k}\n" for k,v in sorted(payload.items()))).encode()
    payload["MANIFEST.txt"]=manifest
    out=Path(out).resolve()
    out.mkdir(parents=True,exist_ok=False)
    for n,b in payload.items():
        (out/n).write_bytes(b)
        assert h((out/n).read_bytes())==h(b)
    print(json.dumps({n:{"bytes":len(b),"sha256":h(b)} for n,b in payload.items()},indent=2))


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: build_zenodo.py NEW_OUTPUT_DIRECTORY")
    main(sys.argv[1])
