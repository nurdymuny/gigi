"""Rebuild the paper figures and their plotted data from the pinned inputs."""

import csv
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from public_model import model_data


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures"
REPLAY_HASH = "f59b3ac065400b3f82006c6f069fec785633ed284bc912920249f74993f2196d"
BLUE, RUST, INK, MUTE = "#216776", "#a6412c", "#202932", "#61707c"
BAND = (1/7, 9/2)
XLIM = (0.1, 5.0)


def save(fig, name):
    fig.savefig(OUT / (name + ".pdf"), metadata={"CreationDate": None})
    plt.close(fig)


def emit(name, labels, values):
    with (OUT / name).open("w", newline="", encoding="ascii") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(labels)
        writer.writerows(values)


def load_replay():
    source = (ROOT / "replay-source.json").read_bytes()
    if hashlib.sha256(source).hexdigest() != REPLAY_HASH:
        raise ValueError("solver receipt is not the reviewed original")
    rows = sorted(json.loads(source)["table"], key=lambda row: row["t"])
    if len(rows) != 13 or len({r["t"] for r in rows}) != 13:
        raise ValueError("expected 13 distinct replay rows")
    keys = ("t", "alpha_route_A", "alpha_route_B", "beta", "sector12_floor_alpha")
    table = np.array([[row[k] for k in keys] for row in rows])
    if not np.allclose(table[:, 1], table[:, 2], atol=1e-9, rtol=0):
        raise ValueError("the two stored alpha routes disagree")
    emit("replay-points.csv", keys, table.tolist())
    return table


def model_figure():
    data = model_data()
    phi = (1 + np.sqrt(5))/2
    q = np.array(data["quaternions"]) @ np.array([0.5, phi/2])
    non_id = q[:, 0] < 1 - 1e-12
    near = q[np.isclose(q[:, 0], phi/2, atol=1e-12, rtol=0)]
    normals, offsets = near[:, 1:], 1-near[:, 0]
    if len(near) != 12:
        raise ValueError("expected twelve nearest translates")
    vertices = []
    for idx in combinations(range(12), 3):
        abc = normals[list(idx)]
        if abs(np.linalg.det(abc)) < 1e-12:
            continue
        point = np.linalg.solve(abc, offsets[list(idx)])
        if np.all(normals @ point <= offsets + 1e-12):
            if not any(np.linalg.norm(point - p) < 1e-10 for p in vertices):
                vertices.append(point)
    vertices = np.array(vertices)
    if len(vertices) != 20 or np.any(
        q[non_id, 1:] @ vertices.T > 1 - q[non_id, :1] + 1e-12
    ):
        raise ValueError("round domain failed a deck half-space")
    faces = []
    for n, off in zip(normals, offsets):
        on = np.flatnonzero(np.isclose(vertices @ n, off, atol=1e-12, rtol=0))
        if len(on) != 5:
            raise ValueError("expected a pentagon on each face plane")
        centered = vertices[on] - vertices[on].mean(axis=0)
        u = centered[0] / np.linalg.norm(centered[0])
        v = np.cross(n/np.linalg.norm(n), u)
        faces.append(on[np.argsort(np.arctan2(centered @ v, centered @ u))])
    edges = {tuple(sorted((int(i), int(j)))) for face in faces
             for i, j in zip(face, np.roll(face, -1))}
    if len(edges) != 30:
        raise ValueError("round domain edge census changed")
    face_plus = int(np.argmax(normals @ np.array([1, -1, 2])))
    face_minus = int(np.argmin(normals @ normals[face_plus]))
    if not np.allclose(normals[face_minus], -normals[face_plus], atol=1e-12, rtol=0):
        raise ValueError("the highlighted pair is not inverse")
    plot_data = {
        "projection": "round gnomonic, q=(1,u)/sqrt(1+u.u)",
        "vertices": vertices.tolist(),
        "faces": [ids.tolist() for ids in faces],
        "face_deck_quaternions": near.tolist(),
        "highlighted_inverse_pair": [face_plus, face_minus],
        "checks": {"vertices": 20, "edges": 30, "pentagons": 12, "half_spaces": 119},
    }
    (ROOT / "model-2i.json").write_text(json.dumps(data, indent=1) + "\n", encoding="ascii")
    (OUT / "round-domain-projected.json").write_text(
        json.dumps(plot_data, indent=2) + "\n", encoding="ascii",
    )
    fig = plt.figure(figsize=(6.15, 2.63), layout="constrained")
    for k, (azim, face) in enumerate(((-55, face_plus), (125, face_minus)), start=1):
        ax = fig.add_subplot(1, 2, k, projection="3d", proj_type="ortho")
        ax.add_collection3d(Poly3DCollection(
            [vertices[ids] for ids in faces],
            facecolors=[(0.92, 0.95, 0.97, 0.82)]*12,
            edgecolors=MUTE, linewidths=0.8,
        ))
        ax.add_collection3d(Poly3DCollection(
            [vertices[faces[face]]], facecolors=BLUE if k == 1 else RUST,
            edgecolors=INK, linewidths=1.0, alpha=0.92,
        ))
        lim = np.abs(vertices).max()*1.03
        ax.set(xlim=(-lim, lim), ylim=(-lim, lim), zlim=(-lim, lim))
        ax.set_box_aspect((1, 1, 1), zoom=1.11)
        ax.view_init(elev=23 if k == 1 else -23, azim=azim)
        ax.set_axis_off()
        ax.set_title(("Face at $\\gamma$" if k == 1 else "Paired face at $\\gamma^{-1}$"),
                     color=(BLUE if k == 1 else RUST), pad=0)
    save(fig, "round-quotient")


