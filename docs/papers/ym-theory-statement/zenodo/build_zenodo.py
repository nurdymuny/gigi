"""Build and verify the Zenodo drop for The Lowest Note, version 10: a new version of 10.5281/zenodo.25069376.

Run from the repository root:
    python docs/papers/ym-theory-statement/zenodo/build_zenodo.py OUTDIR [--python PY] [--trial]

Writes OUTDIR/zenodo-upload/: the-lowest-note.pdf, the-lowest-note-latex.zip, the-lowest-note-code-and-data.zip and
MANIFEST.txt.
- The LaTeX comes from the pinned version-10 commit, in version 9's archive layout.
- The code-and-data archive holds every file set that the paper's data and code section links, each at its own pinned
  revision, in a folder named after that revision. Every file is exactly as stored in git, checked against its blob id.
Then, in empty folders unpacked from the archives, it checks:
  1. the LaTeX compiles in two passes with no warnings at all, font substitutions included, and gives the uploaded PDF;
  2. the H1 scorer reproduces its archived score_sc.txt byte for byte.
--trial accepts LaTeX warnings, for a machine without TeX Gyre Heros. It marks the MANIFEST "TRIAL BUILD: DO NOT
UPLOAD". Upload only a build that ends with 'built:' and carries no trial mark."""
import argparse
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

PIN = "98fc2821895ec61017d821dd381a1d11418d92aa"
PAPER = "docs/papers/ym-theory-statement"
STEM = "the-lowest-note"
HERE = Path(__file__).resolve().parent
EPOCH = int(dt.datetime(2026, 12, 19, tzinfo=dt.timezone.utc).timestamp())
STAMP = (2026, 12, 19, 0, 0, 0)
LATEX = ["statement.tex", "refs.tex", "sections", "figures"]
EVIDENCE = [   # (revision, paths): exactly the sets the paper's data and code section links, at the revisions it pins
    ("df949c7a69aae59b873230aabf9ccab7e5821910",    # the fixed numerical baseline
     ["docs/papers/helike-quantum-probe", "research/gigi-m3-20261127/result.json",
      "research/gigi-lattice-gauge-20261127/result.json", "docs/research/closed-set-20261127",
      "research/lowest-note-mechanism-20261127"]),
    ("f67812e50746826f2f7d57931c834de50936a308",    # the cubic-quartic proof note, its contracts and receipts
     ["docs/research/h7-cubic-quartic-proof-2026-11-27.md", "docs/research/h7-cubic-quartic-contract-2026-11-27.md",
      "docs/research/h7-lean-contract-2026-11-27.md", "research/h7-cubic-quartic-20261127"]),
    ("8fd4e0338fd3dbd80f6d67eee68f07a8847365bb",    # the Wick-triangle proof note and its checks
     ["docs/research/h6-wick-triangle-proof-2026-11-27.md", "docs/research/h6-wick-triangle-contract-2026-11-27.md",
      "scripts/check_h6_wick_triangle.py", "scripts/helike_wick_triangle.py"]),
    ("f3d52ea542572dabdfd2a44504d155649ce20394",    # H1: the S_C record, scored receipts and the scorer's dependency
     ["docs/research/helike-sc-R2-results-2026-12-15.md",
      "docs/research/helike-sc-R2-interval-lehmann-registration-2026-11-26.md",
      "docs/research/helike-sc-outside-bound-registration-2026-11-26.md",
      "docs/research/helike-sc-lehmann-goerisch-registration-2026-11-25.md",
      "docs/research/helike-sc-rigorous-base-R1-registration-2026-11-25.md",
      "docs/research/helike-sc-proof-design-2026-11-25.md", "docs/research/helike-sc-status-plain-english-2026-11-26.md",
      "research/sc-r2-20261215", "research/temple-20261125"]),
    ("9b7f2fe53a1eee3e07eb71137cef21d8293cacfe",    # the finite pole and Gauss-charge work
     ["research/lowest-note-pole-work-20261203", "docs/research/lowest-note-pole-review-2026-12-03.md"]),
    (PIN, ["docs/papers/helike-quantum-probe"]),     # the companion report with the H1 controls recorded
]
SCORER = ("f3d52ea5", "research/sc-r2-20261215/score_sc.py", "research/sc-r2-20261215/score_sc.txt")


