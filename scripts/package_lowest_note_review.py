"""Assemble the December revision from the verified November code deposit and current sources."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from check_lowest_note_pole_handoff import verify_manifest


ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "docs/papers/ym-theory-statement"
PRIOR = "10.5281/zenodo.24599460"
H8 = "research/h8-registered-closure-20261129/receipt.json"
EVIDENCE = [
    H8,
    "research/h8-step3-certified-20261128/receipt.json",
    "research/temple-20261125/cone_temple_c31aab8e.json",
    "research/flux-grid-20261126-gate57/receipt.json",
    "docs/research/helike-flux-background-registration-2026-11-24.md",
    "docs/research/helike-temple-ordering-registration-2026-11-25.md",
    "docs/research/helike-temple-ordering-results-2026-11-25.md",
    "docs/research/helike-sc-lehmann-goerisch-registration-2026-11-25.md",
    "docs/research/helike-sc-R2-interval-lehmann-registration-2026-11-26.md",
    "docs/research/h8-registered-closure-2026-11-29.md",
    "docs/research/h6-wick-triangle-proof-2026-11-27.md",
    "docs/research/h6-wick-triangle-contract-2026-11-27.md",
    "docs/research/lowest-note-pole-review-2026-12-03.md",
    "scripts/check_h8_origin_fock.py",
    "scripts/check_lowest_note_pole_handoff.py",
]
RECEIPT_DIRS = (
    "research/sc-r1-20261125",
    "research/sc-r1-constants-homotopy-20261125",
    "research/sc-r1-c3sym-homotopy-20261125",
    "research/sc-r2-20261126",
    "research/lowest-note-mechanism-20261127",
)
LATER_STATEMENTS = {
    "b:chargetail": "PROVED",
    "b:interwell": "PROVED",
    "b:origin": "PROVED",
    "b:smallg": "CONDITIONAL",
    "b:vacfloor": "PROVED",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def put(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)


def digest(path, kind="sha256"):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, kind).hexdigest()


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def archive(path, folder):
    with ZipFile(path, "w", ZIP_DEFLATED) as z:
        for file in sorted(folder.rglob("*")):
            if file.is_file():
                z.write(file, file.relative_to(folder.parent).as_posix())
    with ZipFile(path) as z:
        require(z.testzip() is None, f"Corrupt archive: {path.name}")


def claim_register(texts):
    pattern = r"\\begin\{claim\}\{([^}]+)\}\{[^}]+\}\\label\{([^}]+)\}"
    pairs = [(label, status) for text in texts for status, label in re.findall(pattern, text)]
    require(len(dict(pairs)) == len(pairs), "Duplicated statement label")
    return dict(pairs)


def gate_register(baseline, sections):
    with ZipFile(baseline) as z:
        before = claim_register(z.read(name).decode() for name in z.namelist()
                                if "/sections/" in name and name.endswith(".tex"))
    after = claim_register(path.read_text(encoding="utf-8") for path in sections.glob("*.tex"))
    require(len(before) == 48 and set(before).isdisjoint(LATER_STATEMENTS), "Wrong baseline register")
    require(after == before | LATER_STATEMENTS, "Revised register changes a frozen label or status")


def gate_h8(code):
    cert = json.loads((code / H8).read_text(encoding="utf-8"))
    require(cert["status"] == "CERTIFIED" and cert["setting"]["s"] == 1 and
            cert["setting"]["t"] == 3, "Wrong registered H8 setting or status")
    require(cert["covered_charge_magnitudes"] == list(range(1, 7)) and
            cert["covered_signs"] == [-1, 1] and cert["tail"]["minimum_abs_charge"] == 7,
            "Incomplete charge coverage")
    floor = Decimal(cert["uniform_charged_floor_lower"])
    require(floor == Decimal("5.2041649986"), "Wrong common floor")
    require([row["g2"] for row in cert["couplings"]] ==
            ["0.002", "0.004", "0.03", "0.05", "0.07"], "Wrong registered couplings")
    require([row["neutral_ceiling"] for row in cert["couplings"]] ==
            ["5.12221", "5.12196", "5.11796", "5.11395", "5.11399"], "Wrong ceilings")
    for row in cert["couplings"]:
        margin = floor - Decimal(row["neutral_ceiling"])
        require(margin > 0 and margin == Decimal(row["margin_lower"]), "Wrong margin")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("downloads", type=Path, help="published archive and original review files")
    parser.add_argument("out", type=Path, help="new local review folder, not a live Zenodo draft")
    parser.add_argument("--version", default="2", help="second edition under the Lowest Note title")
    args = parser.parse_args()
    baseline = args.downloads / "the-lowest-note-code-and-data.zip"
    require(digest(baseline, "md5") == "d0fc39f91b24853416b2e05b1a3d6bfc",
            "Code archive is not the published November deposit")
    baseline_tex = args.downloads / "the-lowest-note-latex.zip"
    require(digest(baseline_tex, "md5") == "b62cff7acd572dbfdba749d603cec747",
            "LaTeX archive is not the published November deposit")
    gate_register(baseline_tex, PAPER / "sections")
    script = args.downloads / "lowest_note_check.py"
    original_receipt = args.downloads / "lowest_note_check_receipt.json"
    original_log = args.downloads / "lowest_note_check_log.txt"
    receipt = json.loads(original_receipt.read_text(encoding="utf-8"))
    require(digest(script) == receipt["script_sha256"], "Reviewer script does not match its receipt")
    require((receipt["passed"], receipt["gates"], receipt["failed"]) == (50, 50, 0),
            "Unexpected reviewer result")
    out = args.out.resolve()
    require(not out.exists(), f"Use a new output folder: {out}")
    with TemporaryDirectory(prefix="lowest-note-package-") as tmp:
        stage = Path(tmp)
        latex = stage / "the-lowest-note"
        for file in (PAPER / "statement.tex", PAPER / "refs.tex",
                     *sorted((PAPER / "sections").glob("*.tex")),
                     *sorted((PAPER / "figures").glob("*.pdf"))):
            put(file, latex / file.relative_to(PAPER))
        built = latex / "build"
        built.mkdir()
        for _ in range(2):
            run = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                 "-output-directory=build", "statement.tex"], cwd=latex, capture_output=True,
            )
            require(run.returncode == 0, run.stdout.decode(errors="replace")[-4000:])
        log = (built / "statement.log").read_text(encoding="utf-8", errors="replace")
        require("There were undefined references" not in log and "Rerun to get" not in log,
                "Unresolved LaTeX references")
        code = stage / "the-lowest-note-code-and-data"
        with ZipFile(baseline) as z:
            require(z.testzip() is None, "Corrupt baseline ZIP")
            z.extractall(stage)
        put(PAPER / "zenodo/code-README.md", code / "README.md")
        put(PAPER / "HANDOFF.md", code / "HANDOFF.md")
        put(ROOT / "scripts/helike_m3_zeta.py", code / "scripts/helike_m3_zeta.py")
        put(script, code / "scripts/lowest_note_check.py")
        for name in EVIDENCE:
            put(ROOT / name, code / name)
        for name in ("README.md", "artifact-manifest.json", "report-verification.json"):
            rel = Path("docs/papers/helike-quantum-probe") / name
            put(ROOT / rel, code / rel)
        for directory in RECEIPT_DIRS:
            for path in sorted((ROOT / directory).rglob("*")):
                if path.suffix in (".json", ".txt"):
                    put(path, code / path.relative_to(ROOT))
        for directory in ("lowest-note-pole-work-20261203", "lowest-note-pole-audit-20261203"):
            source = ROOT / "research" / directory
            for path in sorted(source.rglob("*")):
                if path.is_file() and path.suffix in (".md", ".txt", ".py", ".json", ".npz"):
                    put(path, code / path.relative_to(ROOT))
        verify_manifest(code / "research/lowest-note-pole-work-20261203")
        closure = json.loads((code / H8).read_text(encoding="utf-8"))
        for n, name in enumerate(("one", "two", "three", "four", "five", "six"), 1):
            rel = f"research/h8-charge-{name}-geometric-20261129/receipt.json"
            put(ROOT / rel, code / rel)
            data = (code / rel).read_bytes().replace(b"\r\n", b"\n")
            require(hashlib.sha256(data).hexdigest() == closure["charge_receipts_sha256_lf"][str(n)],
                    f"Charge {n} receipt differs from the registered input")
        gate_h8(code)
        gate = {k: receipt[k] for k in ("version", "paper", "script_sha256", "runtime_seconds",
                                       "gates", "passed", "failed", "checks", "values", "not_covered")}
        gate["scope"] = f"Historical independent review of {PRIOR}, not a rerun of the revised manuscript"
        gate["original_file_hashes"] = {p.name: digest(p) for p in (script, original_receipt, original_log)}
        write_json(code / "research/lowest-note-independent-review-20261203/receipt-extract.json", gate)

        package = stage / "package"
        upload = package / "zenodo-upload"
        put(built / "statement.pdf", upload / "the-lowest-note.pdf")
        # Exclude TeX build intermediates from the source ZIP.
        shutil.move(built, stage / "pdf-build")
        archive(upload / "the-lowest-note-latex.zip", latex)
        archive(upload / "the-lowest-note-code-and-data.zip", code)
        manifest = [(digest(file), file.name) for file in sorted(upload.iterdir())]
        (upload / "MANIFEST.txt").write_text("".join(f"{sha}  {name}\n" for sha, name in manifest),
                                             encoding="ascii", newline="\n")
        put(PAPER / "zenodo/description.html", package / "description.html")
        metadata = json.loads((PAPER / "zenodo/metadata.json").read_text(encoding="utf-8"))
        m = metadata["metadata"]
        m["version"] = args.version
        m["related_identifiers"][0]["identifier"] = PRIOR
        for doi in ("10.5281/zenodo.24799417", "10.5281/zenodo.24386756"):
            m["related_identifiers"].append({
                "identifier": doi, "relation": "references",
                "resource_type": "publication-preprint", "scheme": "doi",
            })
        write_json(package / "metadata.json", metadata)
        put(stage / "pdf-build/statement.log", package / "compile.log")
        shutil.copytree(package, out)
    print(out)


if __name__ == "__main__":
    main()
