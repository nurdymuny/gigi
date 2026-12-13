"""Draw the sector-four figure from the pinned certificate; no spectrum is recomputed."""

import argparse
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch


HERE = Path(__file__).resolve().parent
RECEIPT = HERE.parents[3] / "research" / "by-enough-finite-gaps-20261213" / "receipt.json"
RECEIPT_SHA = "09af27c99a4993f5bfa616389e751c9007852892d162dbf283a01a70fe7970d4"
INK = "#1f2328"
MUTED = "#515961"
RULE = "#a4afb7"
EVEN = "#12635f"
ODD = "#6f3d56"


def load():
    raw = RECEIPT.read_bytes()
    if sha256(raw).hexdigest() != RECEIPT_SHA:
        raise ValueError("finite-gap receipt does not match the pinned SHA-256")
    record = json.loads(raw)
    if (record["status"] != "CERTIFIED" or record["inputs"]["epsilon"] != "1/200"
            or record["domain"]["slabs"] != 1
            or [v["halfturn"] for v in record["levels"]] != [1, -1, 1]
            or len(record["gaps"]) != 2):
        raise ValueError("unexpected finite-gap certificate scope")

    def scaled(box):
        return tuple(Decimal(v).scaleb(6) for v in box["outward_decimal"])

    return [scaled(row["mu"]) for row in record["levels"]], [
        scaled(row) for row in record["gaps"]]


def label_interval(pair):
    return f"[{pair[0]:.10f}, {pair[1]:.10f}]"


def line_arrow(ax, start, end, *, double=False, color=RULE, size=7):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="<->" if double else "-|>",
                                color=color, mutation_scale=size, linewidth=0.9,
                                shrinkA=0, shrinkB=0))


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()

    def note(x, y, msg, **kwargs):
        ax.text(x, y, msg, ha="center", va="center", **kwargs)

    for x, q in ((0.23, -4), (0.75, 4)):
        note(x, 0.885, rf"Twist $q={q:+d}$", fontsize=10)
        ax.plot([x, x, 0.49], [0.83, 0.75, 0.75], color=RULE, linewidth=0.85)
    line_arrow(ax, (0.49, 0.75), (0.49, 0.675))
    note(0.49, 0.609, "Half-turn combinations", fontsize=9, color=MUTED)
    line_arrow(ax, (0.46, 0.554), (0.25, 0.463))
    line_arrow(ax, (0.52, 0.554), (0.73, 0.463))
    note(0.23, 0.407, r"$t_+$  Even", fontsize=10, color=EVEN, weight="semibold")
    note(0.75, 0.407, r"$t_-$  Odd", fontsize=10, color=ODD, weight="semibold")
    line_arrow(ax, (0.23, 0.34), (0.23, 0.145), double=True, color=EVEN, size=8)
    ax.text(0.28, 0.242, r"$\kappa e^2$", ha="left", va="center", color=EVEN, fontsize=10)
    note(0.75, 0.232, "No mixing\nwith the rival", fontsize=9, color=MUTED, linespacing=1.55)
    note(0.23, 0.081, "Rival  Even", fontsize=10, color=EVEN, weight="semibold")
    note(0.23, 0.008, r"$q=0$ at the tie", fontsize=8.5, color=MUTED)


def interval_plot(ax, levels, gaps):
    ax.set(xlim=(0, 1), ylim=(0, 10.9), yticks=[0, 2, 4, 6, 8, 10])
    ax.tick_params(axis="y", labelsize=8, length=3, width=0.6, pad=3, colors=MUTED)
    ax.xaxis.set_visible(False)
    for side, spine in ax.spines.items():
        if side == "left":
            spine.set(color=RULE, linewidth=0.8)
        else:
            spine.set_visible(False)

    for i, pair in enumerate(levels):
        lo, hi = map(float, pair)
        mid = (lo + hi) / 2
        even = i % 2 == 0
        color = EVEN if even else ODD
        # Draw both bounds at their true heights; the resulting band is subpixel.
        ax.fill_between([0.025, 0.285], lo, hi, color=color, alpha=0.35)
        ax.hlines([lo, hi], 0.025, 0.285, color=color, linewidth=0.8)
        ax.text(0.33, mid + 0.25, rf"$\lambda_{i+1}$   {'Even' if even else 'Odd'}",
                fontsize=9.5, color=color, va="center", weight="semibold")
        ax.text(0.33, mid - 0.34, label_interval(pair),
                fontsize=7.7, color=INK, va="center")

    for i, pair in enumerate(gaps):
        bottom = float(levels[i][1])
        top = float(levels[i + 1][0])
        mid = (bottom + top) / 2
        line_arrow(ax, (0.21, bottom + 0.12), (0.21, top - 0.12),
                   double=True, color=MUTED, size=7)
        ax.text(0.33, mid + 0.25, rf"Gap $\lambda_{i+2}-\lambda_{i+1}$",
                fontsize=9, color=MUTED, va="center")
        ax.text(0.33, mid - 0.34, label_interval(pair),
                fontsize=7.7, color=INK, va="center")


def draw(output):
    levels, gaps = load()
    with plt.rc_context({"font.family": "DejaVu Sans", "text.color": INK, "pdf.fonttype": 42,
                         "mathtext.fontset": "dejavusans"}):
        fig = plt.figure(figsize=(6.17, 3.18), facecolor="white")
        for x, title, strap in (
            (0.025, "(a) Half-turn selection", "Schematic (not to scale)"),
            (0.527, r"(b) Certified levels at e = 0.005", r"$\lambda-\lambda_H(x)$ and gaps, in units of $10^{-6}$"),
        ):
            fig.text(x, 0.957, title, color=INK, fontsize=11, weight="semibold", va="top")
            fig.text(x, 0.873, strap, color=MUTED, fontsize=8.5, va="top")
        left = fig.add_axes((0.025, 0.115, 0.445, 0.645))
        right = fig.add_axes((0.570, 0.105, 0.419, 0.673))
        schematic(left)
        interval_plot(right, levels, gaps)
        fig.savefig(output, metadata={"CreationDate": None, "ModDate": None}
                    if output.suffix.lower() == ".pdf" else None, dpi=160)
        plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=HERE / "fig_sector_four_gaps.pdf")
    draw(parser.parse_args().output)