def git(*args):
    return subprocess.run(["git", "-c", "core.autocrlf=false", *args], check=True, capture_output=True).stdout


def files_at(commit, paths):
    """{path: bytes} for these paths at the commit, exactly as stored in git."""
    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", commit, "--", *paths))) as tar:
        return {m.name: tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}


def blob_ids(commit, paths):
    return {ln.split("\t", 1)[1]: ln.split()[2] for ln in git("ls-tree", "-r", commit, "--", *paths).decode().splitlines()}


def blob_sha1(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


PRIVATE = re.compile(rb"/Users/|/home/|[A-Za-z]:[\\/]+(?:Users|Documents and Settings)[\\/]", re.IGNORECASE)


def private(data):
    return PRIVATE.search(data) is not None


def local(name):
    return (HERE / name).read_bytes().replace(b"\r\n", b"\n")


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
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--trial", action="store_true", help="accept LaTeX warnings; the result must not be uploaded")
    a = ap.parse_args()
    root = Path(git("rev-parse", "--show-toplevel").decode().strip())
    os.chdir(root)
    up = Path(a.outdir).expanduser().resolve() / "zenodo-upload"
    if up.exists() and any(up.iterdir()):
        sys.exit(f"{up} exists and is not empty")
    up.mkdir(parents=True, exist_ok=True)
    print(f"pinned version-10 commit {PIN}", flush=True)

    packaging = {"RIGHTS.md": local("RIGHTS.md"), "LICENSE-GIGI.txt": git("show", f"{PIN}:LICENSE")}
    check(PIN[:8].encode() in packaging["RIGHTS.md"], "RIGHTS.md names the pinned commit")

    src = files_at(PIN, [f"{PAPER}/{p}" for p in LATEX])
    latex = {k[len(PAPER) + 1:]: v for k, v in src.items()}
    check(b"That claim is withdrawn." in latex["statement.tex"], "the withdrawal notice is in the title block")
    check(not any(private(v) for v in latex.values()), f"LaTeX archive: {len(latex)} source files, no home-directory paths")
    latex["README.txt"] = (b"The Lowest Note: A Geometric Theory of the Yang-Mills Mass Gap, version 10. LaTeX source.\n"
                           b"Compile: pdflatex statement.tex && pdflatex statement.tex (newpx fonts and TeX Gyre Heros)\n")
    latex.update(packaging)

    code, pins = {}, []
    for commit, paths in EVIDENCE:
        got = files_at(commit, paths)
        ids = blob_ids(commit, paths)
        check(set(got) == set(ids) and len(got) > 0 and all(blob_sha1(got[p]) == ids[p] for p in got),
              f"{commit[:8]}: {len(got)} files present and identical to their git blobs")
        for p in sorted(got):
            code[f"{commit[:8]}/{p}"] = got[p]
            pins.append(f"{commit}\t{ids[p]}\t{p}\n")
    hidden = sorted(k for k, v in code.items() if private(v))
    for k in hidden:
        del code[k]
    if hidden:
        code["EXCLUDED.txt"] = ("# Left out because they contain a local home-directory path; unchanged in the repository\n"
                                + "".join(f"{k}\n" for k in hidden)).encode()
    print(f"excluded for private paths: {', '.join(hidden) or 'none'}", flush=True)
    check(not any(private(v) for v in code.values()), "no home-directory paths in the code-and-data archive")
    code["PINS.txt"] = ("# revision\tgit blob\tpath   (each file sits in the folder named after the first 8 characters "
                        "of its revision)\n" + "".join(pins)).encode()
    code["README.md"] = local("code-README.md")
    code["requirements.txt"] = local("requirements.txt")
    code.update(packaging)
    check(not any(private(v) for v in code.values()) and not any(private(v) for v in latex.values()),
          "both final archives are free of home-directory paths")
    zl, zc = up / f"{STEM}-latex.zip", up / f"{STEM}-code-and-data.zip"
    write_zip(zl, STEM, latex)
    write_zip(zc, f"{STEM}-code-and-data", code)
    print(f"archives: {len(latex)} LaTeX files, {len(code)} code-and-data files", flush=True)

    trial_note = ""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        with zipfile.ZipFile(zl) as z:
            z.extractall(tmp / "latex")
        d = tmp / "latex" / STEM
        env = dict(os.environ, SOURCE_DATE_EPOCH=str(EPOCH), FORCE_SOURCE_DATE="1")
        ok = True
        for _ in range(2):
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "statement.tex"], cwd=d, env=env,
                               capture_output=True)
            ok = ok and r.returncode == 0
        warnings = re.findall(r"[^\n]*(?:Warning|Overfull|Underfull|undefined)[^\n]*",
                              (d / "statement.log").read_text(errors="replace"))
        check(ok, "LaTeX compiles from the archive in two passes")
        if a.trial and warnings:
            trial_note = f"TRIAL BUILD: DO NOT UPLOAD ({len(warnings)} LaTeX warnings accepted)"
            print(f"  WARN  {len(warnings)} LaTeX warnings accepted for a trial build, e.g. {warnings[0].strip()[:90]}")
        else:
            check(not warnings, "no LaTeX warnings, font substitutions included" +
                  (f" (first: {warnings[0].strip()[:90]})" if warnings else ""))
        try:
            info = subprocess.run(["pdfinfo", "statement.pdf"], cwd=d, capture_output=True, text=True).stdout
            pages = re.search(r"Pages:\s+(\d+)", info).group(1)
        except (OSError, AttributeError):
            pages = "unknown"
        shutil.copy(d / "statement.pdf", up / f"{STEM}.pdf")

        with zipfile.ZipFile(zc) as z:
            z.extractall(tmp / "code")
        c = tmp / "code" / f"{STEM}-code-and-data"
        rev, script, want = SCORER
        # Canonical stdout encoding and LF on Windows, without changing the archived scorer or log.
        runner = ("import runpy,sys,pathlib; p=sys.argv.pop(1); "
                  "sys.argv[0]=p; sys.path.insert(0,str(pathlib.Path(p).resolve().parent)); "
                  "sys.stdout.reconfigure(encoding='utf-8',newline=chr(10)); runpy.run_path(p,run_name='__main__')")
        r = subprocess.run([a.python, "-B", "-c", runner, f"{rev}/{script}"], cwd=c, capture_output=True)
        check(r.returncode == 0 and r.stdout == (c / rev / want).read_bytes(),
              "the H1 scorer reproduces score_sc.txt byte for byte")

    lines = ["The Lowest Note: A Geometric Theory of the Yang-Mills Mass Gap, version 10: Zenodo drop"]
    if trial_note:
        lines.append(trial_note)
    lines += [f"version-10 commit: {PIN}",
              "evidence revisions: " + ", ".join(cmt[:8] for cmt, _ in EVIDENCE),
              f"built: {dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}",
              "checks: LaTeX compiles with " + ("its warnings accepted (trial)" if trial_note else "no warnings")
              + "; every archived file matches its git blob; the H1 scorer reproduces score_sc.txt byte for byte",
              f"pdf pages: {pages}",
              "", "file  bytes  sha256  md5"]
    for name in (f"{STEM}.pdf", zl.name, zc.name):
        p = up / name
        lines.append(f"{name}  {p.stat().st_size}  {digest(p, 'sha256')}  {digest(p, 'md5')}")
    (up / "MANIFEST.txt").write_text("\n".join(lines) + "\n")
    print(("TRIAL " if trial_note else "") + f"built: {up}", flush=True)


if __name__ == "__main__":
    main()
