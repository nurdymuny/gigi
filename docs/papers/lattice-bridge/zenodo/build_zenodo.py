"""Build and verify the Zenodo drop for The Lattice Bridge, version 1.

Run from the repository root:
    python docs/papers/lattice-bridge/zenodo/build_zenodo.py OUTDIR [--commit HASH] [--python PY] [--skip-incidence]

Writes OUTDIR/zenodo-upload/: lattice-bridge.pdf, lattice-bridge-latex.zip, lattice-bridge-code-and-data.zip and
MANIFEST.txt. Every file comes from the pinned commit exactly as stored in git, apart from the packaging files named in
RIGHTS.md; the archives are deterministic and the PDF is built with a fixed source date. Then, in empty folders unpacked
from the two archives, it checks:
  1. the LaTeX compiles with no warnings (two pdfLaTeX passes) and gives the uploaded PDF;
  2. check_counts.py passes: all 738 counts, flags, margins, coverage, enclosures and the doublet intervals;
  3. make_figures.py prints exactly the saved figure data, figures/figure-data.txt;
  4. the exact incidence check replays (about three minutes) and writes exactly the archived incidence_exact.json.
Upload only after it ends with 'built:'."""
import argparse
import ast
import datetime as dt
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

PIN = "5523648c52c10b2ee1a2d0e1b40f16548f4657ce"
PAPER = "docs/papers/lattice-bridge"
STEM = "lattice-bridge"
RB = "research/lattice-bridge-20261214"
BASIS = "research/lattice-reduced-basis-20261216"
NOTES = ["docs/research/lattice-D3-wellcentred-search-2026-12-15.md",
         "docs/research/lattice-stageD-sweep-registration-2026-12-15.md",
         "docs/research/lattice-stageD-sweep-results-2026-12-15.md",
         "docs/research/lattice-stageD-sweep-step0-V2w-results-2026-12-15.md",
         "docs/research/lattice-routeB-newchart-results-2026-12-16.md",
         "docs/research/lattice-stageD-step0-rigorous-replay-2026-12-16.md",
         "docs/research/lattice-incidence-exact-registration-2026-12-17.md"]
PAPER_CODE = [f"{PAPER}/README.md", f"{PAPER}/check_counts.py", f"{PAPER}/make_figures.py",
              f"{PAPER}/figures/figure-data.txt"]
REPLAYS = [f"{PAPER}/check_counts.py", f"{PAPER}/make_figures.py", f"{RB}/incidence_exact.py",
           f"{RB}/routeB_newchart.py", f"{RB}/stageD_level2w_rigorous.py"]
SEARCH = [RB, BASIS, PAPER, "research/gauge-observer-20261202", "scripts"]
HERE = Path(__file__).resolve().parent
EPOCH = int(dt.datetime(2026, 12, 18, tzinfo=dt.timezone.utc).timestamp())
STAMP = (2026, 12, 18, 0, 0, 0)


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def files_at(commit, paths):
    """{path: bytes} for these paths at the commit, exactly as stored in git (LF line endings)."""
    # Git archive can perform checkout newline conversion (notably on Windows).
    archive = git("-c", "core.autocrlf=false", "-c", "core.eol=lf", "archive", "--format=tar", commit, "--", *paths)
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        files = {m.name: tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}
    expected = {}
    for entry in git("ls-tree", "-r", "-z", commit, "--", *paths).split(b"\0"):
        if entry:
            meta, name = entry.split(b"\t", 1)
            expected[name.decode()] = meta.split()[2].decode()
    for name, data in files.items():
        oid = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        if expected.get(name) != oid:
            sys.exit(f"not built: archive member differs from its pinned Git blob: {name}")
    return files


def blob_ids(commit, paths):
    return {ln.split("\t", 1)[1]: ln.split()[2] for ln in git("ls-tree", commit, "--", *paths).decode().splitlines()}


