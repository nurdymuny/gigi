"""Draw the live TRACK_MODE receipt, not an interpolated crossing curve."""

import argparse
import io
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D
import numpy as np


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("replay", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    report = json.loads((args.replay / "helike.PASS.json").read_bytes())
    assert report["status"] == "PASS"
    receipt = json.loads((args.replay / "receipts.json").read_bytes())
    loss = next(call["response"]["rows"] for call in receipt
                if call["path"] == "/v1/gql" and call["status"] == 200
                and call["response"]["rows"][0]["right_bundle"] == "helike_after")

    def plane(side):
        rows = [x for x in loss if x.get("side") == side]
        q = np.array([x["coordinates"] for x in rows])
        return q.T @ q

    before, after = plane("reference"), plane("target")
    sound, rival, merged = "#155671", "#ad5625", "#67727b"
    cases = ["helike_before", "helike_tie", "helike_after"]
    cases_labels = ["Before: x = -3", "Tie: x near -4.612", "After: x = -5"]
    plt.rcParams["svg.hashsalt"] = "track-mode-helike-v1"
    fig = plt.figure(figsize=(11, 4.7), layout="constrained", facecolor="#ffffff")
    grid = fig.add_gridspec(2, 4, width_ratios=[2.75, 0.1, 1, 1], height_ratios=[1, 0.13])
    rank = fig.add_subplot(grid[0, 0])
    for i, case in enumerate(cases):
        row = report["results"][case]["summary"]
        y = np.array(row["right_spectrum"][:4])
        colors = ([sound, sound, rival, rival] if i == 0
                  else [merged] * 4 if i == 1 else [rival, rival, sound, sound])
        rank.scatter(i + np.array([-0.12, -0.04, 0.04, 0.12]), y, c=colors, s=55, zorder=3)
    rank.set_xticks([0, 1, 2], cases_labels)
    rank.set_xlim(-0.35, 2.35)
    rank.set_ylim(-10., -4.)
    rank.set_ylabel("Classical second variation")
    rank.set_title("The first four eigenvalues", loc="left")
    rank.spines[["right", "top"]].set_visible(False)
    rank.grid(axis="y", color="#d6dce2", lw=0.7)
    handles = [Line2D([], [], marker="o", linestyle="", color=c, label=label)
               for c, label in [(sound, "Tracked plane"), (rival, "Other doublet"), (merged, "Merged cluster")]]
    rank.legend(handles=handles, frameon=False, loc="lower right", fontsize=9)

    for col, q, title in [(2, before, "Before"), (3, after, "After")]:
        ax = fig.add_subplot(grid[0, col])
        im = ax.imshow(q, cmap="RdBu", norm=TwoSlopeNorm(vmin=-0.5, vcenter=0, vmax=0.5),
                       extent=(-.5, 8.5, 8.5, -.5), interpolation="nearest")
        ax.set_title(title + " projector")
        ax.set_xticks([0, 4, 8])
        ax.set_yticks([0, 4, 8])
        ax.set_xlabel("Chart index")
    cax = fig.add_subplot(grid[1, 2:])
    cbar = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[-0.5, 0, 0.5])
    cbar.set_label("Projector entry")
    fig.suptitle("The plane persisted. Its spectral rank changed.", fontsize=16, weight=500)
    args.output.mkdir()
    fig.savefig(args.output / "helike-mode-rank.png", dpi=180)
    svg = io.StringIO()
    fig.savefig(svg, format="svg", metadata={"Date": None})
    clean_svg = "\n".join(line.rstrip() for line in svg.getvalue().splitlines())
    (args.output / "helike-mode-rank.svg").write_bytes((clean_svg + "\n").encode())
    print("Projector difference Frobenius norm:", np.linalg.norm(before-after))


if __name__ == "__main__":
    main()
