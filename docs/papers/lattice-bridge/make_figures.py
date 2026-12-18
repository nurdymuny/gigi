"""Figures for The Lattice Bridge. Every data point is read from the two pinned replacement-chart count receipts that
check_counts.py audits (their SHA-256 pins are checked here too); the smooth reference is the exact spin-addition count
from check_counts.py; nothing is typed by hand and nothing is recomputed.
  Fig. 1  (a) the 81 blocks of 2I x 2I: admissible or not, and the smooth values of the lines below 19.5 in each block;
          (b) the reduced count below each registered threshold: the smooth staircase and both meshes' certified counts
  Fig. 2  (a) the distance of each of the 14 certified line enclosures from its smooth value, on both meshes;
          (b) the smallest sign-test margin ratio in each of the 41 blocks, on both meshes
Colour carries one meaning throughout: orange = level 1, blue = V2w, purple = a count shared by both meshes and the
smooth reference, ink = the smooth reference.
Run from the repository root: python docs/papers/lattice-bridge/make_figures.py  ->  figures/fig_*.pdf, and it prints
the plotted values (saved as figures/figure-data.txt)."""
from fractions import Fraction
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_counts as CC  # noqa: E402  (the audited constants, receipt pins and exact reference)

OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)
INK, MUTED, RULE = "#20272d", "#616c74", "#d8dfe3"
ORANGE, BLUE, PURPLE = "#EB6834", "#2A78D6", "#6250D6"
W = 6.3
plt.rcParams.update({"font.family": "serif", "font.serif": ["Palatino", "DejaVu Serif"], "font.size": 8.5,
                     "text.color": INK, "mathtext.fontset": "stix", "pdf.fonttype": 42, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": 8.5,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.minor.width": 0.4,
                     "ytick.minor.width": 0.4, "legend.frameon": False, "legend.fontsize": 7.5,
                     "lines.solid_capstyle": "round"})
MESHES = (("1", "level 1", ORANGE), ("2w", "V2w", BLUE))
ORDER = ("1", "3", "3'", "4", "5", "2", "2'", "4s", "6")       # nonspinorial, then spinorial
TEX = {"1": "1", "2": "2", "2'": "2'", "3": "3", "3'": "3'", "4": "4", "4s": "4_s", "5": "5", "6": "6"}


def name(block, math_mode=True):
    a, b = block.split("x")
    s = rf"{TEX[a]}\boxtimes {TEX[b]}"
    return f"${s}$" if math_mode else s


def receipts():
    """The two audited receipts, by mesh, after checking their pinned hashes."""
    out = {}
    for level, (_, _, wanted, _) in CC.DATA.items():
        raw = CC.canonical(CC.RESEARCH / f"routeB_newchart_level{level}_wilson.json")
        CC.require(sha256(raw).hexdigest() == wanted, f"{level}: pinned receipt hash")
        out[level] = {b["block"]: b for b in json.loads(raw)["blocks"]}
    CC.require(set(out["1"]) == set(out["2w"]) == set(CC.BLOCKS), "block coverage")
    return out


def lines_of(rec, reference):
    """[(block, k, smooth value, {mesh: (lo, hi)})] for the 14 low lines, ordered by smooth value then block."""
    rows = []
    for block in sorted(reference, key=lambda b: (reference[b][:1], ORDER.index(b.split("x")[0]))):
        for k, s in enumerate(reference[block]):
            enc = {m: tuple(CC.exact(rec[m][block]["enclosures"][k][x]) for x in ("lo", "hi")) for m in rec}
            rows.append((block, k, s, enc))
    rows.sort(key=lambda r: (r[2], ORDER.index(r[0].split("x")[0]), r[1]))
    return rows


def tag(ax, s, x=-0.02):
    ax.text(x, 1.04, s, transform=ax.transAxes, ha="right", va="bottom", fontsize=9, color=INK, style="italic")


