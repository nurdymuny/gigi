"""Build a Zenodo upload folder for Paper A (flat holonomy) or Paper B (Floer grading) from Git.

    python docs/papers/berger-poincare/zenodo/build_package.py A OUTPUT_DIRECTORY [--rev REV]
    python docs/papers/berger-poincare/zenodo/build_package.py B OUTPUT_DIRECTORY [--rev REV]

Everything is read with `git show` at REV (default HEAD), never from the working tree. The builder refuses
unless the manuscript source and PDF at REV are byte-identical to the paper's release tag, the required
receipt gates pass, and payloads pass the private-string checks. Disclosed failed runs remain in the archive.
The output directory must not exist. Archives are deterministic (fixed timestamps, sorted members).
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
SV = "research/poincare-small-volume-20261206"
PF = "research/poincare-floer-20261210"
CYL = "research/poincare-asd-cylinder-20261211"
A = "docs/papers/berger-poincare"
BUILD_PRODUCTS = (".aux", ".log", ".out", ".pdf", ".toc", ".synctex.gz")
PRIVATE = [
    rb"Pawelko", rb"LSGNT", rb"bee_davis", rb"alumni\.brown", rb"casmi26", rb"np-fold", rb"np_keys",
    rb"[A-Z]:[\\/]+Users[\\/]+", rb"/home/[^/\s]+/", rb"/Users/[^/\s]+/",
]
REPLAY_ORIGINAL_SHA = "f59b3ac065400b3f82006c6f069fec785633ed284bc912920249f74993f2196d"
REPLAY_PUBLIC_SHA = "4ab802290684834841cec54b56ffef381ca9ce2410e6853d4aa9b08e4afe95af"
SPIN_HELPERS = ["scripts/ricci_su3_test2_family.py", "scripts/ricci_su2_spin_sector.py"]
CYL_CRLF_INPUTS = {
    "stage1.py": "ba18cc6cda80af8befa831ebf9d743375bfe4e5a8449fde859f09dd6caf44bf8",
    "stage1_plane.json": "23d167599945b6ad8b179eb173073925822630fdc7d93a4a52781b2c1cb2948f",
    "p04_flow.py": "842ba3a77d2dcbf7e8ae71736a06287b9714bbaa93b1a6ef58d93703482f7b4f",
    "p04_flow.json": "15f669ba36abb3548333492303e2ca467aeb4fb9b03196b4f20937a2f751ed28",
}

PAPERS = {
    "A": dict(
        title="Flat Holonomy and the Six-Mode Band on the Berger–Poincaré Sphere",
        tag="flat-holonomy-v6", folder=A, pdf="flat-holonomy-berger-poincare.pdf",
        version="1", prefix="flat-holonomy-berger-poincare-v1", zenodo="docs/papers/berger-poincare/zenodo",
        trees=[SV],
        notes=r"docs/research/poincare-small-volume-.*\.md",
        extra=SPIN_HELPERS,
        receipts={"docs/papers/berger-poincare/bracket-receipt.json": ("status", "PASS")},
        figures=5,
    ),
    "B": dict(
        title="The Floer Grading of the Poincaré Sphere, Read from Its Spectrum",
        tag="floer-grading-v11", folder="docs/papers/poincare-floer", pdf="floer-grading-poincare.pdf",
        version="2", prefix="floer-grading-poincare-v2", zenodo="docs/papers/poincare-floer/zenodo",
        trees=[PF, CYL, SV, "research/poincare-beta-closed-form-20261212"],
        notes=r"docs/research/poincare-(floer-(?!milestone).*|instanton-.*|beta-.*|e0[123]-.*|enlarged-.*|pass-to-beta-.*)\.md",
        extra=SPIN_HELPERS + [f"{A}/{name}" for name in (
            "model-2i.json", "certify_brackets.py", "figures/replay-points.csv",
            "make_enlarged_figure.py", "make_pass_figure.py",
        )],
        receipts={
            f"{PF}/f2cert.json": ("F2cert", "pass"),
            f"{PF}/r2b_rerun.json": ("R2prime", "pass"),
            f"{PF}/h1_holonomy.json": ("H1hol", "pass"),
            f"{PF}/reg0_unstable.json": ("u_constant_1", True),
            f"{PF}/reg1_regularity.json": ("REG1", "pass"),
            f"{PF}/reg1_apriori.json": ("closes_all_surviving_sectors_ge_12", True),
            f"{PF}/reg2_apriori.json": ("REG2", "pass"),
            "research/poincare-beta-closed-form-20261212/b7_closed_form.json": ("B7", "pass"),
            f"{PF}/reg3_rigorous.json": ("REG3", "pass"),
            f"{PF}/reg5_round_sector0.json": ("REG5", "pass"),
        },
        figures=2,
    ),
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def show(rev, path):
    return git("show", f"{rev}:{path}")


def tracked(rev, prefix):
    return [p for p in git("ls-tree", "-r", "--name-only", rev, "--", prefix).decode().splitlines()]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def archive_bytes(files):
    stream = io.BytesIO()
    with ZipFile(stream, "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(files.items()):
            entry = ZipInfo(name, (2026, 12, 12, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    payload = stream.getvalue()
    with ZipFile(io.BytesIO(payload)) as z:
        names = z.namelist()
        if len(set(names)) != len(names) or any(PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts
                                                for n in names):
            raise ValueError("unsafe or duplicate archive member")
        if {n: z.read(n) for n in names} != files:
            raise ValueError("archive round-trip mismatch")
    return payload


def latex_sources(cfg, rev):
    folder = cfg["folder"]
    tex = show(rev, f"{folder}/paper.tex")
    figures = re.findall(rb"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", tex)
    inputs = [i for i in re.findall(rb"\\input\{([^}]+)\}", tex) if i != b"../dgstyle"]
    if len(figures) != cfg["figures"]:
        raise ValueError(f"expected {cfg['figures']} figures, found {len(figures)}")
    if b"../" in b"".join(figures):
        raise ValueError("figures must be local to the paper folder")
    files = {f"{folder}/paper.tex": tex, "docs/papers/dgstyle.tex": show(rev, "docs/papers/dgstyle.tex")}
    for name in figures + [i + b".tex" for i in inputs]:
        files[f"{folder}/{name.decode()}"] = show(rev, f"{folder}/{name.decode()}")
    files["README.txt"] = (
        f"{cfg['title']}\nSource: GIGI {rev} (manuscript identical to tag {cfg['tag']})\n"
        f"From {folder}, run pdflatex paper.tex twice. The style file is docs/papers/dgstyle.tex.\n"
    ).encode()
    files["RIGHTS.md"] = show(rev, f"{A}/zenodo/RIGHTS.md")
    files["LICENSE"] = show(rev, "LICENSE")
    return tex, files


def code_sources(cfg, rev):
    files = {}
    paths = [p for p in tracked(rev, cfg["folder"])
             if not p.endswith(BUILD_PRODUCTS) and "/zenodo/" not in p and not PurePosixPath(p).name.startswith(".")]
    for tree in cfg["trees"]:
        paths += tracked(rev, tree)
    paths += [p for p in tracked(rev, "docs/research") if re.fullmatch(cfg["notes"], p)]
    paths += cfg["extra"]
    for p in paths:
        data = show(rev, p)
        if p == f"{A}/replay-source.json":
            files[f"{A}/replay-public.json"] = public_replay(data)
        else:
            files[p] = data
    if CYL in cfg["trees"]:
        # These four frozen inputs were hashed on the original Windows checkout.
        for name, pin in CYL_CRLF_INPUTS.items():
            key = f"{SV}/{name}"
            data = files[key].replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            if digest(data) != pin:
                raise ValueError(f"archived Windows input does not match its receipt: {key}")
            files[key] = data
    files["README.md"] = show(rev, f"{cfg['zenodo']}/code-README.md")
    files["requirements.txt"] = show(rev, "docs/papers/berger-poincare/zenodo/requirements.txt")
    files["RIGHTS.md"] = show(rev, "docs/papers/berger-poincare/zenodo/RIGHTS.md")
    files["LICENSE"] = show(rev, "LICENSE")
    for path, (key, want) in cfg["receipts"].items():
        got = json.loads(files[path]).get(key)
        if got != want:
            raise ValueError(f"receipt {path}: {key} = {got!r}, expected {want!r}")
    return files


def public_replay(raw):
    if digest(raw) != REPLAY_ORIGINAL_SHA:
        raise ValueError("unexpected original replay receipt")
    doc = json.loads(raw)
    if len(doc["table"]) != 13:
        raise ValueError("unexpected replay row count")
    for row in doc["table"]:
        del row["engine_command"]
    redacted = (json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode()
    if digest(redacted) != REPLAY_PUBLIC_SHA:
        raise ValueError("public replay differs from the reviewed redaction")
    return redacted


def check_private(files):
    for name, data in files.items():
        for pat in PRIVATE:
            if re.search(pat, data, re.IGNORECASE):
                raise ValueError(f"private string or path marker in {name}")
        if name.endswith(".zip"):
            with ZipFile(io.BytesIO(data)) as archive:
                check_private({f"{name}/{child}": archive.read(child) for child in archive.namelist()})


def rows(files):
    return "".join(f"{digest(d)}  {len(d):>9}  {n}\n" for n, d in sorted(files.items()))


def emit(key, output, rev):
    cfg = PAPERS[key]
    folder = cfg["folder"]
    for path in (f"{folder}/paper.tex", f"{folder}/{cfg['pdf']}"):
        if show(rev, path) != show(cfg["tag"], path):
            raise ValueError(f"{path} at {rev} differs from release tag {cfg['tag']}")
    tex, latex = latex_sources(cfg, rev)
    code = code_sources(cfg, rev)
    pdf = show(rev, f"{folder}/{cfg['pdf']}")
    if not pdf.startswith(b"%PDF-"):
        raise ValueError("expected a release PDF")
    uploads = {cfg["pdf"]: pdf, f"{cfg['prefix']}-latex.zip": archive_bytes(latex),
               f"{cfg['prefix']}-code-and-data.zip": archive_bytes(code)}
    check_private({**latex, **code, cfg["pdf"]: pdf})
    description = show(rev, f"{cfg['zenodo']}/description.html")
    metadata = json.loads(show(rev, f"{cfg['zenodo']}/metadata.json"))
    if metadata["metadata"]["version"] != cfg["version"]:
        raise ValueError("manuscript package and deposit metadata versions disagree")
    if metadata["metadata"]["description"] != "@description.html":
        raise ValueError("metadata must point at description.html")
    metadata["metadata"]["description"] = description.decode()
    if [row["id"] for row in metadata["metadata"]["licenses"]] != ["cc-by-4.0", "PolyForm-Noncommercial-1.0.0"]:
        raise ValueError("both component licenses must be declared in the deposit metadata")
    local = {"description.html": description,
             "metadata.json": (json.dumps(metadata, indent=2, ensure_ascii=False) + "\n").encode(),
             "UPLOAD.md": show(rev, f"{cfg['zenodo']}/UPLOAD.md")}
    manifest = (
        f"# {cfg['title']} | Zenodo version {cfg['version']}\n# GIGI source: {rev}\n"
        f"# Manuscript and PDF identical to tag {cfg['tag']} ({git('rev-parse', cfg['tag'] + '^{commit}').decode().strip()})\n"
        "# The manuscript and publication figures are CC BY 4.0.\n"
        "# Repository code, shared LaTeX style, and research evidence retain PolyForm Noncommercial 1.0.0.\n"
        "# See RIGHTS.md and LICENSE inside both archives for the component mapping.\n"
        "# SHA-256  bytes  file\n\nZenodo payloads (plus this manifest)\n" + rows(uploads)
        + "\nLocal form inputs (not deposit payloads)\n" + rows(local)
        + f"\nLaTeX archive contents ({len(latex)} files)\n" + rows(latex)
        + f"\nCode and data archive contents ({len(code)} files)\n" + rows(code))
    output.mkdir(parents=True)
    for name, data in {**uploads, **local, "MANIFEST.txt": manifest.encode()}.items():
        (output / name).write_bytes(data)
    print(f"{key}: {len(latex)} LaTeX and {len(code)} code/evidence members -> {output}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paper", choices=sorted(PAPERS))
    ap.add_argument("output", type=Path)
    ap.add_argument("--rev", default="HEAD")
    args = ap.parse_args()
    rev = git("rev-parse", "--verify", f"{args.rev}^{{commit}}").decode().strip()
    emit(args.paper, args.output, rev)


if __name__ == "__main__":
    main()
