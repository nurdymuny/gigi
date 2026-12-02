"""Replay the public By Enough sector-zero model through isolated native GQL."""

import argparse
import hashlib
import importlib
import json
import math
from pathlib import Path
import subprocess
import sys
import urllib.request

import numpy as np
from scipy.optimize import brentq

from conduct_settle_live import Engine


ROOT = Path(__file__).resolve().parents[2]
PAPER_COMMIT = "08471a673e063f9e55548bc7878daa9411c8f670"
SOURCES = {
    "ricci_su3_test2_family.py": (
        f"https://raw.githubusercontent.com/nurdymuny/gigi/{PAPER_COMMIT}/scripts/ricci_su3_test2_family.py",
        "2303f38ca3822cdc3c17a27164f614e36174de9e83f24f591c42e8eae1451305",
    ),
    "ricci_su2_spin_sector.py": (
        f"https://raw.githubusercontent.com/nurdymuny/gigi/{PAPER_COMMIT}/scripts/ricci_su2_spin_sector.py",
        "9c4ba749f4ff96e045022315e744086d257399b1287383a91f756472f999bf50",
    ),
    "by-enough-v1.1.pdf": (
        "https://www.davisgeometric.com/research/evidence/helike/2026-11-25/by-enough-v1.1.pdf",
        "c05ce8d1f8c3226e9326bda95333cefdc0128f7b4d08d8fbc10124bdf7f9d129",
    ),
    "region_j12.json": (
        f"https://raw.githubusercontent.com/nurdymuny/gigi/{PAPER_COMMIT}/research/edge-paper-figures-20261122/region_j12.json",
        "923efc26a9ed936cdd2e80f89420b75f881d0a696bec27d64ddd8d0adb898202",
    ),
}
GAP = 1e-6
MAX_SIN = 1e-3
TOL = 2e-10
FRAME = "berger_t3_sector0"
OPERATOR = "h_plus_ggt"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def read_model(cache):
    cache.mkdir(parents=True, exist_ok=True)
    for name, (url, want) in SOURCES.items():
        path = cache / name
        if not path.is_file():
            with urllib.request.urlopen(url, timeout=60) as response:
                raw = response.read()
            assert hashlib.sha256(raw).hexdigest() == want, name
            path.write_bytes(raw)
        assert digest(path) == want, name
    sys.path.insert(0, str(cache.resolve()))
    source = importlib.import_module("ricci_su3_test2_family")
    assert Path(source.__file__).resolve() == (cache / "ricci_su3_test2_family.py").resolve()
    return source


def eigenvalue(x):
    return x * x + 10 * math.sqrt(3) * x / 3 - 11 / 12


def explicit_rival(x):
    a, b, d = 35 / 6, 5 * math.sqrt(3) - 3 * x, x * x + 57 / 4
    return (a + d - math.hypot(a - d, 2 * b)) / 2


def cubic(x):
    return 30*x**3 + 55*math.sqrt(3)*x*x/2 - 775*x/2 + 657*math.sqrt(3)/8


def matrices(source, archive):
    spin, brackets, gauge_brackets = source.su2_data()
    t = 3
    y = 1.5
    # Replay the archived figure's crossing as the actual input snapshot.
    row, = [r for r in archive["rows"] if (r["t"], r["y"]) == (t, y)]
    event, = [v for v in row["changes"] if v["dir"] == "up" and -5 < v["x"] < -4]
    assert event["block_left"] == event["block_right"] == [0, -1]
    crossing = event["x"]
    assert abs(crossing - brentq(cubic, -5, -4, xtol=1e-14)) < 2e-12
    assert abs(cubic(crossing)) < 2e-10
    points = {"helike_before": -3., "helike_after": -5., "helike_tie": crossing}
    identity = np.eye(3)
    out = {}
    for name, x in points.items():
        h, g = source.hessian_and_gauge(brackets, [t, 1, 1], gauge_brackets,
            [x*identity[0], y*identity[1], y*identity[2]], spin.spin_rep(0))
        native = h + g @ g.conj().T
        assert (native.shape == (9, 9) and not np.any(native.imag)
                and np.array_equal(native.real, native.real.T))
        out[name] = native.real
    return points, out


