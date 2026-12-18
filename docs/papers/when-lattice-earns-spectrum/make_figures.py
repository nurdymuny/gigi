"""Figures for When the Lattice Earns the Spectrum. Data points are read from saved receipts; curves are the closed
forms proved in the paper; nothing is typed by hand.
  Fig. 1  the closed forms of Lemma 3.1 (c_e by Gauss-Legendre quadrature of its defining integral); the longest edge
          arc of each mesh is h_max in research/lattice-bridge-20261214/routeB_L1_crime2b.json
  Fig. 2  geometry only: an illustrative parent tetrahedron and a cross-section of the radial map (no data)
  Fig. 3  research/lattice-bridge-20261214/routeB_L1_crime2b.json: runs.<mesh>.pin / .mid, eps_lower/eps_upper (energy)
          and mu_lower/mu_upper (mass), the certified worst local relative errors; reductions rounded outward
Colour carries one meaning throughout: orange = the endpoint read (the stored field), blue = the midpoint read,
purple = the seventh child-edge vector V1+V3, green = radially normalized geometry, ink dashes = a proved line.
Run: python docs/papers/when-lattice-earns-spectrum/make_figures.py  ->  figures/fig_*.pdf"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REC = ROOT / "research" / "lattice-bridge-20261214" / "routeB_L1_crime2b.json"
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

MESHES = [("0", "level 0"), ("1", "level 1"), ("2w", "V2w"), ("1m", "moved\nlevel 1"), ("2wm", "moved\nV2w")]


def receipt():
    return json.loads(REC.read_text())["runs"]


def grid(ax, axis="y"):
    ax.grid(True, axis=axis, color=RULE, lw=0.5, zorder=0)
    ax.set_axisbelow(True)


def tag(ax, s):
    ax.text(-0.02, 1.04, s, transform=ax.transAxes, ha="right", va="bottom", fontsize=9, color=INK, style="italic")


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------------------------------------ Fig. 1
def c_edge(phi, s=0.5, n=96):
    """c_e of Lemma 3.1: the integral of rho(t) (1 - cos((t - 1/2) theta)) over [0, 1], theta = 2 s phi, where
    rho = tau' for the chord parameter tau(t) = sin(t phi) / (sin(t phi) + sin((1 - t) phi))."""
    x, w = np.polynomial.legendre.leggauss(n)
    t, w = 0.5 * (x + 1.0), 0.5 * w
    rho = phi * math.sin(phi) / (np.sin(t * phi) + np.sin((1.0 - t) * phi)) ** 2
    theta = 2.0 * s * phi
    return float(np.sum(w * rho * 2.0 * np.sin(0.5 * (t - 0.5) * theta) ** 2))


def fig_edge():
    runs = receipt()
    phi = np.geomspace(0.02, 1.6, 240)
    c = np.array([c_edge(p) for p in phi])
    theta = phi                                       # theta = 2 s phi at s = 1/2
    mid = c                                           # ||Pi_e - I|| = c_e on the plane normal to the axis
    end = np.abs((1.0 - c) * np.exp(0.5j * theta) - 1.0)   # ||R(theta/2) Pi_e - I||
    fig, ax = plt.subplots(figsize=(W, 2.75))
    grid(ax, "both")
    for key, label in MESHES:
        h = runs[key]["h_max"]
        ax.axvline(h, color=RULE, lw=0.9, zorder=1)
        ax.text(h, 1.05, label.replace("\n", " "), transform=ax.get_xaxis_transform(), rotation=90, ha="center",
                va="bottom", fontsize=6.5, color=MUTED)
    ax.plot(phi, end, color=ORANGE, lw=1.6, zorder=3)
    ax.plot(phi, mid, color=BLUE, lw=1.6, zorder=3)
    ax.plot(phi, theta / 2, color=INK, lw=0.8, ls=(0, (4, 3)), zorder=2)
    ax.plot(phi, theta ** 2 / 24, color=INK, lw=0.8, ls=(0, (4, 3)), zorder=2)
    ax.plot(phi, theta ** 2 / 8, color=INK, lw=0.7, ls=(0, (1, 2)), zorder=2)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(0.02, 1.6); ax.set_ylim(1e-5, 2.0)
    ax.set_xlabel(r"arc length $\phi$ of the edge  ($s=1/2$, so $\vartheta=\phi$)")
    ax.set_ylabel(r"edge defect $\Vert\Pi_e-I\Vert$")
    xa = 0.035
    ax.text(xa, 1.9 * xa / 2, r"endpoint read $\approx\vartheta/2$", color=ORANGE, fontsize=8, ha="left", va="bottom")
    ax.text(xa, c_edge(xa) / 2.0, r"midpoint read $c_e\approx\vartheta^2/24$", color=BLUE, fontsize=8, ha="left",
            va="top")
    ax.text(0.2, 0.2 ** 2 / 8 * 1.25, r"bound $\vartheta^2/8$", color=INK, fontsize=7, ha="right", va="bottom")
    save(fig, "fig_edge_defect")


