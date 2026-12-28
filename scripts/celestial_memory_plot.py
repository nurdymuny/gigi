"""Render the recorded tables only. No engine or search is invoked."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter

folder = Path(__file__).resolve().parents[1]/"research"/"celestial-memory-20261228"


def read(name):
    with (folder/name).open() as f:
        return list(csv.DictReader(f))


def panel(ax, title):
    ax.set_title(title, loc="left", pad=16, fontsize=14, fontweight="bold")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dbe0df", lw=.7)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="both", length=0, pad=7)


ink, teal, red, gray = "#16292f", "#006c64", "#aa4620", "#4e626a"
plt.rcParams.update({"font.size": 11, "text.color": ink, "axes.labelcolor": ink,
                     "ytick.color": ink, "xtick.color": ink, "axes.edgecolor": gray})
fig = plt.figure(figsize=(12, 8.4))
fig.text(.07, .936, "What moves when the window changes?", fontsize=23,
         fontfamily="DejaVu Serif")
fig.text(.07, .892, "Synthetic spin memory   /   Registered comparison   /   Davis Geometric",
         fontsize=11, color=gray)
ax = fig.add_axes([.115, .607, .825, .20])
panel(ax, "A   Zeros of the measurement window")
data = read("zeros.csv")
for i, r in enumerate((4., 3., 2., 1.5)):
    hits = [x for x in data if float(x["r"]) == r]
    ax.scatter([float(x["expected"]) for x in hits], [i]*len(hits),
               facecolors="none", edgecolors=teal, s=104, lw=1.6,
               label="Predicted" if i == 0 else None)
    ax.scatter([float(x["low"]) for x in hits], [i]*len(hits),
               color=red, s=18, label="Located" if i == 0 else None)
ax.set(xlim=(0, 51), ylim=(-.48, 3.48), yticks=range(4),
       yticklabels=["r = 4", "r = 3", "r = 2", "r = 1.5"])
ax.legend(ncol=2, frameon=False, loc="lower right", bbox_to_anchor=(1.01,1.02))
ax.set_xlabel(r"Mellin frequency $\nu$  (scan: 0.5 to 50)")
fig.text(.07, .503, "Each dot represents six readings at this scale. The ratio 4 retains every zero of ratio 2.",
         color=gray)
ax = fig.add_axes([.1, .166, .36, .23])
panel(ax, "B   Same packets, two readings")
planes = [x for x in read("planes.csv") if x["N"] == "8192"]
for mode, color, mark, label in (("raw",teal,"o","Radiation only"),
                                 ("full",red,"s","With full memory")):
    take = [x for x in planes if x["mode"] == mode]
    ax.plot([float(x["T"]) for x in take],[float(x["native_high"]) for x in take],
            marker=mark, color=color, lw=2, label=label)
ax.set(xscale="log", ylim=(-.04,1.04), ylabel="Largest principal sine",
       xlabel="Pulse width ratio T")
ax.legend(loc="center", frameon=True, edgecolor="white", framealpha=1)
ax = fig.add_axes([.59, .166, .35, .23])
panel(ax, "C   What the short record misses")
take = [x for x in planes if x["mode"] == "finite" and x["T"] == "100" and x["r"] == "2"]
for key, color, mark, label in (("area_A",teal,"o","Narrow pulse"),
                                ("area_B",red,"s","Narrow minus broad")):
    ax.plot([float(x["U"]) for x in take],[float(x[key]) for x in take],
            marker=mark, color=color, lw=2, label=label,
            markerfacecolor=("white" if key == "area_B" else color))
ax.set(xscale="log", ylim=(-.04,1.08), ylabel="Signed window reading",
       xlabel="Inner half-width U  (T = 100, r = 2)")
ax.xaxis.set_major_locator(FixedLocator([1,10,100,1000,10000]))
ax.xaxis.set_major_formatter(FixedFormatter(["1","10","100","1000","10000"]))
ax.legend(loc="lower left", frameon=True, edgecolor="white", framealpha=1, fontsize=10)
fig.text(.07,.038,"B and C use the finer grid. Lines connect tested values only. The two full-time magnetic readings are 1 and 0.",
         color=gray,fontsize=10.5)
fig.savefig(folder/"comparison.png", dpi=150)