def insert(engine, name, a):
    schema = dict(fields=dict(vertex_a="numeric", vertex_b="numeric", h="numeric", mass="numeric"),
                  keys=["vertex_a", "vertex_b"])
    engine.ok("/v1/bundles", dict(name=name, schema=schema))
    n = a.shape[0]
    rows = [dict(vertex_a=i, vertex_b=j, h=float(a[i, j]), mass=float(i == j))
            for i in range(n) for j in range(i, n)]
    engine.ok(f"/v1/bundles/{name}/insert", dict(records=rows))


def query(target, count=2):
    return (f"TRACK_MODE helike_before TO {target} ON h METRIC mass CHART {FRAME} "
            f"OPERATOR {OPERATOR} FROM_RANK 0 COUNT {count} GAP {GAP:.6f} MAX_SIN {MAX_SIN};")


def expected_groups(e):
    starts = [0, *(int(i) + 1 for i in np.flatnonzero(np.diff(e) > GAP * max(abs(e)))), len(e)]
    return list(zip(starts, starts[1:]))


def eig_solve(a):
    spectrum, basis = np.linalg.eigh(a)
    assert (np.linalg.norm(a @ basis - basis * spectrum) < 1e-10
            and np.linalg.norm(basis.T @ basis - np.eye(9)) < 1e-10)
    return spectrum, basis


def projector(basis):
    return basis @ basis.T


