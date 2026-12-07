"""Figures for 'The first Dirichlet eigenvalue of hyperbolic balls at all orders'. Every plotted number is computed here
or read from a receipt in checks/. Colours: Davis Geometric house palette (validated: CVD and normal-vision separation
pass; the green is below 3:1 on white, so every series is also direct-labelled and has its own marker)."""
import csv
import importlib.util
from pathlib import Path

import matplotlib
import mpmath as mp

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
CHECKS, FIG = HERE / "checks", HERE / "figures"
BLUE, ORANGE, GREEN, PURPLE = "#2A78D6", "#EB6834", "#1BAF7A", "#6250D6"
INK, MUTED, RULE = "#1F2328", "#5A5F66", "#C9CDD2"
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": RULE, "grid.linewidth": 0.4, "lines.linewidth": 1.6,
                     "legend.frameon": False, "savefig.bbox": "tight"})


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), CHECKS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def label_end(ax, x, y, text, dy=0):
    ax.annotate(text, (x, y), xytext=(4, dy), textcoords="offset points", va="center", fontsize=8, color=INK)


def fig_phase(D):
    """Theta(k) at R = 8 for n = 2, 4, 6; the first eigenvalue is where Theta first reaches pi."""
    mp.mp.dps = 30
    R = mp.mpf(8)
    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    for n, col, mk in ((2, BLUE, "o"), (4, ORANGE, "s"), (6, GREEN, "^")):
        a = mp.mpf(n - 1) / 2
        ks = [mp.mpf(i) / 200 for i in range(1, 171)]
        th = [k * R + D.delta(a, k) + D.eps(a, k, R) for k in ks]
        ax.plot([float(k) for k in ks], [float(t / mp.pi) for t in th], color=col)
        k1 = mp.findroot(lambda k: k * R + D.delta(a, k) + D.eps(a, k, R) - mp.pi, mp.pi / R)
        ax.plot([float(k1)], [1.0], mk, color=col, ms=6, mec="white", mew=1)
        label_end(ax, float(ks[-1]), float(th[-1] / mp.pi), f"$n={n}$", dy={2: 0, 4: 2, 6: -6}[n])
    for m in (1, 2):
        ax.axhline(m, color=MUTED, lw=0.8, ls=(0, (3, 3)))
    ax.set_xlabel("$k$")
    ax.set_ylabel(r"$\Theta(k)/\pi$")
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 2.6)
    ax.text(0.02, 1.04, "first eigenvalue", fontsize=7.5, color=MUTED)
    ax.text(0.02, 2.04, "second", fontsize=7.5, color=MUTED)
    fig.savefig(FIG / "phase.pdf")
    plt.close(fig)


def fig_convergence():
    """Disk: exact phase root minus the partial sum through W^-N, against the explicit bound."""
    rows = list(csv.DictReader(open(CHECKS / "exact-root-partial-sums.csv")))
    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    for W, col, mk in (("30.0", BLUE, "o"), ("100.0", ORANGE, "s")):
        r = [x for x in rows if x["W"] == W and int(x["through_N"]) >= 4]
        N = [int(x["through_N"]) for x in r]
        err = [abs(float(x["exact_minus_partial_sum"])) for x in r]
        bnd = [float(x["explicit_bound"]) for x in r]
        ax.semilogy(N, err, mk + "-", color=col, ms=4, mec="white", mew=0.8)
        ax.semilogy(N, bnd, color=col, ls=(0, (4, 2)), lw=1.1)
        label_end(ax, N[-1], err[-1], f"$W={W[:-2]}$")
        label_end(ax, N[-1], bnd[-1], "bound")
    ax.set_xlabel(r"terms kept, through $W^{-N}$")
    ax.set_ylabel(r"$|q^2-\sum_{j\leq N}C_jW^{-j}|$")
    fig.savefig(FIG / "convergence.pdf")
    plt.close(fig)


def fig_certified(C):
    """Certified half-width of the enclosure for lambda_1, against R, for n = 2, 4, 6, 10."""
    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    for n, col, mk in ((2, BLUE, "o"), (4, ORANGE, "s"), (6, GREEN, "^"), (10, PURPLE, "D")):
        start = float(C.R_START[n])
        Rs = [start + 0.125 * i for i in range(int((16 - start) / 0.125) + 1)]
        hw = [float(C.chain(n, mp.mpf(r), mp.mpf(r))) for r in Rs]
        ax.semilogy(Rs, hw, color=col)
        ax.semilogy(Rs[::12], hw[::12], mk, color=col, ms=4, mec="white", mew=0.8)
        label_end(ax, Rs[-1], hw[-1], f"$n={n}$", dy={2: -9, 4: -3, 6: 3, 10: 9}[n])
    ax.set_xlabel("ball radius $R$")
    ax.set_ylabel("certified half-width")
    ax.set_xlim(4, 17.5)
    fig.savefig(FIG / "certified.pdf")
    plt.close(fig)


def fig_coefficients(D):
    """|C_N|/pi^N on a log scale for the disk, H^4 and H^5; filled marker = positive, hollow = negative."""
    mp.mp.dps = 40
    fig, ax = plt.subplots(figsize=(4.8, 3.0))
    Ns = [N for N in range(5, 21) if N != 6]
    for n, col, mk, dx in ((2, BLUE, "o", -0.18), (4, ORANGE, "s", 0.0), (5, GREEN, "^", 0.18)):
        Cn = D.series_coeffs(mp.mpf(n - 1) / 2, 20)
        xs = [N + dx for N in Ns]
        vals = [Cn[N] / mp.pi ** N for N in Ns]
        ys = [float(mp.log10(abs(v))) for v in vals]
        ax.plot(xs, ys, color=col, lw=0.9, alpha=0.6)
        for x, y, v in zip(xs, ys, vals):
            ax.plot([x], [y], mk, ms=5, color=col, mfc=col if v > 0 else "white", mew=1.2)
        label_end(ax, xs[-1], ys[-1], {2: "disk", 4: "$n=4$", 5: "$n=5$"}[n])
    ax.plot([], [], "o", color=MUTED, label="positive")
    ax.plot([], [], "o", color=MUTED, mfc="white", mew=1.2, label="negative")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_xticks(Ns)
    ax.set_xlim(4.5, 21.5)
    ax.set_xlabel("order $N$ (coefficient of $W^{-N}$)")
    ax.set_ylabel(r"$\log_{10}(|C_N|/\pi^N)$")
    fig.savefig(FIG / "coefficients.pdf")
    plt.close(fig)


def main():
    D = load("certify-all-dimensions")
    C = load("certify-all-radii")
    fig_phase(D)
    fig_convergence()
    fig_certified(C)
    fig_coefficients(D)
    print("wrote", sorted(p.name for p in FIG.glob("*.pdf")))


if __name__ == "__main__":
    main()
