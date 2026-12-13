"""Build the Zenodo upload folder for *When the Symmetry Yields* (version 1) from Git.

    python docs/papers/by-enough/symmetry-yields-zenodo/build_package.py OUTPUT_DIRECTORY --rev REV

Everything is read at one explicit commit, never from the working tree. The builder checks
reference blobs, verdicts and private-string exclusions. Archives are deterministic.
The output directory must not exist.
"""
import argparse
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[4]
PAPER = "docs/papers/by-enough"
TEX = f"{PAPER}/when-the-symmetry-yields-draft.tex"
PDF = f"{PAPER}/when-the-symmetry-yields-draft.pdf"
HERE = f"{PAPER}/symmetry-yields-zenodo"
PREFIX = "when-the-symmetry-yields-v1"
TREES = [
    "research/by-enough-incidence-20261210",
    "research/by-enough-slice-incidence-20261210",
    "research/by-enough-physical-strip-20261210",
    "research/by-enough-penalty-continuation-20261210",
    "research/by-enough-transverse-split-20261212",
    "research/by-enough-transverse-certificate-20261212",
    "research/by-enough-finite-gaps-20261213",
    "research/by-enough-detuning-slab-20261213",
    "research/by-enough-detuning-symmetry-20261213",
    "research/by-enough-even-gap-minimum-20261213",
]
EXTRA = [f"{PAPER}/figures/make_fig_avoided_crossing.py", f"{PAPER}/figures/plot_sector_four_gaps.py"]
# Expected verdicts of the principal results and selected refused runs.
RECEIPTS = {
    "research/by-enough-slice-incidence-20261210/slice.json": ("status", "PASS"),
    "research/by-enough-transverse-split-20261212/receipt.json": ("status", "PASS"),
    "research/by-enough-transverse-certificate-20261212/certificate-final.json": ("status", "CERTIFIED"),
    "research/by-enough-transverse-certificate-20261212/receipt.json": ("status", "REFUSED"),
    "research/by-enough-transverse-certificate-20261212/symmetry-receipt.json": ("verdict", "pass"),
    "research/by-enough-transverse-certificate-20261212/crossing-receipt.json": ("verdict", "pass"),
    "research/by-enough-transverse-certificate-20261212/gap-receipt.json": ("verdict", "pass"),
    "research/by-enough-finite-gaps-20261213/receipt.json": ("status", "CERTIFIED"),
    "research/by-enough-detuning-slab-20261213/receipt.json": ("status", "REFUSED"),
    "research/by-enough-detuning-symmetry-20261213/receipt.json": ("status", "CERTIFIED"),
    "research/by-enough-even-gap-minimum-20261213/receipt.json": ("status", "CERTIFIED"),
}
PRIVATE = [rb"bee_davis", rb"alumni\.brown", rb"Pawelko", rb"casmi26", rb"nurdm\b"]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def show(rev, path):
    return git("show", f"{rev}:{path}")


def tracked(rev, prefix):
    return git("ls-tree", "-r", "--name-only", rev, "--", prefix).decode().splitlines()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def archive(files):
    stream = io.BytesIO()
    with ZipFile(stream, "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(files.items()):
            info = ZipInfo(name, (2026, 12, 13, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    payload = stream.getvalue()
    with ZipFile(io.BytesIO(payload)) as z:
        names = z.namelist()
        if len(set(names)) != len(names) or any(PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts
                                                for n in names):
            raise ValueError("unsafe or duplicate archive member")
        if {n: z.read(n) for n in names} != files:
            raise ValueError("archive round trip failed")
    return payload


def rows(files):
    return "".join(f"{digest(d)}  {len(d):>9}  {n}\n" for n, d in sorted(files.items()))


def build(output, rev):
    tex = show(rev, TEX)
    if b"draft" in tex.lower().replace(b"when-the-symmetry-yields-draft", b""):
        raise ValueError("release manuscript still carries a draft marking")
    figures = re.findall(rb"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", tex)
    latex = {TEX: tex, "docs/papers/dgstyle.tex": show(rev, "docs/papers/dgstyle.tex")}
    for reference in re.findall(rb"https://github\.com/nurdymuny/gigi/blob/([^}]+)", tex):
        commit, path = reference.decode().split("/", 1)
        if not re.fullmatch(r"[a-f0-9]{40}", commit):
            raise ValueError(f"Malformed pinned reference: {commit}/{path}")
        show(commit, path)
    for f in figures:
        latex[f"{PAPER}/{f.decode()}"] = show(rev, f"{PAPER}/{f.decode()}")
    latex["README.txt"] = (f"When the Symmetry Yields, version 1. Source: GIGI {rev}.\n"
                           f"From {PAPER}, run pdflatex when-the-symmetry-yields-draft.tex three times.\n").encode()
    code = {}
    for tree in TREES:
        for p in tracked(rev, tree):
            code[p] = show(rev, p)
    for p in EXTRA:
        code[p] = show(rev, p)
    for name in ("code-README.md", "RIGHTS.md", "requirements.txt", "replay.py"):
        code[name if name != "code-README.md" else "README.md"] = show(rev, f"{HERE}/{name}")
    code["LICENSE"] = show(rev, "LICENSE")
    for name in ("LICENSE", "RIGHTS.md"):
        latex[name] = code[name]
    for path, (key, want) in RECEIPTS.items():
        got = json.loads(code[path]).get(key)
        if got != want:
            raise ValueError(f"{path}: {key} = {got!r}, expected {want!r}")
    for name, data in {**latex, **code}.items():
        for pat in PRIVATE:
            if re.search(pat, data, re.IGNORECASE):
                raise ValueError(f"private string {pat!r} in {name}")
    pdf = show(rev, PDF)
    uploads = {f"{PREFIX}.pdf": pdf, f"{PREFIX}-latex.zip": archive(latex), f"{PREFIX}-code-and-data.zip": archive(code)}
    source_url = f"https://github.com/nurdymuny/gigi/tree/{rev}"
    description = show(rev, f"{HERE}/description.html").replace(b"@source-url", source_url.encode())
    metadata = json.loads(show(rev, f"{HERE}/metadata.json").decode()
                          .replace("@source-url", source_url).replace("@source-revision", rev))
    if metadata["metadata"]["description"] != "@description.html":
        raise ValueError("metadata must point at description.html")
    metadata["metadata"]["description"] = description.decode()
    local = {"description.html": description,
             "metadata.json": (json.dumps(metadata, indent=2, ensure_ascii=False) + "\n").encode(),
             "UPLOAD.md": show(rev, f"{HERE}/UPLOAD.md")}
    manifest = (f"# When the Symmetry Yields | Zenodo version 1\n# GIGI source: {rev}\n"
                "# SHA-256  bytes  file\n\nZenodo payloads (plus this manifest)\n" + rows(uploads)
                + "\nLocal form inputs (not deposit payloads)\n" + rows(local)
                + f"\nLaTeX archive contents ({len(latex)} files)\n" + rows(latex)
                + f"\nCode and data archive contents ({len(code)} files)\n" + rows(code))
    output.mkdir(parents=True)
    for name, data in {**uploads, **local, "MANIFEST.txt": manifest.encode()}.items():
        (output / name).write_bytes(data)
    print(f"{len(latex)} LaTeX and {len(code)} code/evidence members -> {output}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("output", type=Path)
    ap.add_argument("--rev", required=True)
    args = ap.parse_args()
    build(args.output, git("rev-parse", "--verify", f"{args.rev}^{{commit}}").decode().strip())


if __name__ == "__main__":
    main()