def verify(rows, reference, matrix, point, target):
    assert rows["count"] == len(rows["rows"])
    summary, *evidence = rows["rows"]
    assert (summary["kind"], summary["dimension"], summary["count"], summary["from_rank"]) == ("summary", 9, 2, 0)
    assert (summary["chart"], summary["operator"], summary["gap"], summary["max_sin"]) == (FRAME, OPERATOR, GAP, MAX_SIN)
    spectrum, v = eig_solve(matrix)
    np.testing.assert_allclose(summary["right_spectrum"], spectrum, rtol=0, atol=TOL)
    ref_spec, u = eig_solve(reference)
    np.testing.assert_allclose(summary["left_spectrum"], ref_spec, rtol=0, atol=TOL)
    assert max(summary[x] for x in ("left_residual", "right_residual",
                                   "left_orthogonality", "right_orthogonality")) < 1e-12
    # Exact plane from the publication, independent of the numeric eigensolver.
    helike = np.zeros((9, 2))
    helike[[4, 8], 0] = [1., -1.]
    helike[[5, 7], 1] = [1., 1.]
    helike /= math.sqrt(2)
    np.testing.assert_allclose(matrix @ helike, eigenvalue(point) * helike, rtol=0, atol=2e-12)
    if target == "helike_after":
        np.testing.assert_allclose(spectrum[:2], explicit_rival(point), rtol=0, atol=TOL)
        np.testing.assert_allclose(spectrum[2:4], eigenvalue(point), rtol=0, atol=TOL)
        assert spectrum[1] < spectrum[2] - 1.6
    elif target == "helike_before":
        np.testing.assert_allclose(spectrum[:2], eigenvalue(point), rtol=0, atol=TOL)
    else:
        np.testing.assert_allclose(spectrum[:4], eigenvalue(point), rtol=0, atol=TOL)
        assert abs(explicit_rival(point) - eigenvalue(point)) < TOL

    candidates = [r for r in evidence if r["kind"] == "candidate"]
    groups = expected_groups(spectrum)
    assert [(r["start_rank"], r["end_rank_exclusive"]) for r in candidates] == groups
    for r, (i, j) in zip(candidates, groups, strict=True):
        np.testing.assert_allclose([r["eigenvalue_min"], r["eigenvalue_max"]],
                                   spectrum[[i, j-1]], rtol=0, atol=TOL)
        if j-i != 2:
            assert "max_sine" not in r and "principal_sines" not in r and not r["selected"]
        else:
            alt = v[:, i:j]
            sines = np.linalg.svd(u[:, :2] - projector(alt) @ u[:, :2], compute_uv=False)[::-1]
            np.testing.assert_allclose(r["principal_sines"], sines, rtol=0, atol=2e-11)
            independent_norm = np.max(np.abs(np.linalg.eigvalsh(projector(helike) - projector(alt))))
            assert abs(r["max_sine"] - independent_norm) < 2e-11

    def check_basis(side, form, lam):
        entries = [r for r in evidence if r["kind"] == "basis" and r["side"] == side]
        assert [r["column"] for r in entries] == [0, 1]
        basis = np.asarray([r["coordinates"] for r in entries]).T
        assert np.linalg.norm(basis.T @ basis - np.eye(2)) < 2e-12
        assert np.linalg.norm(projector(helike) - projector(basis)) < 2e-12
        assert np.linalg.norm(form @ basis - lam * basis) < 2e-11

    check_basis("reference", reference, eigenvalue(-3.))
    if target == "helike_tie":
        assert summary["status"] == "unresolved"
        assert not {"target_max_sine", "target_start_rank", "rank_change"}.intersection(summary)
        assert groups[0] == (0, 4) and not any(r["selected"] for r in candidates)
        assert not any(r.get("side") == "target" for r in evidence)
    else:
        rank = 2 if target == "helike_after" else 0
        assert summary["status"] == "matched"
        assert summary["target_start_rank"] == summary["rank_change"] == rank
        assert summary["target_max_sine"] < 1e-10
        assert [r["start_rank"] for r in candidates if r["selected"]] == [rank]
        check_basis("target", matrix, eigenvalue(point))
    return dict(summary=summary, x=point, expected_rank_groups=groups,
                analytic_helike=eigenvalue(point), analytic_rival=explicit_rival(point))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary", required=True, type=Path)
    p.add_argument("--cache", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--expect-unknown", action="store_true", help="negative control against pre-verb binary")
    args = p.parse_args()
    args.output.mkdir()
    before = (git("write-tree"), digest(args.binary))
    source = read_model(args.cache)
    archive = json.loads((args.cache / "region_j12.json").read_bytes())
    points, forms = matrices(source, archive)
    with Engine(args.binary, args.output, public_bundles="helike_before,helike_after") as engine:
        if args.expect_unknown:
            status, body = engine.call("/v1/gql", dict(query=query("helike_after")))
            assert status == 400 and "Unknown statement" in body["error"] and "TRACK_MODE" in body["error"]
            print(ascii(body["error"]))
            return
        for name, form in forms.items():
            insert(engine, name, form)
        results = {}
        for name, form in forms.items():
            response = engine.ok("/v1/gql", dict(query=query(name)))
            results[name] = verify(response, forms["helike_before"], form, points[name], name)
            summary = results[name]["summary"]
            print(name, summary["status"], "rank", summary.get("target_start_rank"),
                  "max_sine", summary.get("target_max_sine"),
                  "first_four", summary["right_spectrum"][:4])
        # Positive control distinguishes a registered public route from a blanket 404.
        assert engine.ok("/v1/public/gql", dict(query="SHOW BUNDLES;"))["bundles"] == ["helike_after", "helike_before"]
        public_status, public_body = engine.call("/v1/public/gql", dict(query=query("helike_after")))
        assert public_status == 403 and "verb not allowed" in public_body["error"] and "rows" not in public_body
        refusal, error = engine.call("/v1/gql", dict(query=query("helike_after", 1)))
        assert refusal == 500 and "whole reference cluster" in error["error"] and "rows" not in error

    assert (git("write-tree"), digest(args.binary)) == before, "source index or binary changed during replay"
    assert not git("diff", "--name-only") and not git("ls-files", "--others", "--exclude-standard"), "stage exact replay source"
    report = dict(status="PASS", source_tree=before[0], binary_sha256=before[1], input_commit=PAPER_COMMIT,
                  sources={name: dict(url=url, sha256=sha) for name, (url, sha) in SOURCES.items()},
                  operator=OPERATOR, chart=FRAME, t=3, y=1.5, j=0, gap=GAP, max_sin=MAX_SIN,
                  public_status=public_status, partial_reference_status=refusal, results=results)
    (args.output / "helike.PASS.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
