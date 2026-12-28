"""Verify the printed finite designs and typeset existing calibration records.

Python standard library only. No search, field generation or engine calls.
In the paper directory: python sampling_record.py [archived-data-directory]
Use --write only to regenerate sampling-data.tex after checking the input.
"""
import argparse
import csv
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
REG = "c2ae48bc31ba2fc6a2e4602ecf4e6d0d55f9b4cf"
RUN = "7d4fc691a8095e248188a0de557bac8541683a97"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def log_bounds(t):
    z = F(t - 1, t + 1)
    value = 2 * sum(z**j / j for j in range(1, 41, 2))
    return value, value + 2 * z**41 / (41 * (1 - z*z))


def enclose(lo, hi, places=10):
    q = 10**places
    return f"[{int(lo*q)}, {-(-hi*q // 1)}] / {q}"


def arithmetic():
    a, b = log_bounds(2)
    c, d = log_bounds(3)
    low, high = a / (a + d), b / (b + c)
    require(F(38685280, 10**8) < low < high < F(38685281, 10**8), "alpha")
    print("Exact rational bounds (brackets rounded outwards)")
    print("alpha:", enclose(low, high))
    for name, k, b in [("u", 8, -3), ("v", -5, 2), ("w", 13, -5),
                       ("R13(0)/K", 4, F(-3, 2)), ("delta*/K", -1, F(31, 80))]:
        print(name + ":", enclose(*sorted([k*low + b, k*high + b])))
    # The only floor changes possible in this list would cross an integer.
    # All order comparisons are affine after these floors have been fixed.
    for j in range(-17, 12):
        require(j*low // 1 == j*high // 1, "index crosses zero")
    orders = {}
    for alpha in [low, high]:
        u, v = 8*alpha - 3, 2 - 5*alpha
        w, delta = u - v, F(1, 1000)
        require(u/2 < F(1, 20) < v < u and w > 16*delta, "gap bounds")
        require(F(646, 10**6) < (F(1, 20) - u/2)/4 < F(648, 10**6), "transition")
        def gaps(indices):
            nodes = sorted(((i*alpha) % 1, i) for i in indices)
            require(nodes[0] == (0, 0), "anchor")
            order = [j for _, j in nodes]
            require(order == orders.setdefault(indices, order), "order changed")
            return [(j, k, y-x) for (x, j), (y, k) in
                    zip(nodes, nodes[1:] + [(1, 0)])]
        short = gaps(range(-6, 7))
        require([i for i, _, _ in short] ==
                [0, -5, 3, -2, 6, 1, -4, 4, -1, -6, 2, -3, 5], "node order")
        require(max(g for _, _, g in gaps(range(-6, 6))) == u+v, "G12")
        require(sum(g == u for _, _, g in short) == 5, "five long gaps")
        for j, k, g in short:
            steps = abs(j) + (abs(k) if k else 2)
            require((g == u and steps == 8) or (g == v and steps <= 7), "13 costs")
        block = gaps(range(-6, 11))
        require([(i, j) for i, j, g in block if g == u] == [(-2, 6)]
                and min(g for _, _, g in block) == w, "unsplit gap")
        long = gaps(range(-17, 1))
        require(long[-1] == (-13, 0, w), "unmeasured end")
        for j, k, g in long:
            require((g == v and abs(j-k) == 5) or
                    (g == w and abs(j-k) == 13), "17 schedule")
        require(max((v + 29*delta)/2, (w + 21*delta)/2, w + 13*delta)
                < F(1, 20), "17 upper bound")
    print("13 calls: 5 u-gaps, 8 v-gaps; 17-index comparison: (-2,6) remains.")
    print("17 calls: last node -13; endpoint and interior bounds < K/20.")
    print("Checked finite arithmetic only. Optimality uses the tree proof.")


def calibration(folder):
    def digest(name):
        return hashlib.sha256((folder / name).read_bytes()).hexdigest()

    def rows(name):
        with (folder / name).open(encoding="utf8", newline="") as stream:
            return list(csv.DictReader(stream))

    before, test_a, test_b = [json.loads((folder / name).read_text(encoding="utf8"))
                              for name in ("before-scoring.json", "A.json", "B.json")]
    for obj in [before, test_a, test_b]:
        require(obj["registration"] == REG and obj["source_sha256"] ==
                before["source_sha256"], "registration or source mismatch")
    for name in ["minima", "search"]:
        require(before[name + "_sha256"] == digest(name + ".csv"), "candidate digest")
    zeros, planes, windows, angular = [rows(f + ".csv") for f in
                                      ["zeros", "planes", "windows", "angular"]]
    summary, tracking = test_a["search"], test_b["tracking"]
    require(summary["passed"] and tracking["passed"], "archived status")
    require(len(rows("search.csv")) == summary["cells"] == 24, "cells")
    require(len(zeros) == summary["roots"] == 27 and
            all(int(z["observations"]) == 6 for z in zeros), "grouped zeros")
    require(len(rows("minima.csv")) == summary["detections"] == 162, "locations")
    require(len(planes) == tracking["native_matches"] == 132, "plane rows")
    require(len(windows) == tracking["windows"] == 60, "window rows")
    for data, column, expected in [(zeros, "max_error", summary["max_error"]),
                                   (angular, "error", tracking["errors"]["angular_error"]),
                                   (planes, "error", tracking["errors"]["plane_error"]),
                                   (windows, "error", tracking["errors"]["area_error"])]:
        require(max(float(row[column]) for row in data) == expected, column)
    print("Archived calibration at", RUN)
    print("24 search cells; 27 indexed zeros; 162 locations; 132 plane rows; 60 windows.")
    print("Maximum discrepancies (location, plane, window):", summary["max_error"],
          tracking["errors"]["plane_error"], tracking["errors"]["area_error"])
    for name in sorted(folder.glob("*"), key=lambda path: (path.name.lower(), path.name)):
        if name.suffix in {".csv", ".json"}:
            print(digest(name.name), name.name)

    lines = ["% Typeset from archived rows at " + RUN + "."]

    def macro(name, text):
        lines.append("\\newcommand{\\" + name + "}{" + text + "}")

    for column, name in [("expected", "PredictedZeros"), ("low", "LocatedZeros")]:
        points = []
        for i, ratio in enumerate([4, 3, 2, 1.5]):
            part = [row for row in zeros if float(row["r"]) == ratio]
            require(len(part) == [11, 8, 5, 3][i], "zero count")
            points.extend(f"({row[column]},{i})" for row in part)
        macro(name, " ".join(points))
    chosen = sorted((row for row in windows if int(row["T"]) == 100
                     and float(row["r"]) == 2), key=lambda r: float(r["U"]))
    require([float(r["U"]) for r in chosen] == [1, 10, 100, 1000, 10000], "widths")
    for column in ["A", "B"]:
        macro("Window" + column, " ".join(f"({r['U']},{r[column]})" for r in chosen))
    for mode, name in [("raw", "RawSines"), ("full", "JointSines")]:
        group = sorted((r for r in planes if r["mode"] == mode and r["N"] == "8192"),
                       key=lambda r: int(r["T"]))
        require([int(r["T"]) for r in group] == [10, 100, 1000], "pulse ratios")
        macro(name, " ".join(f"({r['T']},{r['native_high']})" for r in group))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path,
                        default=HERE.parents[2] / "research" / "celestial-memory-20261228")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    arithmetic()
    output = calibration(args.archive)
    target = HERE / "sampling-data.tex"
    if args.write:
        target.write_text(output, encoding="ascii", newline="\n")
    require(target.read_text(encoding="ascii") == output, "stale plot coordinates")
    print("Archived figure coordinates and arithmetic: PASS")
