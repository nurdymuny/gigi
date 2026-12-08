"""Plot eight fixed F3 comparisons after receipt verification; never fit models."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import tempfile

from write_report import HERE, sha, verified_receipts


PANELS = (
    ("Richer representation − mean features", (
        ("Greedy", "greedy_rich_minus_greedy_mean"),
        ("Voracity", "voracity_rich_minus_voracity_mean"),
        ("MILP", "milp_rich_minus_milp_mean"),
    )),
    ("Richer representation − energy block removed", (
        ("Greedy", "greedy_rich_minus_greedy_rich_noenergy"),
        ("Voracity", "voracity_rich_minus_voracity_rich_noenergy"),
        ("MILP", "milp_rich_minus_milp_rich_noenergy"),
    )),
    ("Voracity − other assignment methods, using rich features", (
        ("Voracity vs Greedy", "voracity_rich_minus_greedy_rich"),
        ("Voracity vs MILP", "voracity_rich_minus_milp_rich"),
    )),
)


def main(study=HERE):
    study = Path(study).resolve()
    receipts, _controls, receipt_paths = verified_receipts(study)
    comparisons = receipts["results"]["comparisons"]
    plotted = {}
    extent = [0.0]
    for _title, entries in PANELS:
        for _label, key in entries:
            entry = comparisons[key]
            mean, lo, hi = float(entry["difference"]), *map(float, entry["interval"])
            if not all(math.isfinite(x) for x in (mean, lo, hi)) or lo > hi:
                raise ValueError("Invalid audited interval: " + key)
            plotted[key] = dict(difference=mean, interval=[lo, hi])
            extent.extend((mean, lo, hi))
    lower, upper = min(extent), max(extent)
    padding = max((upper - lower) * 0.12, 1e-6)
    xlim = (lower - padding, upper + padding)
    output = study / "plots"
    output.mkdir(exist_ok=True)

    # Confine matplotlib's generated font/config cache to a temporary directory.
    # No package installation and no reads from measurement or model files.
    with tempfile.TemporaryDirectory(prefix="f3-matplotlib-") as config:
        os.environ["MPLCONFIGDIR"] = config
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.ticker import MaxNLocator, ScalarFormatter

        plt.rcParams.update({
            "font.family": "DejaVu Sans", "font.size": 10,
            "axes.titlesize": 11, "axes.labelsize": 10,
            "svg.fonttype": "none", "svg.hashsalt": "f3-audited-comparisons-v1",
            "axes.spines.top": False, "axes.spines.right": False,
            "axes.spines.left": False,
        })
        figure, axes = plt.subplots(3, 1, figsize=(9.4, 8.5), sharex=True,
                                    gridspec_kw={"height_ratios": [3, 3, 2]})
        figure.subplots_adjust(left=.23, right=.96, top=.84, bottom=.23, hspace=.66)
        figure.suptitle("Spectrum-resolved fragment ranking", x=.05, y=.97,
                         ha="left", fontsize=17, weight="bold")
        figure.text(.05, .925, "Development results only — not Kaggle leaderboard scores",
                    ha="left", fontsize=11, weight="bold", color="#344054")
        figure.text(.05, .895,
                    "Conditional, unadjusted 95% paired molecule-bootstrap intervals · 1,280 opened molecules",
                    ha="left", fontsize=9.5, color="#475467")
        for axis, (title, entries) in zip(axes, PANELS):
            labels = []
            for position, (label, key) in enumerate(entries):
                item = plotted[key]
                mean = item["difference"]
                lo, hi = item["interval"]
                axis.hlines(position, lo, hi, color="#2E5EAA", linewidth=2)
                axis.plot([lo, hi], [position, position], linestyle="none",
                          marker="|", markersize=9, color="#2E5EAA")
                axis.plot(mean, position, "o", markersize=6, color="#183B66", zorder=3)
                labels.append(label)
            axis.set_title(title, loc="left", pad=10, weight="bold")
            axis.set_yticks(range(len(entries)), labels)
            axis.set_ylim(len(entries) - .5, -.5)
            axis.set_xlim(*xlim)
            axis.axvline(0, color="#202B3B", linewidth=1.2, zorder=0)
            axis.grid(axis="x", color="#DDE3EA", linewidth=.7, zorder=-1)
            axis.tick_params(axis="y", length=0, pad=10)
            axis.spines["bottom"].set_color("#98A2B3")
        axes[-1].xaxis.set_major_locator(MaxNLocator(nbins=7))
        formatter = ScalarFormatter(useOffset=False)
        formatter.set_powerlimits((-3, 3))
        axes[-1].xaxis.set_major_formatter(formatter)
        axes[-1].set_xlabel("Difference in MRR@25: first pipeline minus reference", labelpad=12)
        figure.text(.05, .077,
                    "Positive differences favor the first pipeline. Each comparison uses independently fitted heads.\n"
                    "Intervals condition on the saved fits; they are not adjusted for multiple comparisons.\n"
                    "The rich-versus-mean contrast combines topology means, variability and energy slopes.\n"
                    "All eight comparisons were fixed in advance; every interval is shown in full. Fresh holdout sealed.",
                    ha="left", va="center", fontsize=9, linespacing=1.45, color="#475467")
        svg = output / "development-comparisons.svg"
        png = output / "development-comparisons.png"
        figure.savefig(svg, metadata={"Date": None, "Title": "Audited F3 development comparisons"})
        figure.savefig(png, dpi=180, metadata={"Title": "Audited F3 development comparisons"})
        plt.close(figure)
        version = matplotlib.__version__

    manifest = dict(
        scope="fixed comparisons from verified results; no new fits, metrics or measurement access",
        matplotlib=version, source_sha256=sha(Path(__file__)),
        verifier_source_sha256=sha(HERE / "write_report.py"),
        receipt_hashes={str(path.relative_to(study)): sha(path) for path in receipt_paths.values()},
        comparisons=plotted, x_limits=list(xlim),
        outputs={path.name: sha(path) for path in (svg, png)},
    )
    (output / "development-comparisons.manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(str(svg))
    print(str(png))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--study", type=Path, default=HERE)
    arguments = parser.parse_args()
    main(arguments.study)
