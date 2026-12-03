"""Replay the version 2 corrections without running the underlying scans."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import sympy as sp
from scipy.optimize import brentq

import by_enough_check as builder


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_meron():
    s = sp.symbols("s", positive=True)
    m = sp.Matrix(3, 3, sp.symbols("m:9", real=True))
    f = [m.row((i + 1) % 3).cross(m.row((i + 2) % 3)) - a * m.row(i)
         for i, a in enumerate([2 * s, 2 / s, 2 / s])]
    energy = sum(fi.dot(fi) for fi in f) / 2
    v = (s * sp.sqrt(9 * s**2 + 16) - 3 * s**2) / 2
    x, y = (2 - v) / s, sp.sqrt(v)
    at_meron = dict(zip(m, sp.diag(x, y, y)))
    residuals = [sp.simplify(sp.diff(energy, z).subs(at_meron)) for z in m]
    require(residuals == [0] * 9, "a homogeneous derivative did not vanish")
    require(sp.simplify(v**2 + 3 * s**2 * v - 4 * s**2) == 0, "meron root")
    require(sp.simplify(v - 2 * s * x + (x - 2 / s)**2) == 0, "curvature identity")
    return {"homogeneous_gradient": [int(r) for r in residuals],
            "share_minus_2B": {str(t): float((2 * (x - 2 / s)**2).subs(s, sp.sqrt(t)))
                              for t in (2, 3, 4, 6, 8)}}


def tally(rows):
    return {
        "scored": len(rows),
        "failures": sum(p["rho_s"] >= 0.5 for p in rows),
        "nonpositive_failures": sum(p["x_star"] <= 0 and p["rho_s"] >= 0.5 for p in rows),
        "charged_failures": sum(p["competitor"][1] != 0 and p["rho_s"] >= 0.5 for p in rows),
        "median": float(np.median([p["rho_s"] for p in rows])),
        "lower_charge_one": sum(p["x_lo_block"][0] == 0 and abs(p["x_lo_block"][1]) == 1 for p in rows),
        "lower_neutral": sum(p["x_lo_block"] == [0, 0] for p in rows),
    }


def check_draw(points):
    rows = [p for p in points if p.get("x_star") is not None]
    p, = (p for p in rows if p["draw"] == 159)
    y, t = p["rho"], p["t"]

    def gap(j, q, x):
        levels, *_ = builder.block_eigs(j / 2, x, y, t)
        return float(levels[int(q + j / 2 + 2), 0] - builder.lam_tw(j, x, y, t))

    def mode(x):
        _, j, q = min((g, j, q) for j in range(13)
                      for g, q in (builder.gap_blocks(j, x, y, t),))
        return [j, abs(q)]

    checks = {}
    for label, x, side, actual, old in (
        ("upper", p["x_star"], 1, [5, 3.5], p["competitor"]),
        ("lower", p["x_lo"], -1, [0, 1], p["x_lo_block"]),
    ):
        original = [old[0], abs(old[1])]
        require(original != actual, f"{label}: no distinction from the old label")
        require(mode(x) == mode(x + side * 1e-7) == actual, f"{label}: root mode")
        require(mode(x + side * 1e-4) == original, f"{label}: old offset did not reproduce")
        residual = gap(*actual, x)
        require(abs(residual) < 1e-9 < gap(*original, x), f"{label}: wrong zero or near tie")
        r = brentq(lambda z: gap(*original, z), x - 1e-4, x + 1e-4, xtol=2e-15)
        require(0 < side * (r - x) < 1e-4, f"{label}: wrong crossing order")
        checks[label] = {"x": x, "crossing_mode": actual, "mode_at_original_offset": original,
                         "root_residual": residual, "later_mode_root_minus_x": r - x}

    x, h = p["x_star"], 1e-5
    j, q = checks["upper"]["crossing_mode"]
    gap_diff = gap(j, q, x + h) - gap(j, q, x - h)
    twist_diff = builder.lam_tw(j, x + h, y, t) - builder.lam_tw(j, x - h, y, t)
    ratio = float(abs(1 + gap_diff / twist_diff))
    require(abs(ratio - 0.70611192) < 1e-7 and p["rho_s"] < 0.5, "slope-ratio correction")
    revised = dict(p, rho_s=ratio, competitor=checks["upper"]["crossing_mode"],
                   x_lo_block=checks["lower"]["crossing_mode"])
    frozen, amended = tally(rows), tally([revised if row is p else row for row in rows])
    keys = ("scored", "failures", "nonpositive_failures", "charged_failures",
            "lower_charge_one", "lower_neutral")
    require([frozen[k] for k in keys] == [193, 129, 70, 124, 110, 1], "frozen tally")
    require([amended[k] for k in keys] == [193, 130, 71, 125, 111, 0], "amended tally")
    return {"draw": 159, "roots": checks, "frozen_ratio": p["rho_s"], "corrected_ratio": ratio,
            "frozen_tallies": frozen, "corrected_tallies": amended}


def sampled_margin(grid):
    grid = grid.values() if isinstance(grid, dict) else grid
    rows = [g for g in grid if 7 <= g["t"] <= 10 and 1 <= g["y"] <= 3]
    result = {}
    for step, expected, point in [(0.5, 0.0196, (7, 1.5)), (0.25, 0.0189, (7, 1.75))]:
        row = min((g for g in rows if g["y"] / step == round(g["y"] / step)),
                  key=lambda g: g["edge_x"])
        delta = min(row["edge_x"], 0) + 0.02
        require((row["t"], row["y"]) == point and round(delta, 4) == expected, "sampled margin")
        result[str(step)] = {"t": row["t"], "y": row["y"], "edge": row["edge_x"], "margin": delta}
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    source = args.repo / "research/edge-theorem-20261121"
    paths = ["wp4_general_fields.json", "wp1_competitor_map.json"]
    data = {name: (source / name).read_bytes() for name in paths}
    receipt = {
        "schema": "by-enough-v2-audit-1",
        "input_sha256": {name: hashlib.sha256(value).hexdigest() for name, value in data.items()},
        "meron": check_meron(),
        "test_b": check_draw(json.loads(data[paths[0]])["points"]),
        "slab_sampled_margin": sampled_margin(json.loads(data[paths[1]])["grid"]),
        "status": "pass",
    }
    result = json.dumps(receipt, indent=2, allow_nan=False) + "\n"
    with args.out.open("x", encoding="utf-8", newline="\n") as f:
        f.write(result)
    print("PASS: meron, draw 159, frozen/amended tallies, and two sampled margins")


if __name__ == "__main__":
    main()
