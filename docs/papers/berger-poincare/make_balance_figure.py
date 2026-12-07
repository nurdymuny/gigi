"""What the crossings balance: E_alpha(t) = Z(t) + V_1(alpha; t), with Z = sqrt(t+8) - sqrt(t) the six-mode band's
zero-point cost relative to the nine trivial homogeneous modes and V_1(alpha) the reward from all the other modes.
E_alpha is the paper's finite sum (T = 1/20000, J = 1800) in double precision: computed, not certified; the certified
values are the four bracket endpoints. Writes figures/balance.pdf and figures/balance.csv."""
import csv
import importlib.util
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import erfcx

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures"
BLUE, RUST, INK, MUTE = "#216776", "#a6412c", "#202932", "#61707c"
ZEROS = (0.48221, 2.11167)


def weights():
    spec = importlib.util.spec_from_file_location("cb", ROOT / "certify_brackets.py")
    cb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cb)
    return cb.relative_weights(1800)[0]


def E_alpha(t, wa, T=1 / 20000):
    r = math.sqrt(t)

    def G(lam):
        x = T * lam * lam
        return lam * np.exp(-x) * (2 / np.sqrt(x) - 2 * math.sqrt(math.pi) * erfcx(np.sqrt(x)))
    tot = 6 / math.sqrt(T)
    for j in range(0, 1801, 2):
        if wa[j] == 0:
            continue
        part = (1 if j == 0 else 2) * G(np.array([2 * r + j / r]))[0] + 2 * G(np.array([(j + 2) / r]))[0]
        m = np.arange(j // 2)
        mid = np.sqrt(t + j * (j + 2) + m * m * 4 * (1 / t - 1))
        term = G(mid - r) + G(mid + r)
        if term.size:
            part += term[0] + 2 * term[1:].sum()
        tot += wa[j] * part
    return tot / (2 * math.gamma(-0.5))


def main():
    wa = weights()
    ts = np.round(np.linspace(0.3, 4.5, 85), 6)
    E = np.array([E_alpha(t, wa) for t in ts])
    Z = np.sqrt(ts + 8) - np.sqrt(ts)
    V = E - Z
    with (OUT / "balance.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t", "E_alpha", "Z_band_cost", "V1_alpha", "E_over_Z"])
        for row in zip(ts, E, Z, V, E / Z):
            w.writerow([f"{x:.12g}" for x in row])
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.3, "axes.edgecolor": INK,
                         "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK, "ytick.color": INK,
                         "pdf.fonttype": 42})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 2.9), constrained_layout=True)
    for ax in (ax1, ax2):
        ax.axvspan(*ZEROS, color="#eef2f4", lw=0, zorder=0)
        ax.set_xlabel(r"Berger parameter $t$")
        ax.set_xlim(0.3, 4.5)
    ax1.plot(ts, Z, color=RUST, lw=1.6, label=r"band cost $\sqrt{t+8}-\sqrt{t}$")
    ax1.plot(ts, -V, color=BLUE, lw=1.6, ls=(0, (5, 2)), label=r"tower reward $-V_1(\alpha)$")
    for z in ZEROS:
        ax1.plot([z], [math.sqrt(z + 8) - math.sqrt(z)], "D", color=INK, ms=4.5, zorder=3)
    ax1.set_ylabel(r"energy, units $1/R$")
    ax1.set_title("Two terms of size 2", fontsize=9.3)
    ax1.legend(loc="upper right", fontsize=8, framealpha=0.93)
    ax2.plot(ts, 100 * E / Z, color=INK, lw=1.5)
    ax2.axhline(0, color=MUTE, lw=0.7)
    ax2.plot([1.0], [100 * 7 / 180], "o", color=INK, ms=4)
    ax2.annotate(r"$7/180$ at $t=1$", (1.0, 100 * 7 / 180), (1.25, 3.0), fontsize=8.2)
    ax2.set_ylabel(r"$\mathcal{E}_\alpha/(\sqrt{t+8}-\sqrt{t})$, percent")
    ax2.set_ylim(None, 6.5)
    ax2.set_title("Their difference, relative", fontsize=9.3)
    fig.savefig(OUT / "balance.pdf", metadata={"CreationDate": None})


if __name__ == "__main__":
    main()