# ------------------------------------------------------------------------------------------------ Fig. 2
def floor2(x):
    return math.floor(x * 100) / 100


def ceil2(x):
    return math.ceil(x * 100) / 100


def fig_errors():
    runs = receipt()
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.7), sharey=True)
    for ax, (lo, hi, title), letter in zip(axes, [("eps_lower", "eps_upper", "energy"), ("mu_lower", "mu_upper", "mass")],
                                           ["(a)", "(b)"]):
        grid(ax)
        x = np.arange(len(MESHES))
        for dx, read, col, name in [(-0.11, "pin", ORANGE, "endpoint read"), (0.11, "mid", BLUE, "midpoint read")]:
            L = np.array([runs[k][read][lo] for k, _ in MESHES]); U = np.array([runs[k][read][hi] for k, _ in MESHES])
            mid = np.sqrt(L * U)
            ax.errorbar(x + dx, mid, yerr=[mid - L, U - mid], fmt="o", ms=4.2, color=col, mec="white", mew=0.6,
                        elinewidth=1.0, capsize=2.2, zorder=3, label=name)
            ax.plot([1 + dx, 2 + dx], [mid[1], mid[2]], color=col, lw=0.7, alpha=0.6, zorder=2)
            if read == "mid":
                f = floor2(runs["1"][read][lo] / runs["2w"][read][hi])
                ax.text(1.5 + dx, math.sqrt(mid[1] * mid[2]) / 1.9, rf"$\geq{f:.2f}\times$", color=col, fontsize=7,
                        ha="center", va="top")
            else:
                if lo == "eps_lower":
                    f = ceil2(runs["1"][read][hi] / runs["2w"][read][lo])
                    ax.text(1.5 + dx, math.sqrt(mid[1] * mid[2]) * 1.5, rf"$\leq{f:.2f}\times$", color=col,
                            fontsize=7, ha="center", va="bottom")
                else:
                    f = floor2(runs["1"][read][lo] / runs["2w"][read][hi])
                    ax.text(1.5 + dx, math.sqrt(mid[1] * mid[2]) * 1.6, rf"$\geq{f:.2f}\times$", color=col,
                            fontsize=7, ha="center", va="bottom")
        ax.set_yscale("log")
        ax.set_xticks(x); ax.set_xticklabels([m for _, m in MESHES], fontsize=7.5)
        ax.set_xlim(-0.5, len(MESHES) - 0.5)
        ax.set_title(f"worst local relative {title} error", color=INK)
        tag(ax, letter)
    axes[0].set_ylim(0.045, 1500)
    axes[0].set_ylabel("certified interval (log scale)")
    axes[0].legend(loc="upper left", handletextpad=0.3, borderaxespad=0.2)
    fig.tight_layout(w_pad=1.2)
    save(fig, "fig_lift_errors")


