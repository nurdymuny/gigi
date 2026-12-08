"""Figure for the enlarged-slow-space section: energy and distance to beta as sectors are added (t = 1).
Every number is read from the receipts in research/poincare-small-volume-20261206/ (e03b_relax.txt,
e03d_relax30.json, e03f_cs.json, relaxed_point_t1.json). Writes figures/enlarged.pdf and figures/enlarged.csv."""
import ast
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
    e126 = json.loads((RES / "relaxed_point_t1.json").read_text())["energy"]
    end540 = next(ast.literal_eval(l[4:]) for l in (RES / "e03b_relax.txt").read_text().splitlines() if l.startswith("end "))
    end819 = json.loads((RES / "e03d_relax30.json").read_text())["end"]
    cs = {c["config"]: c for c in json.loads((RES / "e03f_cs.json").read_text())["configs"]}
    rows = [(126, "0, 12", e126, None),
            (540, "0, 12, 20, 24", end540["energy"], cs["540-dim end"]["distance_mod_1"]),
            (819, "0, 12, 20, 24, 30", end819["energy"], cs["819-dim end (with sector 30)"]["distance_mod_1"])]
    with (HERE / "figures" / "enlarged.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["coordinates", "sectors", "energy_builder_units", "CS_distance_to_beta_mod_1"])
        w.writerows(rows)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.3, "axes.edgecolor": INK, "axes.labelcolor": INK,
                         "text.color": INK, "xtick.color": INK, "ytick.color": INK, "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(4.8, 3.0), constrained_layout=True)
    x = [r[0] for r in rows]
    ax.semilogy(x, [r[2] for r in rows], "o-", color=RUST, lw=1.6, ms=5)
    ax.semilogy(x[1:], [r[3] for r in rows[1:]], "s--", color=BLUE, lw=1.4, ms=5)
    for xi, r in zip(x, rows):
        ax.annotate(f"{r[2]:.4g}", (xi, r[2]), xytext=(6, 4), textcoords="offset points", fontsize=8)
    ax.text(560, 3e-6, "distance of CS from 49/120", color=INK, fontsize=8)
    ax.text(140, 2e-3, "energy (builder units)", color=RUST, fontsize=8)
    ax.axhline(1.5, color="#9aa3ab", lw=0.8, ls=":")
    ax.text(130, 1.8, "sphaleron 1.5", fontsize=7.5, color="#5A5F66")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{r[0]}\n({r[1]})" for r in rows], fontsize=7.5)
    ax.set_xlabel("coordinates (sectors)")
    ax.set_xlim(60, 900)
    ax.set_ylim(5e-9, 5e3)
    fig.savefig(HERE / "figures" / "enlarged.pdf")
    print(rows)


if __name__ == "__main__":
    main()
