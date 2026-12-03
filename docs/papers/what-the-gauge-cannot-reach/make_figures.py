"""Figures for What the Gauge Cannot Reach. Every point is read from a saved receipt; nothing is typed by hand.
  Fig. 1  data/alpha_sweep.json (make_data.py; the Square 3 operators, illustration)
  Fig. 2  research/gauge-observer-20261202/square1.json
  Fig. 3  research/gauge-observer-20261202/xpos.json
  Fig. 4  research/gauge-observer-20261202/handoff.json
  Fig. 5  research/gauge-observer-20261202/modewise.json
Colour carries one meaning throughout: orange = protected (gauge-blind, Helike), blue = the slice (gauge-invariant),
purple = the gauge-fixed reading, grey = gauge-dominated, ink dashes = a theorem or a predicted line.
Run: python docs/papers/what-the-gauge-cannot-reach/make_figures.py  ->  figures/fig_*.pdf (and .png previews)"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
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
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.minor.width": 0.4,
                     "ytick.minor.width": 0.4, "legend.frameon": False, "legend.fontsize": 7.5,
                     "lines.solid_capstyle": "round"})


def load(name):
    return json.loads((REC / name).read_text())


def grid(ax, axis="y"):
    ax.grid(True, axis=axis, color=RULE, lw=0.5, zorder=0)
    ax.set_axisbelow(True)


def tag(ax, s):
    ax.text(-0.02, 1.04, s, transform=ax.transAxes, ha="right", va="bottom", fontsize=9, color=INK, style="italic")


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------ Fig. 1
def fig1():
    d = json.loads((HERE / "data" / "alpha_sweep.json").read_text())
    sl = np.array(d["slice"]); sb = np.array(d["slice_blind"])
    ytop = 0.20
    fig, ax = plt.subplots(figsize=(W, 2.9))
    grid(ax)
    for row in d["rows"]:
        a = row["alpha"]
        for e, b, g in zip(row["eig"], row["blind"], row["gauge"]):
            if e > ytop:
                continue
            if b > 0.5:
                c, z, s = ORANGE, 4, 9
            elif g > 0.5:
                c, z, s = GREY, 2, 5
            else:
                c, z, s = PURPLE, 3, 5
            ax.scatter(a, e, s=s, color=c, lw=0, zorder=z)
    amax = d["rows"][-1]["alpha"]
    xt = amax * 2.2
    for e, b in zip(sl, sb):
        if e <= ytop:
            ax.plot([xt * 0.85, xt * 1.25], [e, e], color=ORANGE if b else BLUE, lw=1.2, zorder=5)
    al = np.logspace(-1.5, 0.5, 50)
    ax.plot(al, al * d["sigma_min"] ** 2, color=MUTED, lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.set_xscale("log")
    ax.set_xlim(d["rows"][0]["alpha"] * 0.8, xt * 1.6)
    ax.set_ylim(sl[0] - 0.02, ytop)
    ax.set_xlabel(r"penalty weight $\alpha$")
    ax.set_ylabel(r"eigenvalue of $A(\alpha)=H+\alpha GG^{*}$")
    ax.text(xt * 1.05, ytop - 0.004, "slice $S$", ha="center", va="top", fontsize=7.5, color=INK)
    ax.text(3.0, sl[0] + 0.012, "protected: the same at every $\\alpha$", fontsize=7.5, color=INK)
    ax.text(3.0, 0.098, "reachable modes rise toward\ntheir slice values, as $c/\\alpha$", fontsize=7.5, color=INK)
    ax.annotate("gauge directions enter\nnear $\\alpha\\sigma_{\\min}^2$", xy=(0.205, 0.17), xytext=(0.42, 0.172),
                fontsize=7.5, color=INK, va="center", arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="", ms=4, color=ORANGE, label="gauge-blind"),
         Line2D([], [], marker="o", ls="", ms=3, color=PURPLE, label="reachable, mostly horizontal"),
         Line2D([], [], marker="o", ls="", ms=3, color=GREY, label="mostly gauge"),
         Line2D([], [], color=BLUE, lw=1.2, label="slice value (reachable)")]
    ax.legend(handles=h, loc="lower center", ncol=4, bbox_to_anchor=(0.47, 1.02), columnspacing=1.4, handletextpad=0.4)
    save(fig, "fig_alpha_sweep")


# ------------------------------------------------------------------------------------------------ Fig. 2
def fig2():
    d = load("square1.json")
    fig, axs = plt.subplots(1, 4, figsize=(W, 2.35), gridspec_kw=dict(width_ratios=[1, 1, 1, 1.05], wspace=0.55))
    names = {"0.5": r"$y=0.5$", "1.5": r"$y=1.5$", "sqrt_t": r"$y=\sqrt{t}$"}
    for ax, h in zip(axs[:3], ("0.5", "1.5", "sqrt_t")):
        rows = sorted([r for r in d["rows"] if r["height"] == h], key=lambda r: r["t"])
        t = np.array([r["t"] for r in rows])
        sl = np.array([r["slice_band"][0] for r in rows]); a1 = np.array([r["A1_band"][0] for r in rows])
        grid(ax)
        ax.fill_between(t, sl[:, 0], sl[:, 1], color=BLUE, alpha=0.18, lw=0, zorder=1)
        ax.plot(t, sl[:, 0], color=BLUE, lw=1.2, zorder=3); ax.plot(t, sl[:, 1], color=BLUE, lw=1.2, zorder=3)
        ax.plot(t, a1[:, 0], color=PURPLE, lw=1.0, ls=(0, (4, 1.5)), zorder=4)
        ax.plot(t, a1[:, 1], color=PURPLE, lw=1.0, ls=(0, (4, 1.5)), zorder=4)
        ax.set_title(names[h], color=INK)
        ax.set_xlabel("stretch $t$")
        ax.set_xticks([2, 4, 8, 12])
        ax.set_ylim(-8.6, 0.6)
    axs[0].set_ylabel("field $x$ along the long circle")
    axs[0].text(7.0, -3.3, "slice band", color=INK, fontsize=7.5, ha="center")
    axs[0].annotate("reading at $\\alpha=1$", xy=(3.0, -5.62), xytext=(4.6, -7.9), fontsize=7.5, color=INK,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
    tag(axs[0], "a")
    b = d["Berger"]; ax = axs[3]; grid(ax)
    inv = np.array([1 / float(k) for k in b["t_alpha"]]); tv = np.array(list(b["t_alpha"].values()))
    xx = np.linspace(0, 1.05, 50)
    ax.plot(xx, b["t_slice"] + b["rate_predicted"] * xx, color=INK, lw=0.8, ls=(0, (3, 2)), zorder=2)
    ax.scatter(inv, tv, s=16, color=PURPLE, zorder=4, lw=0)
    ax.scatter([0], [b["t_slice"]], s=22, color=BLUE, zorder=5, lw=0)
    ax.set_xlabel(r"$1/\alpha$")
    ax.set_ylabel("onset on the Berger path, $t$")
    ax.text(0.05, b["t_slice"] - 0.0012, "$t_*$ (slice)", fontsize=7.5, va="top", color=INK)
    ax.text(0.98, tv[0] + 0.0006, "$t_A$", fontsize=7.5, ha="right", va="bottom", color=INK)
    ax.text(0.40, b["t_slice"] + 0.0035, "dashes: slope from\nthe Schur rate", fontsize=7, color=INK)
    tag(ax, "b")
    save(fig, "fig_helike_band")


# ------------------------------------------------------------------------------------------------ Fig. 3
def fig3():
    d = load("xpos.json")
    groups = []
    for p in d["points"]:
        k = (p["t"], round(p["y"], 6))
        if k not in groups:
            groups.append(k)
    lab = {3.0: "3", 2.7: "2.7", 8.0: "8", 12.0: "12"}
    fig, axs = plt.subplots(1, len(groups), figsize=(W, 2.3), sharey=True, gridspec_kw=dict(wspace=0.12))
    top = d["jmax"]
    for ax, (t, y) in zip(axs, groups):
        pts = sorted([p for p in d["points"] if p["t"] == t and abs(p["y"] - y) < 1e-6], key=lambda p: p["x"])
        grid(ax)
        for p in pts:
            jA, jS = p["j_A"], p["j_S"]
            ys = top + 4 if jS is None else jS
            ax.plot([p["x"], p["x"]], [jA, ys], color=RULE, lw=2.2, zorder=1, solid_capstyle="butt")
            ax.scatter(p["x"], jA, s=34, facecolor="none", edgecolor=PURPLE, lw=1.0, zorder=4)
            if jS is None:
                ax.scatter(p["x"], top + 4, s=22, marker="^", color=BLUE, zorder=3, lw=0)
            else:
                ax.scatter(p["x"], jS, s=14, color=BLUE, zorder=3, lw=0)
        ax.set_xscale("log")
        ax.set_xticks([0.05, 0.2, 1]); ax.set_xticklabels(["0.05", "0.2", "1"])
        ax.minorticks_off()
        ys = r"\sqrt{%s}" % lab[t] if abs(y - math.sqrt(t)) < 1e-6 else ("%g" % y)
        ax.set_title(r"$t=%s,\ y=%s$" % (lab[t], ys), color=INK, fontsize=7.5)
        ax.set_xlabel("$x$")
        ax.axhline(top, color=MUTED, lw=0.5, ls=(0, (2, 2)))
    axs[0].set_ylabel("first sector $j$ that undercuts the twist")
    axs[0].set_ylim(-4, top + 9)
    axs[0].text(0.06, top + 1.2, "computed to $j=%d$" % top, fontsize=6.5, color=MUTED)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="", ms=5.5, mfc="none", mec=PURPLE, mew=1.0, label=r"gauge-fixed reading $H+GG^*$"),
         Line2D([], [], marker="o", ls="", ms=4, color=BLUE, label="slice (gauge-invariant)"),
         Line2D([], [], marker="^", ls="", ms=4.5, color=BLUE, label="slice: no undercut to $j=%d$" % top)]
    fig.legend(handles=h, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.97))
    save(fig, "fig_positive_x")


# ------------------------------------------------------------------------------------------------ Fig. 4
def fig4():
    d = load("handoff.json")
    g = d["grid"]
    s = np.array([r["s"] for r in g]); lb = np.array([r["lam_B"] for r in g]); lr = np.array([r["lam_R"] for r in g])
    fig, axs = plt.subplots(1, 2, figsize=(W, 2.5), gridspec_kw=dict(width_ratios=[1.75, 1], wspace=0.32))
    ax = axs[0]; grid(ax)
    ho = sorted(h["s_h"] for h in d["handoffs"])
    for a, b in ((ho[0], ho[1]), (ho[2], ho[3])):
        ax.axvspan(a, b, color=BLUE, alpha=0.12, lw=0, zorder=0)
    ax.plot(s, lr, color=BLUE, lw=1.2, zorder=3, label="lowest non-blind slice mode")
    ax.plot(s, lb, color=ORANGE, lw=1.4, zorder=4, label="lowest gauge-blind mode")
    ax.set_xlim(0, 10)
    ax.set_xlabel(r"background $U_{g\to gh}=h^{s}$")
    ax.set_ylabel("slice eigenvalue")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.20), ncol=1)
    ax.text((ho[0] + ho[1]) / 2, 0.35, "non-blind\nfloor", ha="center", fontsize=7, color=INK)
    ax.text((ho[2] + ho[3]) / 2, 0.35, "non-blind\nfloor", ha="center", fontsize=7, color=INK)
    ax.text(5.5, -0.75, r"mirror $s\mapsto 11-s$", ha="center", fontsize=7, color=MUTED)
    tag(ax, "a")
    ax = axs[1]; grid(ax)
    xx = np.linspace(0, 1.0, 50)
    for h, nm in ((d["handoffs"][0], "left edge"), (d["handoffs"][1], "right edge")):
        al = sorted(int(k) for k, v in h["edges"].items() if v)
        inv = np.array([1 / a for a in al]); sh = np.array([h["edges"][str(a)]["shift"] for a in al])
        ax.plot(xx, h["predicted_shift_coeff"] * xx * 1e3, color=INK, lw=0.8, ls=(0, (3, 2)), zorder=2)
        ax.scatter(inv, sh * 1e3, s=16, color=PURPLE, zorder=4, lw=0)
        ax.text(1.06, h["predicted_shift_coeff"] * 1e3, nm, fontsize=7, va="center", color=INK)
    ax.axhline(0, color=MUTED, lw=0.6)
    ax.set_xlim(0, 1.42)
    ax.set_xticks([0, 0.5, 1])
    ax.set_xlabel(r"$1/\alpha$")
    ax.set_ylabel(r"edge shift $s(\alpha)-s_h$  ($\times10^{-3}$)")
    ax.text(0.42, 0.85, "points: measured\ndashes: $-c/(\\alpha\\Delta_S')$", fontsize=7, color=INK, va="top")
    tag(ax, "b")
    save(fig, "fig_handoff")


# ------------------------------------------------------------------------------------------------ Fig. 5
def fig5():
    d = load("modewise.json")
    fig, axs = plt.subplots(1, 3, figsize=(W, 2.45), gridspec_kw=dict(width_ratios=[1.25, 1.1, 0.9], wspace=0.48))
    ax = axs[0]; grid(ax)
    for k, th in enumerate(d["thermal"]):
        vals = [abs(m["c"]) / th["slice_scale"] for m in th["modes"]]
        col = INK if th["label"].startswith("T4") else GREEN
        xs = k + np.linspace(-0.18, 0.18, len(vals))
        ax.scatter(xs, vals, s=7, color=col, lw=0, zorder=3)
    ax.axhline(1e-8, color=MUTED, lw=0.6, ls=(0, (3, 2)))
    ax.text(7.4, 2.2e-8, "registered threshold", fontsize=6.5, color=MUTED, ha="right", va="bottom")
    ax.set_yscale("log"); ax.set_ylim(3e-10, 3)
    ax.set_xticks(range(8))
    ax.set_xticklabels(["2.2", "2.2", "2.5", "2.5", "2", "2", "4", "4"], fontsize=7)
    ax.set_xlabel(r"heatbath background, by $\beta$")
    ax.set_ylabel(r"$|c|$ / slice scale, each low mode")
    ax.text(1.5, 1.5e-4, "cubic $L=4$", ha="center", fontsize=7, color=INK)
    ax.text(5.5, 1.5e-4, "buckyball", ha="center", fontsize=7, color=INK)
    ax.axvline(3.5, color=RULE, lw=0.6)
    tag(ax, "a")
    fl = [x for x in d["flow"]["samples"] if x["floor"]]
    gn = np.array([x["grad_norm"] for x in fl]); cf = np.array([abs(x["floor"]["c"]) for x in fl])
    shv = np.array([abs(x["floor"]["share_alpha1"]) for x in fl]); sm = np.array([x["sigma_min"] for x in fl])
    ax = axs[1]; grid(ax, "both")
    gg = np.logspace(-2.4, 2.1, 20)
    ax.plot(gg, cf[-1] * (gg / gn[-1]) ** 2, color=INK, lw=0.7, ls=(0, (3, 2)), zorder=1, label="slope 2")
    ax.plot(gn, cf, color=BLUE, lw=1.2, marker="o", ms=3.5, zorder=3, label=r"slice mode's $|c|$")
    ax.plot(gn, shv, color=PURPLE, lw=1.2, marker="o", ms=3.5, zorder=3, label=r"matched shift, $\alpha=1$")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel(r"residual gradient $\|\nabla\mathcal{W}\|$")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.12), handlelength=1.6)
    ax.invert_xaxis()
    tag(ax, "b")
    ax = axs[2]; grid(ax, "both")
    ax.plot(gg, sm[-1] * (gg / gn[-1]), color=INK, lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.plot(gn, sm, color=GREY, lw=1.2, marker="o", ms=3.5, zorder=3)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel(r"$\|\nabla\mathcal{W}\|$")
    ax.set_ylabel(r"$\sigma_{\min,+}(G)$")
    ax.text(0.03, 0.006, "slope 1", fontsize=7, color=INK, rotation=28)
    ax.invert_xaxis()
    tag(ax, "c")
    save(fig, "fig_modewise")


if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5):
        f()
        print("ok", f.__name__)
