"""CP06: replay timestamped UCI hand trajectories through native live GQL."""

from collections import deque
import argparse
import csv
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import subprocess
import urllib.request
import zipfile

from conduct_settle_live import Engine


ROOT = Path(__file__).resolve().parents[2]
URL = "https://archive.ics.uci.edu/static/public/302/gesture+phase+segmentation.zip"
SOURCE_SHA = "58e7259cf700fa5001ade8983bea853508c529ede030e97e76decb9952352693"
CITATION = "Madeo, Wagner & Peres (2013), Gesture Phase Segmentation, UCI, DOI 10.24432/C5Z32C, CC BY 4.0"
FIELDS = ("rhx", "rhy", "rhz")
WINDOWS = {"long_close": (234, 284), "hidden_axis": (641, 672), "short": (890, 904), "gap": (469, 474)}
TOLERANCE = 2
CAP = 100


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def get_traces(path):
    if not path.exists():
        with urllib.request.urlopen(URL, timeout=60) as response:
            path.write_bytes(response.read())
    archive = path.read_bytes()
    assert hashlib.sha256(archive).hexdigest() == SOURCE_SHA, "source archive changed"
    with zipfile.ZipFile(io.BytesIO(archive)) as dataset:
        csv_bytes = dataset.read("c3_raw.csv")
    source = list(csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))))
    assert len(source) == 1448
    traces = {}
    for name, (start, end) in WINDOWS.items():
        rows = source[start:end]
        if name != "gap":
            assert all(row["phase"] == "Stroke" for row in rows)
            assert source[start - 1]["phase"] != "Stroke" and source[end]["phase"] != "Stroke"
        traces[name] = [dict(id=str(i), timestamp=int(row["timestamp"]),
                             **{field: float(row[field]) for field in FIELDS})
                        for i, row in enumerate(rows, start)]
    return traces, hashlib.sha256(csv_bytes).hexdigest()


def squared(a, b):
    return sum((Fraction(x) - Fraction(y))**2 for x, y in zip(a, b, strict=True))


def root(x):
    with localcontext() as ctx:
        ctx.prec = 80
        return (Decimal(x.numerator) / Decimal(x.denominator)).sqrt()


def threshold_oracle(a, b):
    """Binary search exact squared distances; decision via graph BFS, not minimax DP."""
    grid = [[squared(p, q) for q in b] for p in a]
    thresholds = sorted(set(x for row in grid for x in row))
    end = (len(a) - 1, len(b) - 1)

    def reachable(cap):
        if grid[0][0] > cap:
            return False
        queue, seen = deque([(0, 0)]), {(0, 0)}
        while queue:
            i, j = queue.popleft()
            if (i, j) == end:
                return True
            for u, v in ((i + 1, j), (i, j + 1), (i + 1, j + 1)):
                if u <= end[0] and v <= end[1] and (u, v) not in seen and grid[u][v] <= cap:
                    seen.add((u, v))
                    queue.append((u, v))
        return False

    lo, hi = 0, len(thresholds) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if reachable(thresholds[mid]):
            hi = mid
        else:
            lo = mid + 1
    assert reachable(thresholds[lo]) and (lo == 0 or not reachable(thresholds[lo - 1]))
    return thresholds[lo]


def gql(left, right, fields):
    chart = "c3_camera_xyz" if fields == FIELDS else "c3_camera_xz"
    return (f"COMPARE_PATHS {left} TO {right} ON ({', '.join(fields)}) ALONG timestamp "
            f"CHART {chart} UNIT source_coordinate CLOCK_UNIT source_tick TOLERANCE {TOLERANCE} MAX_GAP {CAP};")


