"""Draw the thresholds and chords from the exact formulas in The price of climbing."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


out = Path(__file__).resolve().parents[1] / "docs/research/figures/curvature-cost-2026-12-28.png"
out.parent.mkdir(parents=True, exist_ok=True)
ink, teal, red = "#1b2a35", "#006957", "#a13f20"
plt.rcParams.update({
    "font.family": "DejaVu Serif", "font.size": 12, "mathtext.fontset": "dejavuserif",
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#98a0a6",
    "text.color": ink, "axes.labelcolor": ink, "xtick.color": ink, "ytick.color": ink,
})
fig, (left, right) = plt.subplots(1, 2, figsize=(12.6, 5.1), layout="constrained")
fig.get_layout_engine().set(w_pad=0.19, h_pad=0.15, wspace=0.04)
for ax in (left, right):
    ax.grid(axis="y", color="#e2e6e7", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=3, color="#98a0a6")
    ax.set_xlabel(r"Prescribed slope $\sigma$", labelpad=7)

left.set_title("When does the bend reach zero?", pad=16)
left.set_ylabel(r"Second variation $Q$", labelpad=6)
s = np.linspace(10.5, 13.65, 400)
zero = 12*np.sqrt(21/19)
left.set(xlim=(s[0], s[-1]), ylim=(-1.65, 1.55), xticks=[11, 12, 13])
left.axhline(0, color=ink, linewidth=1)
left.plot(s, -14/3 + 21*s**2/648, "--", color=red, lw=2.3, label="Direct tilt")
left.plot(s, -14/3 + 19*s**2/648, color=teal, lw=2.6, label="Least bend")
left.plot([12, 12], [0, -4/9], color=ink, linewidth=1.4)
left.scatter([12, 12, zero], [0, -4/9, 0], c=[red, teal, teal], zorder=4)
left.annotate(r"$-4/9$", (12, -4/9), (12.13, -0.68), color=teal)
left.annotate(r"$12\sqrt{21/19}$", (zero, 0), (12.83, -0.38), color=teal,
              arrowprops={"arrowstyle": "-", "color": teal})
left.legend(loc="upper left", frameon=False)

right.set_title("When does the circle disappear?", pad=16)
right.set_ylabel("Length", labelpad=6)
limit = 24*np.sqrt(2)
cross = 144/np.sqrt(34)
s = np.linspace(0, limit, 1000)
r = np.sqrt(np.maximum(0, 1 - (s/limit)**2))
right.set(xlim=(0, limit), ylim=(0, 1.13), xticks=[0, 10, 20, 30])
right.plot(s, r, color=teal, lw=2.6)
right.plot(s, s/36, "--", color=red, lw=2.3)
right.vlines(cross, 0, cross/36, colors=ink, linestyles=":", lw=1.4)
right.scatter([cross], [cross/36], color=ink, zorder=4)
right.text(1, 1.035, r"Available length $r$", color=teal)
right.text(1, 0.51, r"Preferred correction $\sigma/36$", color=red)
right.text(cross - 0.6, 0.09, r"$\sigma_c=144/\sqrt{34}$", ha="right")
fig.savefig(out, dpi=165, facecolor="white", metadata={"Software": "Matplotlib"})
plt.close(fig)


def floor_curve(s):
    return 43/2 - 7*s**2/3 + s**4/8


fig, (left, right) = plt.subplots(1, 2, figsize=(12.6, 4.6), layout="constrained")
fig.get_layout_engine().set(w_pad=0.19, h_pad=0.15, wspace=0.03)
h = np.sqrt(56/3)
for ax, marks in ((left, np.array([-2, -1, 0])), (right, np.array([-h, 0, h]))):
    points = floor_curve(marks)
    s = np.linspace(marks[0], marks[-1], 801)
    ax.set_xlabel(r"Position $s$")
    ax.set_ylabel("Energy")
    ax.set_xticks(marks)
    ax.plot(marks[::2], points[::2], "--", color=red, lw=2.3, label="Thread")
    ax.plot(s, floor_curve(s), color=teal, lw=2.6, label="Energy")
    ax.scatter(marks, points, color=ink, zorder=4, s=44)
    ax.margins(x=0.04, y=0.12)

left.set_title("The second step gains less", pad=12)
marks_left = np.array([-2, -1, 0])
left.fill(marks_left, floor_curve(marks_left), color=red, alpha=0.14)
left.plot(marks_left, floor_curve(marks_left), color=ink, lw=0.9)
left.vlines(-1, (floor_curve(-2) + floor_curve(0))/2, floor_curve(-1),
            colors=ink, linestyles=":", lw=1.4)
left.annotate(r"$35/24$", (-1, 18.55), (-0.68, 16.9),
              arrowprops={"arrowstyle": "-", "color": ink})
left.legend(loc="upper left", frameon=False)
right.set_title("The three marks line up", pad=12)
right.set_xticklabels([r"$-\sqrt{56/3}$", "0", r"$\sqrt{56/3}$"])
right.text(0, 16.0, r"$Q=-14/3$" + "\nat the middle mark", ha="center")
fig.savefig(out.with_name("curvature-chord-2026-12-28.png"), dpi=165,
            facecolor="white", metadata={"Software": "Matplotlib"})
