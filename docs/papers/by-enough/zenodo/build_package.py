"""Build the By Enough v2 upload folder from Git and the verified v1.1 archive."""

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
ZENODO = f"{PAPER}/zenodo"
CHECKS = f"{PAPER}/independent"
PRIOR = "bf9df41298922719286ac75c46b61d9cf633ba16cc8ad5f28166ad9b7e3f8ffb"
LEAN = "b4933969de5b01e6f51ce65a289313a1f3fa2eb8"
SIGMA = "f370157fe06b7d0191f91d9aa4c2ac9e64ecf211"
PREFIX = "by-enough-v2"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def show(revision, path):
    return git("show", f"{revision}:{path}")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def archive_members(data):
    with ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
        if len(set(names)) != len(names) or any(
            PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts
            or ":" in name or "\\" in name or name.endswith("/") for name in names
        ):
            raise ValueError("unsafe or duplicate archive member")
        return {name: z.read(name) for name in names}


def archive_bytes(files):
    stream = io.BytesIO()
    with ZipFile(stream, "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(files.items()):
            entry = ZipInfo(name, (2026, 12, 3, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    payload = stream.getvalue()
    if archive_members(payload) != files:
        raise ValueError("archive round-trip mismatch")
    return payload


def add(entries, revision, paths):
    for path in paths:
        data = show(revision, path)
        if path in entries and entries[path] != data:
            raise ValueError(f"would overwrite frozen payload: {path}")
        entries[path] = data


def latex_sources(revision):
    tex = show(revision, f"{PAPER}/paper.tex")
    figures = re.findall(rb"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", tex)
    if rb"(version 2)" not in tex or len(figures) != 7:
        raise ValueError("unexpected manuscript version or figure count")
    files = {}
    add(files, revision, [
        f"{PAPER}/paper.tex", "docs/papers/dgstyle.tex",
        *(f"{PAPER}/{name.decode('ascii')}" for name in figures),
    ])
    files["README.txt"] = (
        f"By Enough, But Not Too Much, version 2.\nSource: GIGI {revision}\n"
        f"From {PAPER}, run pdflatex paper.tex twice (or use latexmk -pdf paper.tex).\n"
    ).encode()
    return tex, files


def code_sources(revision, prior, tex):
    if digest(prior) != PRIOR:
        raise ValueError("v1.1 code archive does not match the published manifest")
    entries = archive_members(prior)
    for path in ("README.md", "requirements.txt"):
        entries[f"archive-v1.1/{path}"] = entries.pop(path)
    entries["README.md"] = show(revision, f"{ZENODO}/code-README.md")
    entries["requirements.txt"] = entries["archive-v1.1/requirements.txt"].rstrip() + b"\nmatplotlib\n"
    add(entries, revision, [
        "scripts/helike_curl_spectrum.py", "scripts/test_helike_curl_spectrum.py",
        "scripts/helike_ladder_figures.py", "scripts/helike_ladder_receipt.py",
        "research/helike-ladder-20261124/ladder.json",
        "research/helike-ladder-20261124/figures/coverage_cache.json",
        *(f"{CHECKS}/{name}" for name in (
            "README.md", "audit_revision.py", "audit_revision.json",
            "by_enough_check.py", "by_enough_check_log.txt", "by_enough_check_receipt.json",
        )),
    ])
    add(entries, SIGMA, [
        "research/gauge-observer-20261202/sigma.py",
        "research/gauge-observer-20261202/sigma.json",
        "research/charge-parity-20261202/sectors.py",
        "scripts/ricci_su3_test2_family.py", "scripts/ricci_su2_spin_sector.py",
        "scripts/ricci_su2_exact_edge.py",
        "docs/research/positive-x-loses-gauge-invariantly-proof-prereg-2026-12-02.md",
        "docs/research/positive-x-loses-gauge-invariantly-results-2026-12-02.md",
    ])
    base = "docs/papers/berger-spectrum/lean"
    for name in ("Helike/Edge.lean", "Helike/Price.lean", "lake-manifest.json", "lean-toolchain"):
        entries[f"lean/{name}"] = show(LEAN, f"{base}/{name}")
    entries["lean/lakefile.toml"] = b"""name = "helike"
version = "0.1.0"
defaultTargets = ["Helike"]

[[require]]
name = "mathlib"
scope = "leanprover-community"
rev = "v4.36.0"

[[lean_lib]]
name = "Helike"
roots = ["Helike.Edge", "Helike.Price"]
"""
    cites = {p.decode() for p in re.findall(rb"\\path\{([^}]+\.py)\}", tex)}
    missing = {p for p in cites if p not in entries and not (
        "/" not in p and any(name.endswith("/" + p) for name in entries)
    )}
    if missing:
        raise ValueError(f"unpackaged manuscript scripts: {sorted(missing)}")
    review = json.loads(entries[f"{CHECKS}/by_enough_check_receipt.json"])
    audit = json.loads(entries[f"{CHECKS}/audit_revision.json"])
    if (review["script_sha256"] != digest(entries[f"{CHECKS}/by_enough_check.py"])
            or review["gates"] != 131 or review["passed"] != 131 or review["failed"] != 0
            or len(review["checks"]) != 131 or not all(row["ok"] for row in review["checks"])):
        raise ValueError("independent review receipt does not match")
    if audit["status"] != "pass" or any(
        digest(entries[f"research/edge-theorem-20261121/{name}"]) != sha
        for name, sha in audit["input_sha256"].items()
    ):
        raise ValueError("revision audit is not tied to the packaged inputs")
    return entries


def rows(files):
    return "".join(f"{digest(data)}  {len(data):>9}  {name}\n" for name, data in sorted(files.items()))


def emit(output, prior, revision):
    tex, latex = latex_sources(revision)
    code = code_sources(revision, prior, tex)
    pdf = show(revision, f"{PAPER}/paper.pdf")
    if not pdf.startswith(b"%PDF-"):
        raise ValueError("expected a frozen release PDF")
    uploads = {
        "paper.pdf": pdf,
        f"{PREFIX}-latex.zip": archive_bytes(latex),
        f"{PREFIX}-code-and-data.zip": archive_bytes(code),
    }
    description = show(revision, f"{ZENODO}/description.html")
    metadata = json.loads(show(revision, f"{ZENODO}/metadata.json"))
    if (metadata["metadata"]["version"], metadata["metadata"]["description"]) != ("2", "@description.html"):
        raise ValueError("expected v2 metadata and source description")
    metadata["metadata"]["description"] = description.decode()
    local = {
        "description.html": description,
        "metadata.json": (json.dumps(metadata, indent=2, ensure_ascii=False) + "\n").encode(),
        "UPLOAD.md": show(revision, f"{ZENODO}/UPLOAD.md"),
    }
    manifest = (
        "# By Enough, But Not Too Much | version 2\n"
        f"# GIGI source: {revision}\n"
        f"# Predecessor code archive: doi:10.5281/zenodo.24472821; SHA-256 {PRIOR}\n"
        f"# Lean source: {LEAN}\n# Positive-x projection check source: {SIGMA}\n"
        "# SHA-256  bytes  file\n\n"
        "Zenodo payloads (plus this manifest)\n" + rows(uploads)
        + "\nLocal form inputs (not deposit payloads)\n" + rows(local)
        + f"\nLaTeX archive contents ({len(latex)} files)\n" + rows(latex)
        + f"\nCode and data archive contents ({len(code)} files)\n" + rows(code)
    )
    output.mkdir(parents=True)
    for name, data in {**uploads, **local, "MANIFEST.txt": manifest.encode()}.items():
        (output / name).write_bytes(data)
    print(f"Verified {len(latex)} LaTeX and {len(code)} code/evidence members: {output}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    ap.add_argument("prior_code_zip", type=Path)
    ap.add_argument("--rev", default="edge-paper-v2")
    args = ap.parse_args()
    revision = git("rev-parse", "--verify", f"{args.rev}^{{commit}}").decode().strip()
    emit(args.output, args.prior_code_zip.read_bytes(), revision)


if __name__ == "__main__":
    main()
