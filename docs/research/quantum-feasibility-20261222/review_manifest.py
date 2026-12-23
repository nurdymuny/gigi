"""Archive the added note without rewriting the first-run integrity manifest."""
import argparse
import hashlib
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
NAMES=(".gitattributes",".gitignore","RESEARCH-NOTE.md","archive_diagnosis.py",
       "archive-diagnosis.json","locality_check.py","locality-check.json","review_manifest.py","SHA256SUMS")


def digest(data): return hashlib.sha256(data).hexdigest()


def read_manifest(name):
    return [line.split("  ",1) for line in (HERE/name).read_text(encoding="utf-8").splitlines() if line]


def local(name): return (HERE/name).read_bytes()


def check(entries,reader):
    for sha,name in entries:
        assert digest(reader(name))==sha, f"byte mismatch: {name}"


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--index",action="store_true");p.add_argument("--refresh",action="store_true");args=p.parse_args()
    originals=read_manifest("SHA256SUMS")
    check(originals,local)
    expected="".join(f"{digest(local(name))}  {name}\n" for name in sorted(NAMES)).encode("utf-8")
    target=HERE/"REVIEW-SHA256SUMS"
    if target.exists() and not args.refresh: assert target.read_bytes()==expected
    else: target.write_bytes(expected)
    added=read_manifest("REVIEW-SHA256SUMS")
    check(added,local)
    if args.index:
        prefix=subprocess.check_output(["git","rev-parse","--show-prefix"],cwd=HERE,text=True).strip()
        def staged(name): return subprocess.check_output(["git","show",f":{prefix}{name}"],cwd=HERE)
        check(originals,staged);check(added,staged)
        assert staged("REVIEW-SHA256SUMS")==target.read_bytes()
    print(f"PASS {len(originals)} original files and {len(added)} review entries"+("; staged bytes verified" if args.index else ""))
