"""Build the version-1 deposit from pinned Git blobs; no research runners."""
import argparse
import datetime as dt
import hashlib
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile

PIN = "44e050afdc06f43aca9a805d3c26f07b850989e9"
HERE = Path(__file__).resolve().parent
PAPER = "docs/papers/which-walks-are-enough"
DATA = "research/arithmetic-spectrum-20261219"
NOTES = "docs/research/arithmetic-spectrum-20261219"
STEM = "which-walks-are-enough"
STAMP = (2026, 12, 19, 0, 0, 0)
EPOCH = str(int(dt.datetime(*STAMP, tzinfo=dt.timezone.utc).timestamp()))


def check(condition, message):
    if not condition:
        raise RuntimeError(message)
    print("PASS:", message, flush=True)


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def pinned_files(*paths):
    raw = git("-c", "core.autocrlf=false", "-c", "core.eol=lf", "archive",
              "--format=tar", PIN, "--", *paths)
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        files = {m.name: archive.extractfile(m).read() for m in archive.getmembers() if m.isfile()}
    blobs = {}
    for entry in git("ls-tree", "-rz", PIN, "--", *paths).split(b"\0"):
        if entry:
            meta, path = entry.split(b"\t", 1)
            blobs[path.decode()] = meta.split()[2].decode()
    check(files.keys() == blobs.keys() and all(
        hashlib.sha1(f"blob {len(v)}\0".encode() + v).hexdigest() == blobs[k]
        for k, v in files.items()), f"{len(files)} archived members match their pinned Git blobs")
    return files


def privacy(files):
    pattern = re.compile(rb"(?i)(?:[\\/]+users[\\/]+|/home/|\b(?:chatgpt|claude|fable|codex)\b)")
    flagged = [k for k, v in files.items() if pattern.search(k.encode()) or pattern.search(v)]
    check(not flagged, "privacy and attribution scan" if not flagged else f"unexpected content in {flagged}")


def write_zip(path, root, files):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in sorted(files.items()):
            entry = zipfile.ZipInfo(f"{root}/{name}", date_time=STAMP)
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o644 << 16
            z.writestr(entry, content)


def run(args, cwd, env=None):
    r = subprocess.run(args, cwd=cwd, capture_output=True, env=env)
    if r.returncode:
        sys.stderr.buffer.write(r.stdout[-3000:] + r.stderr[-3000:])
        raise RuntimeError(f"failed: {args[0]}")
    return r.stdout


def packaging_text(name):
    return (HERE / name).read_text(encoding="utf-8").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outdir", type=Path)
    args = parser.parse_args()
    up = args.outdir.expanduser().resolve() / "zenodo-upload"
    if up.exists() and any(up.iterdir()):
        raise RuntimeError(f"output directory is not empty: {up}")
    up.mkdir(parents=True, exist_ok=True)
    os.chdir(git("rev-parse", "--show-toplevel").decode().strip())
    all_files = pinned_files(PAPER, DATA, NOTES, "docs/papers/dgstyle.tex", "LICENSE")
    privacy(all_files)
    pdf = all_files.pop(f"{PAPER}/paper.pdf")
    rights = {"RIGHTS.md": packaging_text("RIGHTS.md"), "LICENSE-GIGI.txt": all_files.pop("LICENSE")}
    check(PIN.encode() in rights["RIGHTS.md"], "rights file pins the manuscript revision")
    latex = {k: v for k, v in all_files.items() if k.startswith(PAPER + "/") or k == "docs/papers/dgstyle.tex"}
    latex.update(rights)
    code = all_files | rights | {"README.md": packaging_text("code-README.md"),
                                 "requirements.txt": packaging_text("requirements.txt")}
    privacy(latex)
    privacy(code)
    zl = up / f"{STEM}-latex.zip"
    zc = up / f"{STEM}-code-and-data.zip"
    write_zip(zl, f"{STEM}-latex", latex)
    write_zip(zc, f"{STEM}-code-and-data", code)

    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        for zpath in (zl, zc):
            with zipfile.ZipFile(zpath) as archive:
                check(archive.testzip() is None, f"{zpath.name}: ZIP CRCs verified")
                archive.extractall(tmp)
        src = tmp / f"{STEM}-latex" / PAPER
        env = os.environ | {"SOURCE_DATE_EPOCH": EPOCH, "FORCE_SOURCE_DATE": "1"}
        for _ in range(2):
            run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "paper.tex"], src, env)
        log = (src / "paper.log").read_text(errors="replace")
        check(not re.search(r"LaTeX Warning|Package .* Warning|Overfull|Underfull|^!", log, re.M),
              "LaTeX compiles from its archive without warnings")
        pinned_pdf = tmp / "pinned.pdf"
        pinned_pdf.write_bytes(pdf)
        rendered_text = run(["pdftotext", "-layout", str(src / "paper.pdf"), "-"], tmp)
        pinned_text = run(["pdftotext", "-layout", str(pinned_pdf), "-"], tmp)
        check(rendered_text == pinned_text, "fresh PDF text and layout agree with reviewed pinned PDF")
        privacy({"paper.pdf (extracted text)": pinned_text})
        print("Fresh PDF byte identity:", (src / "paper.pdf").read_bytes() == pdf)
        (up / f"{STEM}.pdf").write_bytes(pdf)
        cr = tmp / f"{STEM}-code-and-data" / PAPER
        receipt_output = run([sys.executable, "-B", "check_receipts.py"], cr)
        check(b"PASS 342 artifact hashes" in receipt_output and b"89873412/109099619" in receipt_output,
              "archived receipt verifier: 342 hashes, tables and exact rational witness")
        saved = {name: (cr / "figures" / name).read_bytes() for name in ("paired.pdf", "coverage.pdf")}
        run([sys.executable, "-B", "make_figures.py"], cr)
        check(all((cr / "figures" / name).read_bytes() == data for name, data in saved.items()),
              "both figures regenerate byte for byte from saved data")
        print(receipt_output.decode().strip(), flush=True)

    lines = ["Which Walks Are Enough? -- version 1",
             f"Manuscript pin: {PIN}", "Research evidence pin: 156a530419190464bac03a3c4d1265838674f95d",
             "Checks: exact Git blobs; ZIP CRCs; clean source build; reviewed PDF text/layout;",
             "342 receipt hashes, numerical tables and rational witness; saved figures byte-identical.",
             "No new scientific runs or rescoring.", "", "file  bytes  sha256  md5"]
    for p in (up / f"{STEM}.pdf", zl, zc):
        data = p.read_bytes()
        lines.append(f"{p.name}  {len(data)}  {hashlib.sha256(data).hexdigest()}  {hashlib.md5(data).hexdigest()}")
    (up / "MANIFEST.txt").write_bytes(("\n".join(lines) + "\n").encode())
    print("built:", up)


if __name__ == "__main__":
    main()
