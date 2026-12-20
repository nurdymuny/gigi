"""Build and verify the Zenodo drop for When the Lattice Earns the Spectrum, version 2 (a new version of
10.5281/zenodo.25388355).

Run from the repository root:
    python docs/papers/when-lattice-earns-spectrum/zenodo/build_zenodo.py OUTDIR [--commit HASH] [--python PY]

Writes OUTDIR/zenodo-upload/: when-lattice-earns-spectrum.pdf, when-lattice-earns-spectrum-latex.zip,
when-lattice-earns-spectrum-code-and-data.zip and MANIFEST.txt. Every file comes from the pinned commit exactly as stored
in git; the archives are deterministic and the PDF is built with a fixed source date. Then, in empty folders unpacked
from the two archives, it checks:
  1. the LaTeX compiles with no warnings (two pdfLaTeX passes) and gives the uploaded PDF;
  2. the paper's three scorers reproduce their archived outputs byte for byte;
  3. the V2w seed certificate replays, passes, and regenerates both fingerprinted files with the recorded SHA-256;
  4. the quadrature prototype's replay reproduces every exact field of its archived receipts;
  5. the W4 split's outward-rounding audit replays with its archived enclosures, and P1, P2 and P3 met (about three
     minutes).
Checks 4 and 5 compare only environment-independent values; binary64 diagnostics vary with NumPy and SciPy.
Upload only after it ends with 'built:'."""
import argparse
import ast
import datetime as dt
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

PIN = "7d92794c8006fed30a445868128898a875e3ff6c"
PAPER = "docs/papers/when-lattice-earns-spectrum"
STEM = "when-lattice-earns-spectrum"
RB = "research/lattice-bridge-20261214"
HERE = Path(__file__).resolve().parent
EPOCH = int(dt.datetime(2026, 12, 19, tzinfo=dt.timezone.utc).timestamp())
STAMP = (2026, 12, 19, 0, 0, 0)
QD = "research/routeB-quadrature-20261219"
PRIVATE = re.compile(rb"/Users/|/home/|[A-Za-z]:[\\/]+(?:Users|Documents and Settings)[\\/]")   # POSIX and Windows homes
SCORERS = [("routeB_L1_crime_score.py", "routeB_L1_crime_score.log"),
           ("routeB_L1_crime2b_score.py", "routeB_L1_crime2b_score.log"),
           ("routeB_newchart_score.py", "routeB_newchart_score.txt")]


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def files_at(commit, paths):
    """{path: bytes} for these paths at the commit, exactly as stored in git (LF line endings)."""
    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", commit, "--", *paths))) as tar:
        return {m.name: tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}


REPLAYS = [f"{RB}/v2w_seed_certificate.py"] + [f"{RB}/{s}" for s, _ in SCORERS] + \
    [f"{QD}/replay/replay.py", f"{QD}/replay/rule_identity.py", f"{QD}/w4-split/w4_split.py"]
SEARCH = [RB, QD, "research/gauge-observer-20261202", "research/lattice-reduced-basis-20261216", "scripts"]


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