def verify(response, left, right, fields, expectation):
    summary, *witness = response["rows"]
    assert response["count"] == len(witness) + 1 and summary["kind"] == "summary"
    assert summary["verdict"] == expectation and summary["coordinate_fields"] == ",".join(fields)
    assert len(witness) == summary["witness_count"] <= len(left) + len(right) - 1
    assert (summary["left_count"], summary["right_count"]) == (len(left), len(right))
    assert (summary["tolerance"], summary["max_gap"]) == (TOLERANCE, CAP)
    acquired = [left, right]
    stored = [[None] * len(left), [None] * len(right)]
    for name, rows in zip(("left", "right"), acquired, strict=True):
        assert summary[name + "_duration"] == rows[-1]["timestamp"] - rows[0]["timestamp"]
        assert summary[name + "_max_gap"] == max(b["timestamp"] - a["timestamp"] for a, b in zip(rows, rows[1:]))
    previous = None
    for step, match in enumerate(witness):
        assert match["kind"] == "match" and match["step"] == step
        i, j = match["left_index"], match["right_index"]
        assert 0 <= i < len(left) and 0 <= j < len(right)
        assert ((i, j) == (0, 0)) if previous is None else (
            i - previous[0], j - previous[1]) in ((0, 1), (1, 0), (1, 1))
        previous = (i, j)
        for side, (name, idx) in enumerate(zip(("left", "right"), (i, j), strict=True)):
            raw = acquired[side][idx]
            point = match[name + "_point"]
            assert len(point) == len(fields) and all(abs(x - raw[f]) <= 2e-14 for x, f in zip(point, fields, strict=True))
            assert stored[side][idx] is None or stored[side][idx] == point
            stored[side][idx] = point
            assert match[name + "_clock"] == raw["timestamp"]
            assert match[name + "_elapsed"] == raw["timestamp"] - acquired[side][0]["timestamp"]
        d = squared(match["left_point"], match["right_point"])
        assert Fraction(match["distance_lower"])**2 <= d <= Fraction(match["distance_upper"])**2
    assert previous == (len(left) - 1, len(right) - 1) and all(None not in side for side in stored)
    d2 = threshold_oracle(*stored)
    duration_free = root(d2)
    longest_edge = root(max(squared(p, q) for trace in stored for p, q in zip(trace, trace[1:])))
    endpoint = root(max(squared(stored[0][i], stored[1][i]) for i in (0, -1)))
    with localcontext() as ctx:
        ctx.prec = 80
        lower = max(endpoint, duration_free - longest_edge, Decimal(0))
    assert Fraction(summary["discrete_lower"])**2 <= d2 <= Fraction(summary["discrete_upper"])**2
    assert Decimal(summary["edge_upper"]) >= longest_edge
    assert Decimal(summary["polyline_lower"]) <= lower + Decimal("1e-75")
    assert summary["polyline_upper"] == summary["discrete_upper"]
    assert abs(Decimal(summary["polyline_lower"]) - lower) < Decimal("1e-12")
    if expectation == "different":
        assert lower > TOLERANCE
    else:
        assert duration_free < TOLERANCE
    bottleneck = witness[summary["bottleneck_step"]]
    assert bottleneck["distance_upper"] == summary["discrete_upper"] == max(m["distance_upper"] for m in witness)
    return dict(summary=summary, discrete_oracle=str(duration_free), endpoint_max=str(endpoint),
                bottleneck={**bottleneck, "left_source_row": int(left[bottleneck["left_index"]]["id"]),
                            "right_source_row": int(right[bottleneck["right_index"]]["id"])})


