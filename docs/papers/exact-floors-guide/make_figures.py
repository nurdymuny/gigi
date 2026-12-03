"""Figures for the guide. Nothing new is computed: each panel is a closed form from the companion papers or a
saved receipt.
  Fig. 1  a map of the programme (schematic)
  Fig. 2  the floor law (closed form, Floor Theorem eq. for lambda_t(j)); t_*, t_A from square1.json;
          Poincare sectors from the Molien series of the binary icosahedral group
  Fig. 3  research/gauge-observer-20261202/square1.json (slice and alpha=1 bands, sectors j<=12) and the closed-form
          bounds of By Enough (r_lo, x<=0) and the Berger path
  Fig. 4  ../what-the-gauge-cannot-reach/data/alpha_sweep.json and square1.json (Berger onset against 1/alpha)
  Fig. 5  the six normal-mode frequencies of Six Shapes, Theorem T3 (closed form)
Colour: orange = the twist / protected, blue = the slice, purple = a gauge-fixed reading, grey = other modes,
ink dashes = a closed form or prediction.
Run from the repository root: python docs/papers/exact-floors-guide/make_figures.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REC = ROOT / "research" / "gauge-observer-20261202"
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)

INK, MUTED, RULE = "#20272d", "#616c74", "#d8dfe3"
ORANGE, BLUE, PURPLE, GREEN, GREY = "#EB6834", "#2A78D6", "#6250D6", "#1BAF7A", "#9aa3aa"
W = 6.3
plt.rcParams.update({"font.family": "serif", "font.serif": ["Palatino", "DejaVu Serif"], "font.size": 8.5,
                     "text.color": INK, "mathtext.fontset": "stix", "pdf.fonttype": 42, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": 8.5,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "legend.frameon": False,
                     "legend.fontsize": 7.5, "lines.solid_capstyle": "round"})


def grid(ax, axis="y"):
    ax.grid(True, axis=axis, color=RULE, lw=0.5, zorder=0)
    ax.set_axisbelow(True)


def tag(ax, s):
    ax.text(-0.02, 1.04, s, transform=ax.transAxes, ha="right", va="bottom", fontsize=9, color=INK, style="italic")


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


SQ1 = json.loads((REC / "square1.json").read_text())
T_STAR = SQ1["Berger"]["t_slice"]
T_A = SQ1["Berger"]["t_alpha"]["1"]


# ------------------------------------------------------------------------------------------------ Fig. 1
def fig1():
    fig, ax = plt.subplots(figsize=(W, 2.75))
    ax.set_xlim(0, 10); ax.set_ylim(0.75, 4.95); ax.axis("off")

    def box(x, y, w, h, title, body, edge):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc="white",
                                    ec=edge, lw=1.1, zorder=2))
        ax.text(x + 0.12, y + h - 0.14, title, ha="left", va="top", fontsize=7.2, weight="bold", color=INK, zorder=3)
        ax.text(x + 0.12, y + h - 0.47, body, ha="left", va="top", fontsize=6.7, color=INK, linespacing=1.3,
                zorder=3)

    def arrow(p, q, label, off=(0, 0.1), rad=0.0):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=8, lw=0.8, color=MUTED,
                                     connectionstyle=f"arc3,rad={rad}", zorder=1))
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], label, ha="center", va="bottom",
                fontsize=6.5, color=MUTED, style="italic")

    box(0.0, 2.45, 3.15, 2.45, "The Floor Theorem",
        "the Berger field, $x=(2-t)/\\sqrt{t}$\n\nTheorem A: the twist is the floor\nof every sector, "
        "$t\\in[2.75,10]$\n\nexact low spectrum on the\nPoincaré quotient", ORANGE)
    box(3.425, 2.45, 3.15, 2.45, "By Enough, But Not Too Much",
        "every fibre-symmetric field $(x,y,t)$\n\nthe twist's closed form; the ladder\n\nthe window: bounded on both\n"
        "sides, inside $x\\leq0$; edges by\npolynomials (Lean)", ORANGE)
    box(6.85, 2.45, 3.15, 2.45, "What the Gauge Cannot Reach",
        "any $H+\\alpha GG^*$\n\nselection rule: blind types fixed\nrate $c/\\alpha$; edge law\n\n"
        "exact coupling to $\\nabla\\mathcal{W}$;\nthe 600-cell", BLUE)
    box(0.0, 0.8, 3.15, 0.95, "Reading the Curve",
        "a discrete Yang–Mills scheme\non the Poincaré sphere", GREY)
    box(3.425, 0.8, 3.15, 0.95, "The Six Shapes",
        "reduced quantum model, constant\nmodes; Chern–Simons superpotential", PURPLE)
    box(6.85, 0.8, 3.15, 0.95, "Helike as a Probe",
        "a numerical probe in a published\nquantum matrix model (working)", PURPLE)
    arrow((3.15, 3.85), (3.425, 3.85), "", )
    arrow((6.575, 3.85), (6.85, 3.85), "")
    arrow((1.5, 2.45), (1.5, 1.75), "")
    ax.text(1.6, 2.1, "lattice check", fontsize=6.5, color=MUTED, style="italic", va="center")
    arrow((5.0, 2.45), (5.0, 1.75), "")
    ax.text(5.1, 2.1, "quantize constant modes", fontsize=6.5, color=MUTED, style="italic", va="center")
    arrow((8.5, 2.45), (8.5, 1.75), "")
    ax.text(8.6, 2.1, "probe", fontsize=6.5, color=MUTED, style="italic", va="center")
    save(fig, "fig_map")


# ------------------------------------------------------------------------------------------------ Fig. 2
def floor_law(t, j):
    return (j * (j + 2) - 2 * (t - 3) * j - 2 * (t - 2) * (t + 4)) / t


def poincare_sectors(jmax):
    """Sectors j with binary-icosahedral invariants: the Molien series (1+q^30)/((1-q^12)(1-q^20))."""
    c = np.zeros(jmax + 1, dtype=int)
    for a in range(0, jmax + 1, 12):
        for b in range(0, jmax + 1 - a, 20):
            for e in (0, 30):
                if a + b + e <= jmax:
                    c[a + b + e] += 1
    return [j for j in range(jmax + 1) if c[j] > 0]


def fig2():
    fig, axs = plt.subplots(1, 2, figsize=(W, 2.55), gridspec_kw=dict(width_ratios=[1.35, 1], wspace=0.32))
    ax = axs[0]; grid(ax)
    t = np.linspace(2.0, 10.5, 400)
    ax.axvspan(2.75, 10, color=ORANGE, alpha=0.08, lw=0, zorder=0)
    js = range(0, 13)
    vals = np.array([floor_law(t, j) for j in js])
    for j, v in zip(js, vals):
        ax.plot(t, v, color=GREY, lw=0.6, zorder=2)
    ax.plot(t, vals.min(axis=0), color=ORANGE, lw=1.6, zorder=3)
    ax.set_xlim(2.0, 10.5); ax.set_ylim(-30, 25)
    ax.set_xlabel("stretch $t$")
    ax.set_ylabel(r"twist eigenvalue $\lambda_t(j)$")
    ax.text(6.4, 21.5, "Theorem A: each curve is its\nsector's floor on $2.75\\leq t\\leq10$", fontsize=7,
            ha="center", va="top", color=INK)
    ax.text(3.0, -27.5, "lowest over $j\\leq12$", fontsize=7, color=INK)
    tag(ax, "a")

    ax = axs[1]; grid(ax)
    jmax = 36
    ps = poincare_sectors(jmax)
    jj = np.arange(jmax + 1)
    lam = floor_law(3.0, jj)
    ax.scatter(jj, lam, s=7, color=GREY, lw=0, zorder=2)
    ax.scatter(ps, floor_law(3.0, np.array(ps)), s=22, color=ORANGE, lw=0, zorder=3)
    l0, l12 = floor_law(3.0, 0), floor_law(3.0, 12)
    ax.plot([0, 12], [l0, l0], color=INK, lw=0.6, ls=(0, (2, 2)), zorder=1)
    ax.annotate("", xy=(12, l12 - 4), xytext=(12, l0), arrowprops=dict(arrowstyle="<->", color=INK, lw=0.7))
    ax.text(13.5, 18, f"floor gap ${l12 - l0:.0f}$", fontsize=7, va="center", color=INK)
    ax.set_xlabel("sector $j$ (spin $j/2$) at $t=3$")
    ax.set_ylabel(r"$\lambda_3(j)=(j(j+2)-14)/3$")
    ax.text(0, 420, "orange: the sectors that\nsurvive on the\nPoincaré quotient", fontsize=7, color=INK,
            va="top")
    tag(ax, "b")
    save(fig, "fig_floor_law")


# ------------------------------------------------------------------------------------------------ Fig. 3
def fig3():
    fig, axs = plt.subplots(1, 2, figsize=(W, 2.7), sharey=True, gridspec_kw=dict(wspace=0.1))
    for ax, h, ttl in zip(axs, ("1.5", "sqrt_t"), (r"$y=1.5$", r"$y=\sqrt{t}$")):
        rows = sorted([r for r in SQ1["rows"] if r["height"] == h], key=lambda r: r["t"])
        t = np.array([r["t"] for r in rows])
        sl = np.array([r["slice_band"][0] for r in rows]); a1 = np.array([r["A1_band"][0] for r in rows])
        grid(ax)
        tt = np.linspace(t.min(), t.max(), 200)
        y = 1.5 if h == "1.5" else np.sqrt(tt)
        rlo = -(np.sqrt(tt) + 2 / np.sqrt(tt)) - np.sqrt(5 * tt + 3 * y ** 2 + 4)
        ax.fill_between(tt, -12, rlo, color=RULE, alpha=0.7, lw=0, zorder=1)
        ax.fill_between(tt, 0, 3, color=RULE, alpha=0.7, lw=0, zorder=1)
        ax.plot(tt, rlo, color=INK, lw=0.7, ls=(0, (3, 2)), zorder=2)
        ax.axhline(0, color=INK, lw=0.7, ls=(0, (3, 2)), zorder=2)
        ax.fill_between(t, sl[:, 0], sl[:, 1], color=BLUE, alpha=0.2, lw=0, zorder=2)
        ax.plot(t, sl[:, 0], color=BLUE, lw=1.2, zorder=3); ax.plot(t, sl[:, 1], color=BLUE, lw=1.2, zorder=3)
        ax.plot(t, a1[:, 0], color=PURPLE, lw=1.0, ls=(0, (4, 1.5)), zorder=4)
        ax.plot(t, a1[:, 1], color=PURPLE, lw=1.0, ls=(0, (4, 1.5)), zorder=4)
        ax.set_title(ttl, color=INK)
        ax.set_xlabel("stretch $t$")
        ax.set_xlim(t.min(), t.max()); ax.set_ylim(-11, 1.6)
        if h == "1.5":
            ax.add_patch(plt.Rectangle((3, -3), 7, 1.5, fc="none", ec=ORANGE, lw=1.1, zorder=5))
            ax.text(6.5, -3.25, "certified box $D$", fontsize=7, ha="center", va="top", color=INK, zorder=6)
            ax.text(7.5, 0.35, "proved: not every sector ($x>0$)", fontsize=6.8, ha="center", color=INK)
            ax.text(11.9, -9.4, "proved: sector 0\nundercuts", fontsize=6.8, ha="right", va="top", color=INK)
        else:
            bp = (2 - tt) / np.sqrt(tt)
            ax.plot(tt, bp, color=ORANGE, lw=1.4, zorder=6)
            ax.text(9.0, (2 - 9.0) / np.sqrt(9.0) - 0.35, "Berger field", fontsize=7, color=INK, ha="center",
                    va="top", zorder=7)
            ax.scatter([T_STAR], [(2 - T_STAR) / np.sqrt(T_STAR)], s=18, color=INK, zorder=7, lw=0)
            ax.annotate("enters at $t_*$", xy=(T_STAR, (2 - T_STAR) / np.sqrt(T_STAR)), xytext=(3.4, 0.6),
                        fontsize=7, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6), zorder=7)
    axs[0].set_ylabel("fibre field $x$")
    axs[0].text(7.0, -4.75, "slice band (blue)", fontsize=7, color=INK, ha="center")
    axs[1].text(10.0, -5.3, "dashes: $\\alpha=1$", fontsize=7, color=INK, ha="center")
    tag(axs[0], "a"); tag(axs[1], "b")
    save(fig, "fig_window")


# ------------------------------------------------------------------------------------------------ Fig. 4
def fig4():
    d = json.loads((ROOT / "docs" / "papers" / "what-the-gauge-cannot-reach" / "data" / "alpha_sweep.json")
                   .read_text())
    fig, axs = plt.subplots(1, 2, figsize=(W, 2.6), gridspec_kw=dict(width_ratios=[1.5, 1], wspace=0.35))
    ax = axs[0]; grid(ax)
    ytop = 0.20
    for row in d["rows"]:
        a = row["alpha"]
        for e, b, g in zip(row["eig"], row["blind"], row["gauge"]):
            if e > ytop:
                continue
            c, z, s = (ORANGE, 4, 9) if b > 0.5 else ((GREY, 2, 5) if g > 0.5 else (PURPLE, 3, 5))
            ax.scatter(a, e, s=s, color=c, lw=0, zorder=z)
    amax = d["rows"][-1]["alpha"]; xt = amax * 2.4
    for e, b in zip(d["slice"], d["slice_blind"]):
        if e <= ytop:
            ax.plot([xt * 0.85, xt * 1.25], [e, e], color=ORANGE if b else BLUE, lw=1.2, zorder=5)
    ax.text(xt * 1.03, ytop - 0.004, "slice", ha="center", va="top", fontsize=7, color=INK)
    ax.set_xscale("log"); ax.set_ylim(top=ytop)
    ax.set_xlabel(r"gauge-fixing weight $\alpha=1/\xi$")
    ax.set_ylabel("eigenvalue")
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], marker="o", ls="", ms=4, color=ORANGE, label="gauge-blind"),
          Line2D([], [], marker="o", ls="", ms=3.5, color=PURPLE, label="reachable"),
          Line2D([], [], marker="o", ls="", ms=3.5, color=GREY, label="gauge")]
    ax.legend(handles=hs, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 1.0), columnspacing=1.2,
              handletextpad=0.3)
    tag(ax, "a")
    b = SQ1["Berger"]; ax = axs[1]; grid(ax)
    inv = np.array([1 / float(k) for k in b["t_alpha"]]); tv = np.array(list(b["t_alpha"].values()))
    xx = np.linspace(0, 1.0, 50)
    ax.plot(xx, b["t_slice"] + b["rate_predicted"] * xx, color=INK, lw=0.8, ls=(0, (3, 2)), zorder=2)
    ax.scatter(inv, tv, s=16, color=PURPLE, zorder=4, lw=0)
    ax.scatter([0], [b["t_slice"]], s=22, color=BLUE, zorder=5, lw=0)
    ax.set_xlabel(r"$1/\alpha$")
    ax.set_ylabel("Berger-path onset $t$")
    ax.text(0.05, b["t_slice"] - 0.0012, "$t_*$, slice", fontsize=7, va="top", color=INK)
    ax.text(0.97, tv[0] + 0.0007, "$t_A$, $\\alpha=1$", fontsize=7, ha="right", va="bottom", color=INK)
    ax.text(0.36, b["t_slice"] + 0.0012, "dashes: slope\nfrom the slice", fontsize=7, color=INK)
    ax.set_ylim(b["t_slice"] - 0.005, tv[0] + 0.006)
    tag(ax, "b")
    save(fig, "fig_gauge")


# ------------------------------------------------------------------------------------------------ Fig. 5
def fig5():
    t = np.logspace(np.log10(0.2), np.log10(12), 300)
    modes = [(0.5 * (np.sqrt(t + 8) - np.sqrt(t)), BLUE, 1.6, "breathing (competitor), charge 0"),
             (2 / np.sqrt(t), ORANGE, 1.6, "twist (Helike), charge $\\pm2$, twice"),
             (np.sqrt(t) + 1 / np.sqrt(t), GREY, 1.0, "charge $\\pm1$, twice"),
             (0.5 * (np.sqrt(t + 8) + np.sqrt(t)), GREY, 1.01, "partner, charge 0")]
    fig, ax = plt.subplots(figsize=(W * 0.62, 2.5))
    grid(ax)
    for w, c, lw, lab in modes:
        ax.plot(t, w, color=c, lw=min(lw, 1.6), label=lab, zorder=3, ls=(0, (4, 1.5)) if lw == 1.01 else "-")
    for tv, s in ((1, "round"), (3, "$t=3$")):
        ax.axvline(tv, color=RULE, lw=0.8, zorder=1)
        ax.text(tv * 1.04, 3.75, s, fontsize=7, color=MUTED, va="top")
    ax.set_xscale("log"); ax.set_ylim(0, 3.8)
    ax.set_xticks([0.2, 0.5, 1, 2, 5, 10]); ax.set_xticklabels(["0.2", "0.5", "1", "2", "5", "10"])
    ax.set_xlabel("stretch $t$"); ax.set_ylabel("normal-mode frequency")
    ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), handlelength=1.6)
    save(fig, "fig_six_modes")


if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4(); fig5()
    print("ok")