def write_zip(path, prefix, files):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(f"{prefix}/{name}", date_time=STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            info.create_system = 3                     # the same bytes on every platform
            z.writestr(info, files[name])


def digest(path, algo):
    return hashlib.new(algo, Path(path).read_bytes()).hexdigest()


def check(ok, msg):
    print(("  ok    " if ok else "  FAIL  ") + msg, flush=True)
    if not ok:
        sys.exit(f"not built: {msg}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--commit", default=PIN)
    ap.add_argument("--python", default=sys.executable)
    a = ap.parse_args()
    root = Path(git("rev-parse", "--show-toplevel").decode().strip())
    os.chdir(root)
    commit = git("rev-parse", a.commit + "^{commit}").decode().strip()
    up = Path(a.outdir).expanduser().resolve() / "zenodo-upload"
    if up.exists() and any(up.iterdir()):
        sys.exit(f"{up} exists and is not empty")
    up.mkdir(parents=True, exist_ok=True)
    print(f"pinned commit {commit}", flush=True)

    blobs = git("show", f"{commit}:{PAPER}/EVIDENCE-BLOBS.txt").decode()
    evidence = [ln.split("\t", 1)[1] for ln in blobs.splitlines() if ln and not ln.startswith("#")]
    code = files_at(commit, evidence)
    check(len(code) == len(evidence), f"all {len(evidence)} evidence files present at the commit")
    added = [q for q in import_closure(commit, REPLAYS) if q not in code]
    code.update(files_at(commit, added))
    tree_ids = {ln.split("\t", 1)[1]: ln.split()[2] for ln in git("ls-tree", commit, "--", *added).decode().splitlines()} if added else {}
    code["IMPORT-CLOSURE.txt"] = ("# Modules the replays import that EVIDENCE-BLOBS.txt does not list; from the same commit\n"
                                  f"# commit {commit}\n" + "".join(f"{tree_ids[q]}\t{q}\n" for q in added)).encode()
    print(f"import closure adds {len(added)}: {', '.join(added) or 'none'}", flush=True)
    private = sorted(k for k, v in code.items() if PRIVATE.search(v))
    if private:
        ids = {ln.split("\t", 1)[1]: ln.split()[2] for ln in git("ls-tree", commit, "--", *private).decode().splitlines()}
        for k in private:
            del code[k]
        code["EXCLUDED.txt"] = ("# Left out of this archive because they contain a local home-directory path. They are unchanged\n"
                                "# in the repository at the pinned commit, and no replay here needs them.\n"
                                f"# commit {commit}\n" + "".join(f"{ids[k]}\t{k}\n" for k in private)).encode()
    print(f"excluded for private paths: {', '.join(private) or 'none'}", flush=True)
    check(not any(PRIVATE.search(v) for v in code.values()), "no local home-directory paths in the code archive")
    def local(name):                               # LF on every platform, as for the files from git
        return (HERE / name).read_bytes().replace(b"\r\n", b"\n")
    packaging = {"RIGHTS.md": local("RIGHTS.md"), "LICENSE-GIGI.txt": git("show", f"{commit}:LICENSE")}
    check(commit[:8].encode() in packaging["RIGHTS.md"], "RIGHTS.md names the pinned commit")
    code["README.md"] = local("code-README.md")
    code["requirements.txt"] = local("requirements.txt")
    code.update(packaging)
    latex = {k: v for k, v in files_at(commit, [PAPER, "docs/papers/dgstyle.tex"]).items()
             if not k.endswith("/paper.pdf") and not k.startswith(f"{PAPER}/zenodo/")}
    check(not any(PRIVATE.search(v) for v in latex.values()), "no local home-directory paths in the LaTeX archive")
    latex.update(packaging)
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
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "paper.tex"], cwd=src, env=env,
                               capture_output=True)
            ok = ok and r.returncode == 0
        nwarn = len(re.findall(r"Warning|Overfull|Underfull|undefined", (src / "paper.log").read_text(errors="replace")))
        check(ok and nwarn == 0, "LaTeX compiles from the archive in two passes with no warnings")
        shutil.copy(src / "paper.pdf", up / f"{STEM}.pdf")

        with zipfile.ZipFile(zc) as z:
            z.extractall(tmp / "code")
        cr = tmp / "code" / f"{STEM}-code-and-data"
        for script, out in SCORERS:
            r = subprocess.run([a.python, "-B", f"{RB}/{script}"], cwd=cr, capture_output=True)
            check(r.returncode == 0 and r.stdout == (cr / RB / out).read_bytes(), f"{script} reproduces {out} byte for byte")
        rec = json.loads((cr / RB / "v2w_seed_certificate.json").read_text())["K1"]
        r = subprocess.run([a.python, "-B", f"{RB}/v2w_seed_certificate.py"], cwd=cr, capture_output=True)
        check(r.returncode == 0 and b"VERDICT: PASS" in r.stdout, "the V2w seed certificate replays and passes")
        check(digest(cr / RB / "v2w_seed_tets.txt", "sha256") == rec["sha256_tets"],
              "the tetrahedron list regenerates with the recorded SHA-256")
        check(digest(cr / RB / "v2w_seed_vertices.txt", "sha256") == rec["sha256_vertices"],
              "the vertex recipes regenerate with the recorded SHA-256")
        r = subprocess.run([a.python, "-B", f"{QD}/replay/replay.py"], cwd=cr, capture_output=True, text=True)
        check(r.returncode == 0 and "tests: 10 of 10 ok" in r.stdout and "identical to the archived results.json" in r.stdout
              and "identical to the archived metric_results.json" in r.stdout,
              "the quadrature replay passes its tests and reproduces every exact field")
        w4 = tmp / "w4.json"
        r = subprocess.run([a.python, "-B", f"{QD}/w4-split/w4_split_outward.py", str(w4)], cwd=cr, capture_output=True, text=True)
        ok = r.returncode == 0 and w4.exists()
        if ok:
            new, old = json.loads(w4.read_text()), json.loads((cr / QD / "w4-split/w4_split_outward.json").read_text())
            ok = all(new["scoring"][k] for k in ("P1", "P2", "P3", "controls_pass")) and all(
                new[lv][k] == old[lv][k] for lv, k in (("level0", "muT_lower"), ("level0", "muT_upper"),
                                                         ("level1", "muT_max_lower"), ("level1", "muT_max_upper")))
        check(ok, "the W4 outward-rounding audit replays with its archived enclosures, P1, P2 and P3 met")

    lines = ["When the Lattice Earns the Spectrum, version 2: Zenodo drop",
             f"pinned commit: {commit}",
             f"built: {dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}",
             "checks: LaTeX compiles with no warnings; three scorers reproduce byte for byte; "
             "V2w seed certificate replays with the recorded hashes; the quadrature replay reproduces every exact field; "
             "the W4 outward-rounding audit replays with its enclosures, P1-P3 met",
             "", "file  bytes  sha256  md5"]
    for name in (f"{STEM}.pdf", zl.name, zc.name):
        p = up / name
        lines.append(f"{name}  {p.stat().st_size}  {digest(p, 'sha256')}  {digest(p, 'md5')}")
    (up / "MANIFEST.txt").write_text("\n".join(lines) + "\n")
    print(f"built: {up}", flush=True)


if __name__ == "__main__":
    main()