def import_closure(commit, starts):
    """Every tracked module the replay scripts import, transitively, resolved in the script's folder and SEARCH."""
    tracked = set(git("ls-tree", "-r", "--name-only", commit).decode().split("\n"))
    seen, todo = set(), list(starts)
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        names = set()
        for node in ast.walk(ast.parse(git("show", f"{commit}:{p}"))):
            if isinstance(node, ast.Import):
                names |= {x.name.split(".")[0] for x in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                names.add(node.module.split(".")[0])
        for nm in names:
            for d in [p.rsplit("/", 1)[0]] + SEARCH:
                if f"{d}/{nm}.py" in tracked:
                    todo.append(f"{d}/{nm}.py")
                    break
    return sorted(seen)


def private(data):
    return bool(re.search(rb"(?i)(?:[\\/]+users[\\/]+|/home/)", data))


def write_zip(path, prefix, files):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(f"{prefix}/{name}", date_time=STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, files[name])


def digest(path, algo):
    return hashlib.new(algo, Path(path).read_bytes()).hexdigest()


def check(ok, msg):
    print(("  ok    " if ok else "  FAIL  ") + msg, flush=True)
    if not ok:
        sys.exit(f"not built: {msg}")


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    if r.returncode:
        sys.stderr.write(r.stderr.decode(errors="replace")[-2000:])
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--commit", default=PIN)
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--skip-incidence", action="store_true", help="for a quick trial build only; do not upload it")
    a = ap.parse_args()
    root = Path(git("rev-parse", "--show-toplevel").decode().strip())
    os.chdir(root)
    commit = git("rev-parse", a.commit + "^{commit}").decode().strip()
    up = Path(a.outdir).expanduser().resolve() / "zenodo-upload"
    if up.exists() and any(up.iterdir()):
        sys.exit(f"{up} exists and is not empty")
    up.mkdir(parents=True, exist_ok=True)
    print(f"pinned commit {commit}", flush=True)

    packaging = {"RIGHTS.md": (HERE / "RIGHTS.md").read_text(encoding="utf-8").encode(), "LICENSE-GIGI.txt": git("show", f"{commit}:LICENSE")}
    check(commit[:8].encode() in packaging["RIGHTS.md"], "RIGHTS.md names the pinned commit")

    latex = {k: v for k, v in files_at(commit, [PAPER, "docs/papers/dgstyle.tex"]).items()
             if k != f"{PAPER}/{STEM}.pdf" and not k.startswith(f"{PAPER}/zenodo/")}
    check(f"{PAPER}/{STEM}.tex" in latex and not any(private(v) for v in latex.values()),
          f"LaTeX archive: {len(latex)} files at the commit, no local home-directory paths")
    latex.update(packaging)

    wanted = NOTES + PAPER_CODE
    code = files_at(commit, [RB, BASIS] + wanted)
    check(all(p in code for p in wanted), f"all {len(NOTES)} cited research notes and the paper's checkers are present")
    added = [q for q in import_closure(commit, REPLAYS) if q not in code]
    code.update(files_at(commit, added))
    ids = blob_ids(commit, added) if added else {}
    code["IMPORT-CLOSURE.txt"] = ("# Modules the replays import from outside the archived folders; from the same commit\n"
                                  f"# commit {commit}\n" + "".join(f"{ids[q]}\t{q}\n" for q in added)).encode()
    print(f"import closure adds {len(added)}: {', '.join(added) or 'none'}", flush=True)
    hidden = sorted(k for k, v in code.items() if private(v))
    if hidden:
        ids = blob_ids(commit, hidden)
        for k in hidden:
            del code[k]
        code["EXCLUDED.txt"] = ("# Left out of this archive because they contain a local home-directory path. They are\n"
                                "# unchanged in the repository at the pinned commit, and no replay here needs them.\n"
                                f"# commit {commit}\n" + "".join(f"{ids[k]}\t{k}\n" for k in hidden)).encode()
    print(f"excluded for private paths: {', '.join(hidden) or 'none'}", flush=True)
    check(not any(private(v) for v in code.values()), "no local home-directory paths in the code archive")
    code["README.md"] = (HERE / "code-README.md").read_text(encoding="utf-8").encode()
    code["requirements.txt"] = (HERE / "requirements.txt").read_text(encoding="utf-8").encode()
    code.update(packaging)
    zl, zc = up / f"{STEM}-latex.zip", up / f"{STEM}-code-and-data.zip"
    write_zip(zl, f"{STEM}-latex", latex)
    write_zip(zc, f"{STEM}-code-and-data", code)
    print(f"archives: {len(latex)} LaTeX files, {len(code)} code-and-data files", flush=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        with zipfile.ZipFile(zl) as z:
            z.extractall(tmp / "latex")
        src = tmp / "latex" / f"{STEM}-latex" / PAPER
        env = dict(os.environ, SOURCE_DATE_EPOCH=str(EPOCH), FORCE_SOURCE_DATE="1")
        ok = True
        for _ in range(2):
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{STEM}.tex"], cwd=src,
                               env=env, capture_output=True)
            ok = ok and r.returncode == 0
        nwarn = len(re.findall(r"Warning|Overfull|Underfull|undefined", (src / f"{STEM}.log").read_text(errors="replace")))
        check(ok and nwarn == 0, "LaTeX compiles from the archive in two passes with no warnings")
        shutil.copy(src / f"{STEM}.pdf", up / f"{STEM}.pdf")

        with zipfile.ZipFile(zc) as z:
            z.extractall(tmp / "code")
        cr = tmp / "code" / f"{STEM}-code-and-data"
        r = run([a.python, "-B", f"{PAPER}/check_counts.py"], cr)
        check(r.returncode == 0 and b"\nPASS: " in r.stdout, "check_counts.py passes: 738 counts, flags, margins, "
              "coverage, enclosures, two-mesh comparison and doublet intervals")
        r = run([a.python, "-B", f"{PAPER}/make_figures.py"], cr)
        check(r.returncode == 0 and r.stdout == (cr / PAPER / "figures" / "figure-data.txt").read_bytes(),
              "make_figures.py prints the saved figure data byte for byte")
        if a.skip_incidence:
            print("  SKIP  the exact incidence replay (trial build: do not upload)", flush=True)
        else:
            out = tmp / "incidence.json"
            r = run([a.python, "-B", f"{RB}/incidence_exact.py", str(out)], cr)
            check(r.returncode == 0 and out.read_bytes() == (cr / RB / "incidence_exact.json").read_bytes(),
                  "the exact incidence check replays and writes incidence_exact.json byte for byte")

    lines = ["The Lattice Bridge, version 1: Zenodo drop",
             f"pinned commit: {commit}",
             f"built: {dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}",
             "checks: LaTeX compiles with no warnings; check_counts.py passes; make_figures.py reproduces the figure "
             "data byte for byte; " + ("incidence replay SKIPPED (trial build)" if a.skip_incidence else
                                       "the exact incidence check replays byte for byte"),
             "", "file  bytes  sha256  md5"]
    for name in (f"{STEM}.pdf", zl.name, zc.name):
        p = up / name
        lines.append(f"{name}  {p.stat().st_size}  {digest(p, 'sha256')}  {digest(p, 'md5')}")
    (up / "MANIFEST.txt").write_text("\n".join(lines) + "\n")
    print(f"built: {up}", flush=True)


if __name__ == "__main__":
    main()
