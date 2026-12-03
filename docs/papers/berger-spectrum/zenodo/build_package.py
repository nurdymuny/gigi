"""Build the Floor Theorem v4 deposit using frozen review and Zenodo inputs."""
import argparse
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCE = "f4ba081097ad4c62e54a94025786d2bd87876454"
PAPER = "docs/papers/berger-spectrum"
PRIOR_DOI = "10.5281/zenodo.24471504"
PRIOR_MD5 = "a075cb562816b5851821eb0a3cc26506"
ZIP_NAME = "floor-theorem-v4-source-and-code.zip"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def blob(relpath):
    return git("show", f"{SOURCE}:{relpath}")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(payload):
    return (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def previous_archive(data):
    if hashlib.md5(data).hexdigest() != PRIOR_MD5:
        raise ValueError("predecessor code archive does not match the Zenodo record")
    with ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or any(
            PurePosixPath(name).is_absolute()
            or ".." in PurePosixPath(name).parts
            or "\\" in name
            or ":" in name
            or name.endswith("/")
            for name in names
        ):
            raise ValueError("unsafe or ambiguous member in the predecessor archive")
        return {name: z.read(name) for name in names}


def add_review_source(entries):
    relpaths = [f"{PAPER}/paper.tex", "docs/papers/dgstyle.tex"]
    relpaths += git(
        "ls-tree", "-r", "--name-only", SOURCE, "--",
        f"{PAPER}/figures", f"{PAPER}/independent"
    ).decode("utf-8").splitlines()
    for path in relpaths:
        if path in entries:
            raise ValueError(f"unexpected path collision: {path}")
        entries[path] = blob(path)

    tex = entries[f"{PAPER}/paper.tex"].decode("utf-8")
    if r"\redlinefalse" not in tex or "(version 4)" not in tex:
        raise ValueError("expected the clean version 4 source")
    figures = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex)
    if len(figures) != 4 or not all(f"{PAPER}/{figure}" in entries for figure in figures):
        raise ValueError("manuscript figure list does not match packaged source")
    missing = {
        path if "/" in path else f"scripts/{path}"
        for path in re.findall(r"\\path\{([^}]+\.py)\}", tex)
    } - entries.keys()
    if missing:
        raise ValueError(f"missing manuscript scripts: {sorted(missing)}")

    base = f"{PAPER}/independent"
    review = json.loads(entries[f"{base}/floor_theorem_check_receipt.json"])
    if (review["script_sha256"] != sha256(entries[f"{base}/floor_theorem_check.py"])
            or review["gates"] != 109 or review["passed"] != 109 or review["failed"] != 0
            or len(review["checks"]) != 109 or not all(check["ok"] for check in review["checks"])):
        raise ValueError("independent review files do not match the manuscript record")


def zipped_bytes(entries):
    buffer = io.BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(entries.items()):
            member = ZipInfo(name, date_time=(2026, 12, 3, 0, 0, 0))
            member.external_attr = 0o100644 << 16
            z.writestr(member, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    payload = buffer.getvalue()
    with ZipFile(io.BytesIO(payload)) as z:
        if z.testzip() is not None or set(z.namelist()) != entries.keys() or any(
            z.read(name) != data for name, data in entries.items()
        ):
            raise ValueError("archive round-trip failed")
    return payload


def emit(out, code_zip):
    prior = code_zip.read_bytes()
    entries = previous_archive(prior)
    for name in ("README.md", "requirements.txt"):
        entries[f"archive-v3/{name}"] = entries.pop(name)
    entries["README.md"] = (HERE / "code-README.md").read_bytes()
    entries["RIGHTS.md"] = (HERE / "RIGHTS.md").read_bytes()
    entries["requirements.txt"] = entries["archive-v3/requirements.txt"].rstrip() + b"\nmatplotlib\n"
    add_review_source(entries)
    pdf = blob(f"{PAPER}/paper_v4.pdf")
    if not pdf.startswith(b"%PDF-"):
        raise ValueError("frozen v4 PDF missing")
    upload = {"paper.pdf": pdf, ZIP_NAME: zipped_bytes(entries)}
    description = (HERE / "description.html").read_text(encoding="utf-8")
    metadata = json.loads((HERE / "metadata.json").read_bytes())
    if metadata["version"] != "4" or metadata["description"] != description:
        raise ValueError("Zenodo metadata does not match the version 4 description")
    local = {
        "description.html": description.encode("utf-8"),
        "metadata.json": json_bytes(metadata),
        "UPLOAD.md": (HERE / "UPLOAD.md").read_bytes(),
    }

    def rows(files):
        return "".join(f"{sha256(data)}  {len(data):>9d}  {name}\n" for name, data in sorted(files.items()))

    manifest = (
        "# The Floor Theorem | Zenodo version 4\n"
        f"# Frozen review source: GIGI {SOURCE}\n"
        f"# Previous code archive: doi:{PRIOR_DOI}; MD5 {PRIOR_MD5}\n"
        f"# Previous code archive SHA-256: {sha256(prior)}\n"
        "# SHA-256  bytes  file\n\n"
        "Upload payloads (plus this manifest)\n" + rows(upload) + "\n"
        "Local form and upload guides (not deposit payloads)\n" + rows(local) + "\n"
        f"ZIP contents ({len(entries)} files)\n" + rows(entries)
    )
    out.mkdir(parents=True, exist_ok=False)
    for name, data in {**upload, **local, "MANIFEST.txt": manifest.encode("utf-8")}.items():
        (out / name).write_bytes(data)
    print(f"Verified {len(entries)} archive members and wrote the deposit at {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("prior_code_zip", type=Path)
    args = parser.parse_args()
    emit(args.output, args.prior_code_zip)


if __name__ == "__main__":
    main()