def save(fig, stem):
    fig.savefig(OUT / f"{stem}.pdf", bbox_inches="tight", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def fig_blocks(rec, reference, report):
    fig = plt.figure(figsize=(W, 2.95))
    ax = fig.add_axes([0.0, 0.0, 0.43, 0.86])
    n = len(ORDER)
    occupied = {}
    for i, a in enumerate(ORDER):
        for j, b in enumerate(ORDER):
            block = f"{a}x{b}"
            x, y = j, n - 1 - i
            if block not in CC.BLOCKS:
                ax.add_patch(Rectangle((x, y), 1, 1, facecolor="white", edgecolor=RULE, lw=0.4, hatch="//////"))
                continue
            counts = {m: rec[m][block]["counts"] for m in rec}
            CC.require(counts["1"] == counts["2w"], f"{block}: the two meshes' counts differ")
            low = reference[block]
            shade = {0: "white", 1: "#d9d5f5", 2: "#a99ee8"}[len(low)]
            ax.add_patch(Rectangle((x, y), 1, 1, facecolor=shade, edgecolor=MUTED, lw=0.5))
            if low:
                occupied[block] = low
                txt = "\n".join(str(int(v)) if v.denominator == 1 else str(v) for v in low).replace("-", "−")
                ax.text(x + 0.5, y + 0.5, txt, ha="center", va="center", fontsize=6.8, color=INK, linespacing=1.0)
    ax.plot([5, 5], [0, n], color=INK, lw=1.1)
    ax.plot([0, n], [n - 5, n - 5], color=INK, lw=1.1)
    ax.set_xlim(0, n)
    ax.set_ylim(0, n)
    ax.set_aspect("equal")
    ax.set_xticks([j + 0.5 for j in range(n)], [f"${TEX[a]}$" for a in ORDER])
    ax.set_yticks([n - 1 - i + 0.5 for i in range(n)], [f"${TEX[a]}$" for a in ORDER])
    ax.xaxis.tick_top()
    ax.tick_params(length=0, labelsize=8, colors=INK)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.text(2.5, n + 1.05, "nonspinorial", ha="center", fontsize=7, color=MUTED)
    ax.text(7.0, n + 1.05, "spinorial", ha="center", fontsize=7, color=MUTED)
    ax.text(n / 2, -0.55, r"right irreducible $\beta$", ha="center", va="top", fontsize=7.5)
    ax.text(-1.05, n / 2, r"left irreducible $\alpha$", ha="center", va="center", rotation=90, fontsize=7.5)
    ax.text(-0.75, n + 0.42, "(a)", ha="right", va="center", fontsize=9, style="italic")
    report.append(f"Fig 1a: 81 blocks, {len(CC.BLOCKS)} admissible, {len(occupied)} hold lines below 39/2, "
                  f"{len(CC.BLOCKS) - len(occupied)} are empty below it; level-1 and V2w counts equal in all "
                  f"{len(CC.BLOCKS)}")
    for block, low in sorted(occupied.items(), key=lambda kv: (kv[1][0], ORDER.index(kv[0].split("x")[0]))):
        report.append(f"  {block:6s} smooth {', '.join(map(str, low))}")

    bx = fig.add_axes([0.56, 0.10, 0.44, 0.76])
    sig = [float(t) for t in CC.THRESHOLDS]
    values = sorted(v for low in reference.values() for v in low)
    xs, ys, c = [-4.0], [0], 0
    for v in values:
        xs += [float(v), float(v)]
        ys += [c, c + 1]
        c += 1
    xs.append(20.5)
    ys.append(c)
    for t in sig:
        bx.axvline(t, color=RULE, lw=0.7, zorder=0)
    bx.plot(xs, ys, color=INK, lw=1.0, zorder=2, label="smooth reference")
    totals = {}
    for m, label, colour in MESHES:
        tot = [sum(rec[m][b]["counts"][i] for b in rec[m]) for i in range(len(sig))]
        full = [sum(rec[m][b]["counts"][i] * CC.BLOCKS[b] for b in rec[m]) for i in range(len(sig))]
        totals[m] = (tot, full)
        if m == "1":
            bx.scatter(sig, tot, s=34, facecolor="white", edgecolor=colour, lw=1.1, zorder=3,
                       label=f"{label}, certified")
        else:
            bx.scatter(sig, tot, s=9, color=colour, zorder=4, label=f"{label}, certified")
    CC.require(totals["1"] == totals["2w"], "the two meshes' totals differ")
    smooth_at = [sum(v < t for v in values) for t in CC.THRESHOLDS]
    CC.require(totals["1"][0] == smooth_at, "certified totals equal the smooth staircase at every threshold")
    bx.set_xlim(-4.0, 20.5)
    bx.set_ylim(-0.6, 15.5)
    bx.set_xticks([-3, 0, 5, 10, 15, 19.5], ["−3", "0", "5", "10", "15", "19.5"])
    bx.set_yticks([0, 2, 4, 6, 8, 10, 12, 14])
    bx.set_xlabel(r"threshold $\sigma$")
    bx.set_ylabel("reduced lines below $\\sigma$")
    bx.text(20.2, 0.4, f"below 19.5: {totals['1'][0][-1]} lines,\n{totals['1'][1][-1]} with multiplicity", ha="right",
            va="bottom", fontsize=7, color=MUTED)
    bx.legend(loc="upper left", handlelength=1.6)
    tag(bx, "(b)", x=-0.10)
    report.append(f"Fig 1b: thresholds {', '.join(map(str, CC.THRESHOLDS))}")
    report.append(f"  reduced counts, both meshes {totals['1'][0]}; with multiplicity {totals['1'][1]}")
    save(fig, "fig_blocks")


def fig_meshes(rec, reference, report):
    rows = lines_of(rec, reference)
    CC.require(len(rows) == 14, "14 low lines")
    fig = plt.figure(figsize=(W, 2.75))
    ax = fig.add_axes([0.0, 0.0, 0.66, 1.0])
    ax.grid(True, axis="y", which="major", color=RULE, lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    report.append("Fig 2a: distance of each certified enclosure from its smooth value (rounded outward to 1e-7); "
                  "sign of lattice - smooth; certified reduction factor min(level 1) / max(V2w), rounded down")
    factors = []
    for x, (block, k, s, enc) in enumerate(rows):
        pts = {}
        for m, label, colour in MESHES:
            lo, hi = enc[m]
            CC.require(not lo <= s <= hi, f"{block} {k}: smooth value inside the enclosure")
            near, far = CC.error_range(lo, hi, s)
            up = lo > s
            pts[m] = (near, far, up)
            mid = math.sqrt(float(near) * float(far))
            ax.plot([x, x], [float(near), float(far)], color=colour, lw=1.4, zorder=3)
            ax.scatter([x], [mid], marker="^" if up else "v", s=30, color=colour, zorder=4, lw=0)
        ax.plot([x, x], [math.sqrt(float(pts["1"][0] * pts["1"][1])), math.sqrt(float(pts["2w"][0] * pts["2w"][1]))],
                color=RULE, lw=0.9, zorder=2)
        factor = pts["1"][0] / pts["2w"][1]
        CC.require(factor > 1, f"{block} {k}: V2w not closer")
        factors.append(factor)
        r = lambda q, up: f"{math.ceil(float(q) * 1e7) / 1e7 if up else math.floor(float(q) * 1e7) / 1e7:.7f}"
        report.append(f"  {block:6s} line {k} smooth {str(s):>3s}:  level 1 [{r(pts['1'][0], 0)}, "
                      f"{r(pts['1'][1], 1)}] {'above' if pts['1'][2] else 'below'};  V2w [{r(pts['2w'][0], 0)}, "
                      f"{r(pts['2w'][1], 1)}] {'above' if pts['2w'][2] else 'below'};  factor >= "
                      f"{math.floor(float(factor) * 100) / 100:.2f}")
    report.append(f"  factor range over the 14 lines: {math.floor(float(min(factors)) * 100) / 100:.2f} to "
                  f"{math.floor(float(max(factors)) * 100) / 100:.2f}")
    mirror = 0.0
    for block, k, s, enc in rows:
        a, b = block.split("x")
        if a != b:
            other = [r for r in rows if r[0] == f"{b}x{a}" and r[1] == k][0][3]
            mirror = max(mirror, max(abs(float(enc[m][i] - other[m][i])) for m in enc for i in (0, 1)))
    report.append(f"  largest difference between mirror partners' enclosure endpoints: {mirror:.1e}")
    ax.set_yscale("log")
    ax.set_ylim(4e-4, 0.2)
    ax.set_xlim(-0.6, len(rows) - 0.4)
    ax.set_xticks(range(len(rows)), [name(r[0]) for r in rows], fontsize=6.6)
    ax.tick_params(axis="x", length=0, colors=INK)
    ax.set_ylabel(r"$|\lambda_h-\lambda|$, certified")
    previous = None
    for x, (block, k, s, enc) in enumerate(rows):
        if s != previous:
            span = [i for i, r in enumerate(rows) if r[2] == s]
            ax.text((span[0] + span[-1]) / 2, 0.205, f"{int(s)}".replace("-", "−"), ha="center", va="bottom",
                    fontsize=7.4, color=MUTED)
            if span[0] > 0:
                ax.axvline(span[0] - 0.5, color=RULE, lw=0.5, zorder=0)
            previous = s
    ax.text(-0.6, 0.29, r"smooth value $\lambda$", ha="left", va="bottom", fontsize=7.4, color=MUTED)
    handles = [Line2D([], [], color=ORANGE, marker="s", lw=0, markersize=5, label="level 1"),
               Line2D([], [], color=BLUE, marker="s", lw=0, markersize=5, label="V2w"),
               Line2D([], [], color=MUTED, marker="^", lw=0, markersize=5, label="lattice above smooth"),
               Line2D([], [], color=MUTED, marker="v", lw=0, markersize=5, label="lattice below smooth")]
    ax.legend(handles=handles, loc="lower left", ncol=4, handletextpad=0.3, columnspacing=1.0,
              bbox_to_anchor=(0.0, -0.005))
    tag(ax, "(a)", x=-0.07)

    bx = fig.add_axes([0.78, 0.0, 0.22, 1.0])
    minima = {}
    for block in sorted(CC.BLOCKS):
        y = [rec[m][block]["min_margin"] for m, _, _ in MESHES]
        bx.plot([0, 1], y, color=RULE, lw=0.6, zorder=1)
    for i, (m, label, colour) in enumerate(MESHES):
        ys = [rec[m][b]["min_margin"] for b in sorted(CC.BLOCKS)]
        bx.scatter([i] * len(ys), ys, s=8, color=colour, zorder=3, lw=0)
        low = min(ys)
        minima[m] = low
        bx.annotate(f"{math.floor(low):,}", (i, low), xytext=(0, -9), textcoords="offset points", ha="center",
                    va="top", fontsize=7, color=INK)
    drops = sum(rec["2w"][b]["min_margin"] < rec["1"][b]["min_margin"] for b in CC.BLOCKS)
    bx.axhline(1.0, color=INK, lw=0.8, ls=(0, (3, 2)))
    bx.text(0.5, 1.35, "a sign is certified\nonly above 1", ha="center", va="bottom", fontsize=6.8, color=MUTED)
    bx.set_yscale("log")
    bx.set_ylim(0.5, 3e7)
    bx.set_xlim(-0.45, 1.45)
    bx.set_xticks([0, 1], ["level 1", "V2w"])
    bx.tick_params(axis="x", length=0, colors=INK)
    bx.set_ylabel(r"smallest $\mathrm{min}_i\,|\mu_i|$ / radius, per block")
    bx.grid(True, axis="y", which="major", color=RULE, lw=0.5, zorder=0)
    bx.set_axisbelow(True)
    tag(bx, "(b)", x=-0.30)
    report.append(f"Fig 2b: smallest margin ratio per block; minimum over the 41 blocks: level 1 "
                  f"{minima['1']:.6f}, V2w {minima['2w']:.6f}; the ratio falls from level 1 to V2w in "
                  f"{drops} of 41 blocks")
    save(fig, "fig_meshes")


if __name__ == "__main__":
    rec = receipts()
    reference = {b: [v for v in vals] for b, vals in CC.reference().items()}
    report = []
    fig_blocks(rec, reference, report)
    fig_meshes(rec, reference, report)
    print("\n".join(report))
