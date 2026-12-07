"""Figure for the valley section: the alpha -> theta instantons in the plane diag(a,b,b), and the one-loop tower
potential along them. Reads the Stage 1 receipt research/poincare-small-volume-20261206/stage1_plane.json;
the instanton paths are integrated here from the reduced ODE a' = -2 sqrt(t)(a - b^2), b' = -(2/sqrt(t)) b (1 - a)."""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parents[2] / "research/poincare-small-volume-20261206/stage1_plane.json"
OUT = ROOT / "figures"
BLUE, RUST, INK, MUTE = "#216776", "#a6412c", "#202932", "#61707c"
TS = [(0.4822, RUST, "-"), (1.0, INK, "-"), (2.1117, BLUE, "-"), (3.0, MUTE, (0, (4, 2)))]


def path(t):
    f = lambda tau, y: [-2 * math.sqrt(t) * (y[0] - y[1] ** 2), -(2 / math.sqrt(t)) * y[1] * (1 - y[0])]  # noqa: E731
    mu = -math.sqrt(t) + math.sqrt(t + 8)
    v = np.array([1.0, 2 / (math.sqrt(t) * mu)])
    v /= np.linalg.norm(v)
    ev = lambda tau, y: max(abs(y[0]), abs(y[1])) - 1e-6  # noqa: E731
    ev.terminal = True
    sol = solve_ivp(f, [0, 500], np.array([1.0, 1.0]) - 1e-6 * v, method="DOP853", rtol=1e-12, atol=1e-14,
                    dense_output=True, events=ev)
    tt = np.linspace(0, sol.t[-1], 4001)
    Y = sol.sol(tt)
    return np.c_[[1.0, 1.0], Y, [0.0, 0.0]]


def main():
    rows = json.loads(DATA.read_text())["rows"]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.3, "axes.edgecolor": INK,
                         "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK, "ytick.color": INK,
                         "pdf.fonttype": 42})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.0), constrained_layout=True)
    a = np.linspace(0, 1, 400)
    # boundary of R_t: a^2 + 2 b^2 - 2 a b^2 = 1  ->  b^2 = (1 - a^2) / (2 (1 - a))  = (1 + a) / 2
    ax1.fill_between(a, 0, np.minimum(1, np.sqrt((1 + a) / 2)), color="#eef2f4", lw=0, zorder=0)
    for t, col, ls in TS:
        P = path(t)
        ax1.plot(P[0], P[1], color=col, ls=ls, lw=1.6, label=f"$t={t:g}$")
    ax1.plot([0], [0], "o", color=INK, ms=5)
    ax1.plot([1], [1], "D", color=INK, ms=5)
    ax1.annotate(r"$\theta$", (0, 0), (-0.11, -0.01), fontsize=10)
    ax1.annotate(r"$\alpha$", (1, 1), (1.035, 0.98), fontsize=10)
    ax1.set_xlim(-0.14, 1.12)
    ax1.set_ylim(-0.03, 1.05)
    ax1.set_xlabel(r"$a$")
    ax1.set_ylabel(r"$b$")
    ax1.set_title(r"Instantons in the plane $\mathrm{diag}(a,b,b)$", fontsize=9.3)
    ax1.legend(loc="lower right", fontsize=8, framealpha=0.93)
    for t, col, ls in TS:
        pts = sorted([r for r in rows if abs(r["t"] - t) < 1e-9 and r["kind"] == "path"], key=lambda r: -r["a"])
        alpha = [r for r in rows if abs(r["t"] - t) < 1e-9 and r["a"] == 1 and r["b"] == 1][0]
        s = np.linspace(0, 1, len(pts) + 2)
        v = [alpha["V1_rel"]] + [r["V1_rel"] for r in pts] + [0.0]
        ax2.plot(s, v, color=col, ls=ls, lw=1.4, marker="o", ms=3.2, label=f"$t={t:g}$")
    ax2.axhline(0, color=INK, lw=0.6)
    ax2.set_xlabel(r"arclength along the instanton, $\alpha\to\theta$")
    ax2.set_ylabel(r"$V_1-V_1(\theta)$, units $1/R$")
    ax2.set_title("Tower one-loop potential (computed)", fontsize=9.3)
    ax2.set_xticks([0, 0.5, 1])
    ax2.set_xticklabels([r"$\alpha$", "", r"$\theta$"])
    ax2.legend(loc="lower right", fontsize=8, framealpha=0.93)
    fig.savefig(OUT / "valley.pdf", metadata={"CreationDate": None})
    fig.savefig("/tmp/valley_preview.png", dpi=110)


if __name__ == "__main__":
    main()
