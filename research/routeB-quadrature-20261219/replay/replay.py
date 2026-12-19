"""Replay of the route-B quadrature prototype in a scratch copy (19 December 2026).

Run from the repository root:
    python research/routeB-quadrature-20261219/replay/replay.py

Copies the prototype's four programs to an empty temporary folder, runs its ten tests, regenerates results.json and
metric_results.json there, saves them here as *.replay.json and compares every exact rational field with the archived
receipts. The archived files are only read."""
import json
from fractions import Fraction
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROTO = HERE.parent
PROGRAMS = ["quadrature.py", "metric_probe.py", "test_quadrature.py", "test_metric.py"]


def run(args, cwd):
    r = subprocess.run([sys.executable, "-B", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(args)}\n{r.stderr[-2000:]}")
    return r


def main():
    import numpy
    import scipy
    import sympy
    print(f"environment: Python {platform.python_version()}, NumPy {numpy.__version__}, SciPy {scipy.__version__}, "
          f"SymPy {sympy.__version__}")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for name in PROGRAMS:
            shutil.copy(PROTO / name, tmp / name)
        lines = run(["-m", "unittest", "-v"], tmp).stderr.splitlines()
        tests = [ln for ln in lines if " ... " in ln]
        print(f"tests: {sum(ln.endswith('... ok') for ln in tests)} of {len(tests)} ok; final line {lines[-1]!r}")
        run(["quadrature.py", "--bits", "64", "96", "128", "--out", "results.json"], tmp)
        run(["metric_probe.py"], tmp)
        shutil.copy(tmp / "results.json", HERE / "results.replay.json")
        shutil.copy(tmp / "metric_results.json", HERE / "metric_results.replay.json")

    a, b = (json.loads((PROTO / "results.json").read_text()), json.loads((HERE / "results.replay.json").read_text()))
    same = all(x[k] == y[k] for bits in a["certified"] for x, y in zip(a["certified"][bits], b["certified"][bits])
               for k in ("upper_rational", "width_rational", "all_exact_references_contained"))
    print(f"certified rule fields at {', '.join(a['certified'])} bits, degrees 0-9: "
          f"{'identical to' if same else 'DIFFERENT FROM'} the archived results.json")
    low = lambda r: float(max(Fraction(x) for x in r["binary64_exact"][:8]))                   # noqa: E731
    print(f"binary64 diagnostic, largest relative moment error through degree 7: archived {low(a):.6e} "
          f"(SciPy {a['environment']['scipy']}), replay {low(b):.6e} (SciPy {b['environment']['scipy']})")

    m, n = (json.loads((PROTO / "metric_results.json").read_text()),
            json.loads((HERE / "metric_results.replay.json").read_text()))
    exact = ("certified_ideal_rule_error_upper_rational", "reference_tail_upper_rational",
             "ideal_rule_interval_contains_exact_reference_mid")
    same = all(r1["t"] == r2["t"] and r1["entries"][e][k] == r2["entries"][e][k]
               for r1, r2 in zip(m, n) for e in r1["entries"] for k in exact)
    cells = sum(len(r["entries"]) for r in m)
    print(f"metric exact fields ({len(m)} cells, {cells} entries): {'identical to' if same else 'DIFFERENT FROM'} "
          f"the archived metric_results.json")
    diag = ("binary64_direct_error_vs_reference_mid", "binary64_simplified_error_vs_reference_mid")
    moved = sum(r1["entries"][e][k] != r2["entries"][e][k] for r1, r2 in zip(m, n) for e in r1["entries"] for k in diag)
    print(f"metric binary64 diagnostics: {moved} of {2 * cells} values differ from the archived ones (library versions)")


if __name__ == "__main__":
    main()
