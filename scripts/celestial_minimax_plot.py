"""Draw the minimax receipts: worst-case packets, best windows and tail use (fine grid, n = 0).
Reads research/celestial-minimax-20261228/*.csv; no new solve. Run: python -I -B scripts/celestial_minimax_plot.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
D = ROOT/"research"/"celestial-minimax-20261228"
INK, MUTED, RULE = "#1F2328", "#5A5F66", "#C9CDD2"
HUE = {0.5: "#2A78D6", 1.0: "#1BAF7A", 2.0: "#EB6834", 3.0: "#6250D6"}  # fixed order: p ascending
RSTAR = {0.5: 14.9684, 1.0: 7.73594, 2.0: 4.55127, 3.0: 3.57098}


def load(kind, p):
    return np.loadtxt(D/f"{kind}_n0_p{p:g}_m24.csv", delimiter=",", skiprows=1)


def k2(r):
    return 2*r/(np.pi**2*(r - 1)**2)*((r + 1)**2*np.log(r + 1) - (r - 1)**2*np.log(r - 1) - 2*r*np.log(4*r))


plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": RULE,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.titlecolor": INK, "axes.titlesize": 10, "axes.titleweight": "bold"})
fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.5), dpi=200, facecolor="white")
for ax in axes:
    ax.set_facecolor("white")
    ax.grid(True, color=RULE, lw=0.5, alpha=0.7)
    ax.set_xscale("log")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)

ax = axes[0]
for p, col in HUE.items():
    u, c = load("packet", p).T
    keep = (u > 0) & (c > 1e-7*c.max())
    ax.plot(u[keep], c[keep], color=col, lw=2, label=f"p = {p:g}")
    i = np.argmax(u[keep])
    ax.annotate(f"p = {p:g}", (u[keep][i], c[keep][i]), xytext=(4, 2 + 9*list(HUE).index(p)),
                textcoords="offset points", color=INK, fontsize=8)
ax.set_xlim(1e-2, 40)
ax.set_xlabel("time u (M = ε = 1)")
ax.set_ylabel("shear channel c(u)")
ax.set_title("Worst-case packet: compact, not a slow tail", loc="left")

ax = axes[1]
for p, col in HUE.items():
    u, W = load("window", p).T
    ax.plot(u[u > 0], W[u > 0], color=col, lw=2, label=f"p = {p:g}")
r = RSTAR[1.0]
U = (1.0*(r/(r - 1))/np.sqrt(k2(r)))**(1/2)
x = np.geomspace(1e-2, 1e3, 4000)
ax.plot(x, np.where(x <= U, 1, np.where(x <= r*U, -1/(r - 1), 0)), color=MUTED, lw=1.2, ls="--",
        label="best two-box, p = 1")
ax.axhline(0, color=MUTED, lw=0.6)
ax.set_xlim(1e-2, 1e3)
ax.set_ylim(-0.42, 1.08)
ax.set_xlabel("time u")
ax.set_ylabel("window weight W(u)")
ax.set_title("Best window found: a compensated plateau", loc="left")
ax.legend(frameon=False, fontsize=7.5, loc="lower left", labelcolor=INK)

ax = axes[2]
for p, col in HUE.items():
    U_, ratio = load("tail", p).T
    ax.plot(U_, ratio, color=col, lw=2, label=f"p = {p:g}")
ax.axhline(1, color=MUTED, lw=0.8, ls=":")
ax.text(0.012, 1.03, "tail bound active", color=MUTED, fontsize=7.5)
ax.set_xlim(1e-2, 1e2)
ax.set_ylim(0, 1.12)
ax.set_xlabel("radius U")
ax.set_ylabel("tail used, τ(U) U^p")
ax.set_title("Where the tail bound binds", loc="left")
ax.legend(frameon=False, fontsize=7.5, loc="upper right", labelcolor=INK)

fig.tight_layout()
fig.savefig(D/"minimax.png", facecolor="white")
print("wrote", D/"minimax.png")