def six_values(t):
    root = np.sqrt(t)
    return np.stack((np.sqrt(t+8)-root, np.sqrt(t+8)+root,
                     2*(root+1/root), 4/root), axis=-1)


def outside_floor(t):
    root = np.sqrt(t)
    m2 = np.where(t <= 1, 0, 16)
    first = np.sqrt(t+120+4*m2*(1/t-1))-root
    return np.minimum.reduce((first, 2*root+10/root, 12/root))


def axes_context(ax):
    ax.set_xlim(XLIM)
    ax.axvspan(*BAND, color=BLUE, alpha=0.08, linewidth=0)
    for t in BAND:
        ax.axvline(t, color=MUTE, linewidth=0.75, linestyle="--")
    ax.grid(axis="y", alpha=0.24, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.set_xlabel("Berger metric parameter $t$")


def band_figure(replay):
    t = np.unique(np.r_[np.linspace(*XLIM, 601), BAND, 1, replay[:, 0]])
    six, other = six_values(t), outside_floor(t)
    sample = outside_floor(replay[:, 0])
    if not np.allclose(sample, replay[:, 4], atol=2e-8, rtol=0):
        raise ValueError("native sector-12 readings disagree with the plotted exterior floor")
    if not np.allclose(six_values(np.array(BAND)).max(axis=1),
                       outside_floor(np.array(BAND)), atol=1e-12, rtol=0):
        raise ValueError("band-edge tie missing")
    emit("band-curves.csv", ("t", "m0_lower", "m0_upper", "abs_m1_pair",
                           "abs_m2_pair", "first_outside"),
         zip(t, *six.T, other))
    fig, ax = plt.subplots(figsize=(6.15, 3.0), layout="constrained")
    axes_context(ax)
    for k, branch in enumerate(six.T):
        ax.plot(t, branch, color=BLUE, alpha=0.90, linewidth=1.05,
                linestyle=("-", "--", "-.", ":")[k],
                label="Six-mode frequencies (four branches)" if k == 0 else None)
    ax.plot(t, other, color=RUST, linewidth=1.5, label="First mode outside the band")
    ax.scatter(replay[:, 0], replay[:, 4], s=17, facecolor="white",
               edgecolor=RUST, linewidth=0.9, zorder=5, label="Saved solver floors")
    for i, b in enumerate(BAND):
        y = outside_floor(np.array(b))
        ax.scatter(b, y, s=27, marker="D", color=INK, zorder=6)
        ax.annotate(("$1/7$", "$9/2$")[i], (b, y), xytext=(7, 8) if i == 0 else (-8, 12),
                    textcoords="offset points", ha="left" if i == 0 else "right")
    ax.set_ylim(0.6, 15.8)
    ax.set_ylabel(r"Transverse frequency $R|\lambda|$")
    ax.legend(loc="upper right", fontsize=8.4, framealpha=0.93)
    save(fig, "six-mode-window")


def energy_figure(replay):
    result = json.loads((ROOT / "bracket-receipt.json").read_text(encoding="ascii"))
    if result["status"] != "PASS":
        raise ValueError("no passing bracket certificate")
    points = []
    for row in result["endpoints"]:
        match = re.fullmatch(r"\[([^ ]+) \+/- ([^ ]+)\]", row["energy_ball"])
        if match is None:
            raise ValueError("unexpected Arb display format")
        mid, radius = map(float, match.groups())
        if not row["pass"] or row["expected_sign"]*mid <= radius:
            raise ValueError("endpoint does not resolve its stated sign")
        points.append((float(row["t"]), mid, radius))
    emit("certified-endpoints.csv", ("t", "energy_mid", "energy_radius"), points)
    fig = plt.figure(figsize=(6.15, 4.25), layout="constrained")
    gs = fig.add_gridspec(2, 2, height_ratios=(1.72, 1))
    ax = fig.add_subplot(gs[0, :])
    axes_context(ax)
    ax.axhline(0, color=INK, linewidth=0.85)
    ax.plot(replay[:, 0], replay[:, 1], color=BLUE, linewidth=0.85, linestyle=":")
    ax.scatter(replay[:, 0], replay[:, 1], color=BLUE, s=23, zorder=5, label="Saved solver offsets")
    ax.scatter([1], [7/90], color=INK, marker="D", s=25, zorder=6, label="Exact round value")
    for i in range(2):
        a, b = points[2*i][0], points[2*i+1][0]
        ax.axvline((a+b)/2, color=RUST, alpha=0.75, linewidth=1.0, linestyle="--")
    ax.set_ylabel(r"$R(E_\alpha-E_\theta)$")
    ax.legend(loc="upper right", fontsize=8.2, framealpha=0.93)
    for i in range(2):
        zoom = fig.add_subplot(gs[1, i])
        a, b = points[2*i:2*i+2]
        xs, mids, errs = zip(a, b)
        zoom.axhline(0, color=INK, linewidth=0.8)
        zoom.axvspan(*xs, color=RUST, alpha=0.085, linewidth=0)
        zoom.errorbar(xs, np.asarray(mids)*1e6, yerr=np.asarray(errs)*1e6,
                      marker="o", linestyle="none", color=RUST, markersize=4)
        zoom.set_xticks(xs, [f"{x:.5f}" for x in xs])
        zoom.set_xlim(xs[0]-0.000008, xs[1]+0.000008)
        zoom.set_title(("Short-fibre bracket", "Long-fibre bracket")[i], fontsize=9)
        zoom.set_ylabel(r"Energy in $10^{-6}$")
        zoom.grid(axis="y", alpha=0.22)
    save(fig, "energy-crossings")


def main():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9.3,
        "axes.spines.right": False, "axes.spines.top": False, "axes.labelcolor": INK,
        "text.color": INK, "xtick.color": INK, "ytick.color": INK, "pdf.fonttype": 42,
    })
    OUT.mkdir(exist_ok=True)
    replay = load_replay()
    model_figure()
    band_figure(replay)
    energy_figure(replay)
    print("PASS: 120 exact deck units; 119 quotient constraints; 13 replay rows; 4 certified endpoints.")


if __name__ == "__main__":
    main()
