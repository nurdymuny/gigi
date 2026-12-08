"""Figure for the pass between alpha and beta (Amendment 1 band, t = 1, 540 coordinates).
Every number is read from research/poincare-small-volume-20261206/e03g2_neb_alpha_beta.json and e03g3_gates.json.
Writes figures/pass.pdf and figures/pass.csv."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE.parents[2] / "research" / "poincare-small-volume-20261206"
BLUE, RUST, INK = "#216776", "#a6412c", "#202932"   # the paper's palette (make_balance_figure.py)


def main():
    band = json.loads((RES / "e03g2_neb_alpha_beta.json").read_text())
    gates = json.loads((RES / "e03g3_gates.json").read_text())
    E, cs = band["energies"], gates["G3"]["cs120_images"]
    img = list(range(len(E)))
    with (HERE / "figures" / "pass.csv").open("w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["image", "energy_builder_units", "CS_times_120"]); w.writerows(zip(img, E, cs))
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.3, "axes.edgecolor": INK, "axes.labelcolor": INK,
                         "text.color": INK, "xtick.color": INK, "ytick.color": INK, "pdf.fonttype": 42})
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.8), constrained_layout=True)
    a1.plot(img, E, "o-", color=RUST, lw=1.6, ms=4)
    k = band["climbing_image"]
    a1.plot([k], [E[k]], "D", color=INK, ms=6)
    a1.annotate(f"pass {E[k]:.1f}", (k, E[k]), xytext=(8, -4), textcoords="offset points", fontsize=8)
    a1.axhline(1.5, color="#9aa3ab", lw=0.8, ls=":")
    a1.text(0.2, 12, "sphaleron 1.5", fontsize=7.5, color="#5A5F66")
    a1.set_xticks(img); a1.set_xticklabels(["α"] + [""] * (len(img) - 2) + ["β*"])
    a1.set_ylabel("energy (builder units)"); a1.set_title("Energy along the band", fontsize=9.3)
    a2.plot(img, cs, "s-", color=BLUE, lw=1.4, ms=4)
    a2.axhline(-71, color="#9aa3ab", lw=0.8, ls=":"); a2.axhline(1, color="#9aa3ab", lw=0.8, ls=":")
    a2.text(0.3, -66, "−71 ≡ 49 (mod 120): β", fontsize=7.5, color="#5A5F66")
    a2.text(1.3, -3, "1: α", fontsize=7.5, color="#5A5F66")
    a2.set_xticks(img); a2.set_xticklabels(["α"] + [""] * (len(img) - 2) + ["β*"])
    a2.set_ylabel("120 · CS"); a2.set_title("Chern–Simons along the band", fontsize=9.3)
    fig.savefig(HERE / "figures" / "pass.pdf")


if __name__ == "__main__":
    main()
