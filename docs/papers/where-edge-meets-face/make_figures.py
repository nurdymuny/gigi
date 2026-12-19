"""Draw the comparison figure from the immutable centered-study receipt only."""
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACKET = ROOT / "research/helicity-centered-20261219"
RECEIPT = PACKET / "receipts/study.json"
manifest = dict((name, digest) for digest, name in
                (line.split("  ", 1) for line in
                 (PACKET / "SHA256SUMS").read_text(encoding="utf-8-sig").splitlines()))
assert hashlib.sha256(RECEIPT.read_bytes()).hexdigest() == manifest["study.json"]
record = json.loads(RECEIPT.read_text(encoding="utf-8"))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "pdf.fonttype": 42, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.labelcolor": "#1f2328",
                     "xtick.color": "#5a5f66", "ytick.color": "#5a5f66"})
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.25), sharey=True)
series = [("original", "Original", "#5a5f66", "o", "--"),
          ("shifted", "Head", "#2a78d6", "s", "-"),
          ("C8", "C8", "#1b9b75", "^", "-"),
          ("C64", "C64", "#eb6834", "D", "-")]
for idx, (ax, name, title) in enumerate(zip(
        axes, ("oblique", "no-head-phase"),
        ("Oblique wave", "No-head-phase wave"))):
    rows = record[name]
    assert [row["L"] for row in rows] == [12, 24, 48]
    for key, label, color, marker, line in series:
        vals = [100*row["relative_errors"][key] for row in rows]
        ax.plot(range(3), vals, color=color, marker=marker, markersize=4.5,
                linewidth=1.55, linestyle=line, label=label)
        print(name, key, ", ".join(f"{v:.6f}" for v in vals))
    ax.set_title(f"({chr(97+idx)})  {title}", loc="left", color="#1f2328", pad=6)
    ax.set_xticks([0, 1, 2], ["12", "24", "48"])
    ax.set_xlim(-.16, 2.16)
    ax.set_ylim(0, 105)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Grid width L")
    ax.grid(axis="y", color="#d9dce0", linewidth=.6)
axes[0].set_ylabel("Relative error (%)")
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False,
           bbox_to_anchor=(.5, .005))
fig.subplots_adjust(left=.10, right=.98, top=.88, bottom=.26, wspace=.20)
out = HERE / "figures/relative-errors.pdf"
out.parent.mkdir(exist_ok=True)
fig.savefig(out, metadata={"CreationDate": None, "ModDate": None})
plt.close(fig)