def plot(out, traces, bottleneck):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 10, "svg.hashsalt": "compare-paths-c3-v1"})
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.0), layout="constrained")
    for name, color in (("hidden_axis", "#925217"), ("short", "#17566c")):
        rows = traces[name]
        label = f"Rows {rows[0]['id']}-{rows[-1]['id']}"
        axes[0].plot([r["rhx"] for r in rows], [r["rhz"] for r in rows], color=color, lw=2, label=label)
        elapsed = [r["timestamp"] - rows[0]["timestamp"] for r in rows]
        axes[1].plot(elapsed, [r["rhy"] for r in rows], color=color, lw=2)
        index = bottleneck[("left" if name == "hidden_axis" else "right") + "_index"]
        axes[0].scatter([rows[index]["rhx"]], [rows[index]["rhz"]], color=color, zorder=3)
        axes[1].scatter([elapsed[index]], [rows[index]["rhy"]], color=color, zorder=3)
    axes[0].set(title="XZ projection (axes scaled independently)", xlabel="Hand X (source units)", ylabel="Hand Z (source units)")
    axes[1].set(title="The omitted Y coordinate", xlabel="Elapsed time (source ticks)", ylabel="Hand Y (source units)")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(color="#dfe5e8", linewidth=0.8)
        ax.set_axisbelow(True)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=2, frameon=False)
    fig.suptitle("Two recorded UCI strokes in one camera frame; dots show the full-XYZ witness pair")
    svg = io.StringIO()
    fig.savefig(svg, format="svg", metadata={"Date": None})
    clean_svg = "\n".join(line.rstrip() for line in svg.getvalue().splitlines())
    (out / "recorded-strokes.svg").write_bytes((clean_svg + "\n").encode("utf-8"))
    fig.savefig(out / "recorded-strokes.png", dpi=160)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary", type=Path, required=True)
    p.add_argument("--archive", type=Path, required=True, help="cache path for the original UCI ZIP")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--plot", action="store_true", help="requires matplotlib")
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    binary = args.binary.resolve(strict=True)
    binary_sha = hashlib.sha256(binary.read_bytes()).hexdigest()
    tree = git("write-tree")
    traces, member_sha = get_traces(args.archive)
    results = {}
    with Engine(binary, args.output) as gigi:
        for name, rows in traces.items():
            gigi.ok("/v1/bundles", {"name": name, "schema": {
                "fields": {"id": "text", "timestamp": "numeric", **{f: "numeric" for f in FIELDS}},
                "keys": ["id"],
            }})
            inserted = gigi.ok(f"/v1/bundles/{name}/insert", {"records": rows})
            assert inserted["count"] == len(rows), (name, inserted)
        for case, left, right, fields, expectation in (
            ("close_different_durations", "long_close", "short", FIELDS, "within_tolerance"),
            ("full_state_diverges", "hidden_axis", "short", FIELDS, "different"),
            ("projection_hides_divergence", "hidden_axis", "short", ("rhx", "rhz"), "within_tolerance"),
        ):
            query = gql(left, right, fields)
            response = gigi.ok("/v1/gql", {"query": query})
            results[case] = verify(response, traces[left], traces[right], fields, expectation)
        status, response = gigi.call("/v1/gql", {"query": gql("gap", "short", FIELDS)})
        assert status == 500 and "40036" in response["error"] and "MAX_GAP 100" in response["error"]
        results["recorded_gap"] = dict(status=status, error=response["error"])
    close = results["close_different_durations"]["summary"]
    full = results["full_state_diverges"]
    assert (close["left_duration"], close["right_duration"]) == (1632, 433)
    assert Decimal(full["endpoint_max"]) < TOLERANCE and full["summary"]["polyline_lower"] > 3
    assert results["projection_hides_divergence"]["summary"]["polyline_upper"] < 1.7
    if args.plot:
        plot(args.output, traces, full["bottleneck"])
    assert hashlib.sha256(binary.read_bytes()).hexdigest() == binary_sha
    assert not git("diff", "--name-only") and not git("ls-files", "--others", "--exclude-standard"), "stage the exact source before the worked gate"
    assert tree == git("write-tree"), "source index changed during the gate"
    report = dict(status="PASS", citation=CITATION, source_url=URL, source_sha256=SOURCE_SHA,
                  member="c3_raw.csv", member_sha256=member_sha, row_windows=WINDOWS,
                  source_tree=tree,
                  binary_sha256=binary_sha, results=results)
    (args.output / "worked-case.PASS.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for name, result in results.items():
        if "summary" in result:
            s = result["summary"]
            print(f"{name}: {s['verdict']}, polyline bounds [{s['polyline_lower']:.8f}, {s['polyline_upper']:.8f}]")
        else:
            print(f"{name}: HTTP {result['status']} {result['error']}")


if __name__ == "__main__":
    main()