# ------------------------------------------------------------------------------------------------ Fig. 3
def fig_geometry():
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.9), gridspec_kw={"width_ratios": [1.0, 1.15]})
    # (a) the edgewise subdivision with k = 2 of an ordered parent P0 P1 P2 P3, drawn in a fixed oblique projection
    P = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.42, 0.86, 0.0], [0.47, 0.3, 0.82]])
    proj = np.array([[1.0, 0.0], [0.32, 0.30], [0.0, 1.0]])            # (x, y, z) -> page

    def pt(v):
        return np.asarray(v) @ proj
    m = {(i, j): 0.5 * (P[i] + P[j]) for i in range(4) for j in range(i + 1, 4)}
    for i in range(4):
        for j in range(i + 1, 4):
            q = np.array([pt(P[i]), pt(P[j])]); a.plot(q[:, 0], q[:, 1], color=INK, lw=1.2, zorder=3)
    for e1, e2 in [(e1, e2) for e1 in m for e2 in m if e1 < e2 and len(set(e1) & set(e2)) == 1]:
        q = np.array([pt(m[e1]), pt(m[e2])]); a.plot(q[:, 0], q[:, 1], color=MUTED, lw=0.6, zorder=2)
    q = np.array([pt(m[(0, 2)]), pt(m[(1, 3)])])
    a.plot(q[:, 0], q[:, 1], color=PURPLE, lw=1.9, zorder=4)
    mm = q.mean(0)
    end = q[1]
    a.text(end[0] + 0.07, end[1] + 0.02, r"$(V_1+V_3)/2$", color=PURPLE, fontsize=8, ha="left", va="center")
    for i, (dx, dy) in enumerate([(-0.07, -0.07), (0.05, -0.07), (0.08, 0.01), (-0.03, 0.06)]):
        v = pt(P[i]); a.text(v[0] + dx, v[1] + dy, f"$P_{i}$", fontsize=8.5, ha="center", va="center")
    a.set_aspect("equal"); a.axis("off")
    tag(a, "(a)")
    # (b) a cross-section of the radial map: a parent chord at distance d_P, cut into k = 4 pieces, normalized
    ang = np.radians([58.0, 122.0])
    A, B = np.array([np.cos(ang[0]), np.sin(ang[0])]), np.array([np.cos(ang[1]), np.sin(ang[1])])
    t = np.linspace(0, 1, 5)
    X = A[None, :] + t[:, None] * (B - A)[None, :]
    Y = X / np.linalg.norm(X, axis=1)[:, None]
    s = np.linspace(np.radians(40), np.radians(140), 200)
    b.plot(np.cos(s), np.sin(s), color=MUTED, lw=0.8, zorder=1)
    b.fill([0, Y[2, 0], Y[3, 0]], [0, Y[2, 1], Y[3, 1]], color=GREEN, alpha=0.12, lw=0, zorder=0)
    for x, y in zip(X, Y):
        b.plot([0, y[0]], [0, y[1]], color=RULE, lw=0.7, zorder=1)
    b.plot(X[:, 0], X[:, 1], color=INK, lw=1.2, zorder=3)
    b.plot(Y[:, 0], Y[:, 1], color=GREEN, lw=1.0, ls=(0, (3, 2)), zorder=3)
    b.scatter(X[:, 0], X[:, 1], s=12, color=INK, zorder=4)
    b.scatter(Y[:, 0], Y[:, 1], s=14, color=GREEN, zorder=4, edgecolor="white", linewidth=0.5)
    foot = 0.5 * (A + B)
    b.plot([0, foot[0]], [0, foot[1]], color=INK, lw=0.6, ls=(0, (2, 2)), zorder=2)
    b.text(foot[0] - 0.04, 0.45 * foot[1], r"$d_P$", fontsize=8.5, color=INK, ha="right")
    b.scatter([0], [0], s=10, color=INK, zorder=4); b.text(0.03, -0.06, "$0$", fontsize=8.5, ha="left")
    b.text(B[0] - 0.02, B[1] - 0.09, "parent chord, cut at $j/k$", fontsize=7.5, color=INK, ha="left", va="top")
    b.text(Y[3, 0] + 0.02, Y[3, 1] + 0.06, "normalized vertices", fontsize=7.5, color=GREEN, ha="left")
    c = 0.55 * (Y[2] + Y[3]) / 2
    b.text(c[0] + 0.13, c[1], "same\ncone", fontsize=7.5, color=GREEN, ha="center", va="center")
    b.set_xlim(-1.02, 1.08); b.set_ylim(-0.12, 1.12); b.set_aspect("equal"); b.axis("off")
    tag(b, "(b)")
    fig.tight_layout(w_pad=1.5)
    save(fig, "fig_refinement_geometry")


if __name__ == "__main__":
    fig_edge()
    fig_errors()
    fig_geometry()
    print("wrote", sorted(p.name for p in OUT.glob("fig_*.pdf")))
