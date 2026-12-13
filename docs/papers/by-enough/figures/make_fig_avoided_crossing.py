"""Schematic for 'When the Symmetry Yields': the sector-4 tie at e = 0 and the avoided crossing at e != 0.

Leading-order model in natural units: energies relative to the odd twist level, in units of |kappa| e^2; the rival's
diabatic detuning d runs linearly through the crossing. Even levels d/2 -/+ sqrt((d/2)^2 + 1), odd level 0. The gap at
the closest approach is exactly 2 (that is, 2|kappa| e^2). Schematic only: no axis values are claimed.
Writes fig_avoided_crossing.pdf (and a PNG preview)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

EVEN, ODD, RIVAL, INK, MUTED = "#0f6e6e", "#7b3f61", "#3d4852", "#1f2933", "#6b7785"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED,
                     "axes.linewidth": 0.8, "pdf.fonttype": 42})
u = np.linspace(-1.5, 1.5, 601)
d = -4.0 * u                                    # rival minus twist, decreasing through the crossing
fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.9), sharey=True)

ax = axes[0]
ax.plot(u, 0*u, color=EVEN, lw=2.4)
ax.plot(u, 0*u, color=ODD, lw=1.2, ls=(0, (4, 3)))
ax.plot(u, d, color=RIVAL, lw=2.0)
ax.text(-1.45, 0.3, "twist pair $\\pm4$, tied", color=INK, fontsize=8)
ax.text(0.62, -1.9, "rival, charge 0", color=RIVAL, fontsize=8)
ax.axvline(0, color=MUTED, lw=0.6, ls=":")
ax.text(0.04, 3.55, "$x_S$", color=MUTED, fontsize=8)
ax.set_title("(a) $e=0$: the handoff is a crossing", fontsize=9.5, loc="left", color=INK, fontweight="bold")

ax = axes[1]
lo = d/2 - np.sqrt((d/2)**2 + 1)
hi = d/2 + np.sqrt((d/2)**2 + 1)
ax.plot(u, d, color=RIVAL, lw=0.8, ls=(0, (2, 2)), alpha=0.6)
ax.plot(u, lo, color=EVEN, lw=2.2)
ax.plot(u, hi, color=EVEN, lw=2.2)
ax.plot(u, 0*u, color=ODD, lw=1.8)
ax.annotate("", xy=(0, 1), xytext=(0, -1), arrowprops=dict(arrowstyle="<->", color=INK, lw=0.9))
ax.text(0.07, -0.55, "$2|\\kappa|e^2$", color=INK, fontsize=8.5)
ax.text(-1.45, 0.3, "odd $t_-$: never mixes", color=ODD, fontsize=8)
ax.text(0.15, 2.6, "even pair:\nrival and $t_+$ avoid", color=EVEN, fontsize=8)
ax.text(-1.45, -3.6, "dashed: rival without mixing", color=MUTED, fontsize=7.5)
ax.set_title("(b) $e\\neq0$: an avoided crossing", fontsize=9.5, loc="left", color=INK, fontweight="bold")

for ax in axes:
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(-1.5, 1.5); ax.set_ylim(-4, 4)
    ax.set_xlabel("detuning $x$ (schematic)", color=MUTED, fontsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axes[0].set_ylabel("$\\lambda$ relative to the twist (schematic)", color=MUTED, fontsize=8)
fig.tight_layout(w_pad=1.5)
here = Path(__file__).resolve().parent
fig.savefig(here/"fig_avoided_crossing.pdf", metadata={"CreationDate": None, "ModDate": None})
fig.savefig(here/"fig_avoided_crossing.png", dpi=160)
print("ok")
